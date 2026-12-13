"""Read public source artifacts as bytes. No cookies, proxies, code execution or redirects to arbitrary sites."""
import hashlib
import http.client
import ipaddress
import json
import re
import socket
import time
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".audit-cache"
AUDIT = ROOT / "audit"
HOSTS = {
    "raw.githubusercontent.com", "github.com", "kelee.one", "loon.103516.xyz",
    "ddgksf2013.top", "yfamilys.com", "rucu6.pages.dev", "adrules.top", "geodata.kelee.one",
    "gist.githubusercontent.com",
}
EXTRA = {
    "LAN rules": "https://kelee.one/Tool/Loon/Lsr/LAN_SPLITTER.lsr",
    "AdRules": "https://adrules.top/adrules.list",
    "rejectAd": "https://github.com/fmz200/wool_scripts/raw/main/Loon/rule/rejectAd.list",
    "region rules": "https://kelee.one/Tool/Loon/Lsr/REGION_SPLITTER.lsr",
    "resource-parser": "https://raw.githubusercontent.com/sub-store-org/Sub-Store/release/sub-store-parser.loon.min.js",
    "GeoIP": "https://geodata.kelee.one/Country-Masaiki.mmdb",
    "ASN": "https://geodata.kelee.one/GeoLite2-ASN-P3TERX.mmdb",
}
EXT = re.compile(r"\.(?:lpx|plugin|conf|snippet|sgmodule|module|js|mjs|jq|jqx|json|list|lsr|txt|ruleset|mmdb|yaml|yml|proto)$", re.I)
MAX_NODES = 650
MAX_DEPTH = 5


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def allowed(url):
    try:
        p = urlsplit(url)
        return (len(url) < 1500 and p.scheme == "https" and p.netloc == p.hostname
                and p.hostname in HOSTS and not p.query and not p.fragment
                and bool(re.fullmatch(r"/[A-Za-z0-9._~%/@+-]+", p.path))
                and not re.search(r"%(?![89a-fA-F][0-9a-fA-F])", p.path)
                and not any(x in {".", ".."} for x in p.path.split("/"))
                and bool(EXT.search(p.path)))
    except ValueError:
        return False


def public(ips):
    return ips and all(ipaddress.ip_address(ip).is_global and not ipaddress.ip_address(ip).is_multicast for ip in ips)


@lru_cache(maxsize=64)
def addresses(host):
    try:
        ips = list(dict.fromkeys(info[4][0] for info in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)))
    except socket.gaierror:
        ips = []
    if public(ips):
        return ips
    # A local resolver may return a synthetic or private address. Never connect to it.
    resolver = http.client.HTTPSConnection("1.1.1.1", timeout=5)
    try:
        resolver.request("GET", "/dns-query?name=" + host + "&type=A", headers={"Accept": "application/dns-json"})
        res = resolver.getresponse()
        if res.status != 200:
            raise ValueError("public DNS unavailable")
        answers = json.loads(res.read(32768)).get("Answer", [])
        ips = [a["data"] for a in answers if a.get("type") == 1]
    finally:
        resolver.close()
    if not public(ips):
        raise ValueError("non-public DNS address")
    return ips


class PublicTLS(http.client.HTTPSConnection):
    def connect(self):
        # Connect to the validated numeric address, retain SNI and hostname verification.
        ip = addresses(self.host)[0]
        sock = socket.create_connection((ip, 443), self.timeout)
        try:
            self.sock = self._context.wrap_socket(sock, server_hostname=self.host)
        except BaseException:
            sock.close()
            raise


def fetch(url):
    row = dict(url=url, final_url=url, checked_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    if not allowed(url):
        return dict(row, status="policy-blocked", reason="source URL outside allowlist", attempts=0)
    for attempt in (1, 2):
        dest = url
        row["attempts"] = attempt
        try:
            for _ in range(5):
                p = urlsplit(dest)
                row["final_url"] = dest.partition("?")[0]
                conn = PublicTLS(p.hostname, timeout=6)
                try:
                    resource = p.path + ("?" + p.query if p.query else "")
                    conn.request("GET", resource, headers={"User-Agent": "Loon-Source-Audit/1.0", "Accept-Encoding": "identity"})
                    res = conn.getresponse()
                    row.update(http=res.status, mime=res.getheader("Content-Type", "").split(";")[0][:100])
                    if res.status in (301, 302, 303, 307, 308):
                        target = urljoin(dest, res.getheader("Location", ""))
                        signed = urlsplit(target)
                        release_asset = (p.hostname == "github.com" and "/releases/download/" in p.path
                                         and signed.scheme == "https" and signed.netloc == "release-assets.githubusercontent.com"
                                         and re.fullmatch(r"/github-production-release-asset/[0-9]+/[0-9a-f-]+", signed.path))
                        if not (allowed(target) or release_asset):
                            raise ValueError("redirect outside public source policy")
                        dest = target
                        continue
                    if res.status != 200:
                        if res.status in (500, 502, 503, 504) and attempt == 1:
                            raise OSError("temporary upstream error")
                        return dict(row, status="http-error")
                    limit = (64 if url.lower().endswith(".mmdb") else 16 if url in EXTRA.values() else 6) * 1024 ** 2
                    if int(res.getheader("Content-Length", "0")) > limit:
                        raise ValueError("size limit")
                    chunks, size, deadline = [], 0, time.monotonic() + 40
                    while True:
                        chunk = res.read1(65536)
                        if not chunk:
                            break
                        size += len(chunk)
                        if size > limit or time.monotonic() > deadline:
                            raise ValueError("size/time limit")
                        chunks.append(chunk)
                    data = b"".join(chunks)
                    if res.getheader("Content-Length") and size != int(res.getheader("Content-Length")):
                        raise OSError("incomplete response")
                    sha = digest(data)
                    (CACHE / (sha + ".blob")).write_bytes(data)
                    return dict(row, size=size, sha256=sha, status="downloaded")
                finally:
                    conn.close()
            raise ValueError("redirect limit")
        except ValueError as err:
            return dict(row, status="blocked", reason=str(err)[:80])
        except (OSError, http.client.HTTPException) as err:
            why = type(err).__name__
            if isinstance(err, OSError) and err.errno is not None:
                why += " " + str(err.errno)
            if attempt == 2:
                return dict(row, status="network-error", reason=why)


def batch(urls, index):
    CACHE.mkdir(exist_ok=True)
    todo = sorted(set(urls) - index.keys())
    with ThreadPoolExecutor(max_workers=12) as pool:
        for item in pool.map(fetch, todo):
            index[item["url"]] = item
    save(CACHE / "index.json", index)


def roots():
    items = json.loads((AUDIT / "sources.json").read_text(encoding="utf8"))
    return [x["source_url"] for x in items] + list(EXTRA.values())


if __name__ == "__main__":
    batch(roots(), {})
