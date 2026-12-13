"""Read public GitHub license metadata at the source ref. This does not clear bundled material."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, urlsplit

from audit_tools.fetch import CACHE, PublicTLS, save


def repo_ref(url):
    p = urlsplit(url)
    match = re.fullmatch(r"/([\w.-]+/[\w.-]+)/(?:refs/heads/)?([\w.-]+)/.+", p.path)
    if p.hostname == "raw.githubusercontent.com" and match:
        return match.groups()
    match = re.fullmatch(r"/([\w.-]+/[\w.-]+)/releases/download/([\w.-]+)/.+", p.path)
    if p.hostname == "github.com" and match:
        return match.groups()
    return None


def check(source):
    repo, ref = source
    path = "/repos/" + repo + "/license?ref=" + quote(ref, safe="")
    conn = PublicTLS("api.github.com", timeout=8)
    row = {"repository": repo, "ref": ref, "evidence": "https://api.github.com" + path}
    try:
        conn.request("GET", path, headers={"User-Agent": "Loon-Source-Audit/1.0"})
        r = conn.getresponse()
        row["http"] = r.status
        if r.status == 200:
            doc = json.loads(r.read(262144))
            row.update(spdx=doc["license"]["spdx_id"], license_blob=doc["sha"])
    except (OSError, ValueError, KeyError) as e:
        row["failure"] = type(e).__name__
    finally:
        conn.close()
    return row


if __name__ == "__main__":
    graph = json.loads((CACHE / "graph.json").read_text("utf8"))["nodes"]
    sources = sorted({r for u in graph if (r := repo_ref(u))})
    previous = CACHE / "licenses.json"
    rows = json.loads(previous.read_text("utf8")) if previous.exists() else []
    seen = {(row["repository"], row["ref"]) for row in rows}
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows.extend(pool.map(check, [source for source in sources if source not in seen]))
    save(CACHE / "licenses.json", rows)
    print(len(rows), "repository refs checked")
