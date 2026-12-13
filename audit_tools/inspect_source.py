"""Static evidence extraction only. Never evaluate plugin expressions or source regexes."""
import re
from collections import Counter
from urllib.parse import urljoin, urlsplit

from audit_tools.fetch import allowed, digest


SIGNALS = {
    "dynamic-code": r"\beval\s*\(|\b(?:new\s+)?Function\s*\(|\bimportScripts\s*\(",
    "packed-code": r"\b_0x[0-9a-f]{4,}\b|\\x[0-9a-f]{2}(?:\\x[0-9a-f]{2}){8}",
    "encoding": r"\batob\s*\(|\bfromCharCode\s*\(|\bCryptoJS\b",
    "outbound": r"\$httpClient\b|\$task\s*\.\s*fetch\b|\b(?:fetch|XMLHttpRequest|WebSocket)\s*\(",
    "store-read": r"\$persistentStore\s*\.\s*read|\$prefs\s*\.\s*valueForKey",
    "store-write": r"\$persistentStore\s*\.\s*write|\$prefs\s*\.\s*(?:setValue|removeValue)",
    "config-read": r"\$config\s*\.\s*(?:get|read)|\$configuration\b",
    "config-write": r"\$config\s*\.\s*(?:set|write|add|remove|switch)|\$configuration\s*\.",
    "notification": r"\$(?:notification|notify)\b",
    "device": r"\$loon\b|\$network\b|device[_-]?id|fingerprint|idfa",
    "credentials": r"\b(?:cookie|set-cookie|authorization|bearer|token|secretkey|access_token|refresh_token)\b",
    "headers": r"\$(?:request|response)\s*(?:\.|\[)\s*['\"]?headers?",
    "body": r"\$(?:request|response)\s*(?:\.|\[)\s*['\"]?body|requires[-_]body\s*=\s*(?:true|1)",
    "auth-payment": r"(?:alipay|unionpay|tenpay|mobilebank|bankof|oauth|passport|/login\b|/pay\b)",
    "entitlement": r"premium|entitlement|unlock|会员解锁|青少年模式|teenager",
    "dns": r"httpdns|dns-server|hijack-dns|dns-query|skip-proxy|bypass-tun|ipv6-vif",
    "global-route": r"^\s*(?:FINAL|DEST-PORT|PROTOCOL|IP-ASN),|\bSTUN\b|udp-fallback|push\.apple\.com",
    "policy-PROXY": r",\s*PROXY(?:\s*,|\s*$)",
}
SIGNALS = {k: re.compile(v, re.I) for k, v in SIGNALS.items()}
URL = re.compile(r"""https?://[^\s"'<>\\\x60),\]}]+""", re.I)
SECTION = re.compile(r"^\[([A-Za-z][A-Za-z _-]{0,45})\]\s*(?:#.*)?$")
RULE = re.compile(r"^(?:- *|)(DOMAIN(?:-[A-Z-]+)?|HOST(?:-[A-Z-]+)?|IP(?:6)?-CIDR6?|IP-ASN|GEOIP|DEST-PORT|PROTOCOL|USER-AGENT|FINAL|RULE-SET|AND|OR|NOT)\s*,", re.I)
RESOURCE = re.compile(r"""(?:\b(script-path|resource-parser|geoip-url|geolocation-(?:mmdb|asn)|data-path)\s*=\s*|\b(script|jq_file|importScripts|require|import)\s*\(\s*|\b(from|import|include)\s+)["']?([^,\s"')}\x60]+)""", re.I)
DOMAIN = re.compile(r"-?(?:\*\.)?[a-z0-9_*.-]+(?::\d+)?$", re.I)


def key(text):
    return digest(text.encode("utf-8"))[:24]


def evidence_url(parent, value, kind):
    value = value.strip().rstrip(";")
    if not value or any(c in value for c in "\r\n"):
        return "unresolved:" + key(value)
    if kind in {"import", "require", "from", "include"} and not value.startswith((".", "/", "https://")):
        return "unresolved:" + key(value)
    try:
        if re.search(r"[\x60\${}<>\\]", value):
            return "dynamic:" + key(value)
        url = urljoin(parent, value)
        if allowed(url):
            return url
        host = urlsplit(url).hostname or ""
        if kind in {"runtime-literal", "metadata"} and re.fullmatch(r"[a-z0-9.-]{1,253}", host):
            return host
    except ValueError:
        pass
    return "withheld:" + key(value)


def classify(url, data, mime):
    if not data.strip():
        return "empty", ""
    if b"\xab\xcd\xefMaxMind.com" in data[-131072:]:
        return "mmdb-signature", ""
    try:
        s = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return "opaque-binary", ""
    front = s.lstrip().lower()[:512]
    if "html" in mime.lower() or re.search(r"<(?:!doctype\s+html|html|head|body)\b", front):
        if url.endswith("/home.html"):
            return "html-template", s
        return "html-response", ""
    if url == "https://biliverse.github.io/settings/theme.css" and "{" in s:
        return "css", s
    if "\x00" in s or re.fullmatch(r"[A-Za-z0-9+/=\s]{120,}", s):
        return "opaque-text", ""
    code = re.sub(r"/\*[\s\S]*?\*/", "", s) if url.lower().endswith((".js", ".mjs")) else s
    if code is not s and re.search(r"(?:\b(?:function|const|var|let|import|export)\s|=>|\$(?:done|request|response)\b)", code):
        return "javascript", s
    if re.search(r"(?im)^\s*\[(?:rule|rewrite|url rewrite|script|mitm|general|host|map local|url_regex|argument|remote rule|ip rewrite)\]", s):
        return "manifest", s
    if re.search(r"(?m)^\s*(?:\^?https?.{0,500}\s+url\s+|hostname\s*=\s*)", s):
        return "rewrite-source", s
    if re.search(r"(?m)^\s*(?:DOMAIN|HOST|IP-CIDR|GEOIP)[-,]", s, re.I):
        return "rules", s
    if re.search(r"(?:\b(?:function|const|var|let|import|export)\s|=>|\$(?:done|request|response)\b)", s):
        return "javascript", s
    if url.lower().endswith((".jq", ".jqx")) and s.lstrip().startswith((".", "def ", "if ")):
        return "jq-source", s
    if url.lower().endswith(".json"):
        import json
        try:
            json.loads(s)
            return "json-data", s
        except ValueError:
            pass
    return "unknown-format", ""


def inspect(url, data, mime=""):
    fmt, text = classify(url, data, mime)
    sections, hosts, signals, features, edges = Counter(), {}, {}, [], []
    edge_keys = set()
    section = ""

    def add(kind, value, line):
        dest = evidence_url(url, value, kind)
        if (kind, dest, line) not in edge_keys:
            edges.append(dict(kind=kind, target=dest, line=line))
            edge_keys.add((kind, dest, line))

    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        if line.startswith(("#", ";", "//")):
            if re.match(r"#!(?:icon|homepage|source|openUrl)\s*=", line, re.I):
                for u in URL.findall(line):
                    add("metadata", u, n)
            # Some QX JS files embed example rewrite declarations in a comment header.
            continue
        header = SECTION.fullmatch(line)
        if header:
            section = header[1].lower()
            continue
        sections[section or fmt] += 1
        if re.match(r"^hostname\s*=", line, re.I):
            for domain in line.split("=", 1)[1].split("#")[0].split(","):
                domain = re.sub(r"^%APPEND%\s*", "", domain.strip(), flags=re.I).lower()
                if DOMAIN.fullmatch(domain):
                    hosts.setdefault(domain, n)
        for tag, pattern in SIGNALS.items():
            if pattern.search(line):
                hits = signals.setdefault(tag, [])
                if len(hits) < 12:
                    hits.append(n)
        consumed = set()
        if fmt == "html-template":
            for resource in re.findall(r"""<script\b[^>]*\bsrc=["']([^"']+)""", line, re.I):
                add("html-script", resource, n)
                consumed.add(resource)
        for m in RESOURCE.finditer(line):
            kind = next(g for g in m.groups()[:3] if g).lower()
            if kind == "from" and fmt != "javascript":
                continue
            add(kind, m[4], n)
            consumed.add(m[4])
        for m in re.finditer(r"""body\.mock_file\(\s*["'][^"']+["']\s*,\s*["']([^"']+)""", line):
            add("data-file", m[1], n)
            consumed.add(m[1])
        literals = URL.findall(line)
        qx_script = re.search(r"\burl\s+script-[\w-]+", line, re.I)
        for u in literals:
            if u in consumed:
                continue
            if qx_script and u == literals[-1]:
                kind = "script-path"
            elif section.startswith("remote ") or section == "plugin" or line.upper().startswith("RULE-SET,"):
                kind = "remote-resource"
            elif re.search(r"\b(?:data|body)-?(?:path|file)\s*=", line, re.I):
                kind = "data-file"
            else:
                kind = "runtime-literal"
            add(kind, u, n)
        # Hash match conditions and actions separately. Never publish inline script bodies or secrets.
        if fmt in {"manifest", "rewrite-source", "rules"}:
            m = RULE.match(line)
            if m:
                pieces = [x.strip() for x in line.split(",")]
                if len(pieces) >= 2:
                    if pieces[0].upper() in {"AND", "OR", "NOT"}:
                        condition = ",".join(pieces[:-1]).lower()
                    else:
                        condition = ",".join(pieces[:1 if pieces[0].upper() == "FINAL" else 2]).lower()
                    action_pos = 1 if pieces[0].upper() == "FINAL" else 2
                    if pieces[0].upper() in {"AND", "OR", "NOT"}:
                        action_pos = len(pieces) - 1
                    policy = pieces[action_pos].upper() if action_pos < len(pieces) else "INHERIT"
                    if policy not in {"DIRECT", "PROXY", "REJECT", "REJECT-DROP", "REJECT-NO-DROP", "INHERIT"}:
                        policy = "OTHER"
                    features.append(("route", key(condition), key(",".join(pieces).lower()), n, policy))
            elif section in {"rewrite", "url rewrite", "script", "map local"} or " url " in line:
                condition = re.split(r"\s+then\s+|\s+script-path=|\s+url\s+|\s+(?:reject|302|307|url-and-header)", line, maxsplit=1, flags=re.I)[0]
                action = re.search(r"\breject(?:[-_](?:dict|array|img))?(?:\(|-)(\d{3})", line, re.I)
                tag = "reject-" + action[1] if action else "script" if "script" in line.lower() else "other"
                features.append((section or "rewrite", key(condition), key(line), n, tag))
                pattern = re.search(r"\$\{url\}\s*~=\s*/(.+?)/i?\s+(?:then|&&)", line)
                if pattern or condition.startswith(("^", "http-request ", "http-response ")):
                    target = pattern[1] if pattern else condition.split()[-1]
                    phase = "response" if re.match(r"(http-)?response\b", line) or "script-response" in line else "request"
                    features.append(("endpoint-" + phase, key(target), key(line), n, tag))
    return dict(format=fmt, sections=dict(sections), mitm={} if fmt == "javascript" else hosts,
                example_mitm=hosts if fmt == "javascript" else {}, signals=signals, edges=edges,
                features=features, long_lines=sum(len(s) > 4000 for s in text.splitlines()))
