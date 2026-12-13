#!/usr/bin/env python3
"""Convert the known TxvideoAD QX format to Loon; fail closed on unsupported changes."""
import re

UPSTREAM = "ZenmoFeiShi/Qx"
SCRIPT = "Txvideoad.js"
SNIPPET = "TxvideoAD.snippet"
EXPECTED_HOSTS = {"i.video.qq.com", "iacc.qq.com", "config.ab.qq.com", "rdelivery.qq.com"}

def adapt_js(source):
    replacements = {
        "$request.bodyBytes": "$request.body",
        "$response.bodyBytes": "$response.body",
        "bodyBytes: toBuf(r)": "body: r",
    }
    for old, new in replacements.items():
        count = 2 if old == "bodyBytes: toBuf(r)" else 1
        if source.count(old) != count:
            raise ValueError("Unexpected API pattern; manual review required: " + old)
        source = source.replace(old, new)
    if "bodyBytes" in source:
        raise ValueError("Unconverted binary API")
    return source

def adapt_rules(source, js_url):
    headers, rules, scripts, hosts = [], [], [], []
    seen = set()
    for raw in source.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#!"):
            headers.append(line)
            continue
        if line.startswith("#"):
            continue
        if line.startswith("hostname"):
            if hosts or "=" not in line:
                raise ValueError("Unexpected hostname declaration")
            hosts = [h.strip() for h in line.split("=", 1)[1].split(",")]
            continue
        m = re.fullmatch(r"host\s*,\s*([a-zA-Z0-9.-]+)\s*,\s*reject", line, re.I)
        if m:
            rules.append("DOMAIN," + m[1] + ",REJECT")
            continue
        m = re.fullmatch(r"(.+?)\s+url\s+script-(request|response)-body\s+(\S+)", line)
        if not m:
            raise ValueError("Unsupported QX rule: " + line)
        pattern, kind, url = m.groups()
        if url not in {f"https://raw.githubusercontent.com/{UPSTREAM}/refs/heads/main/{SCRIPT}", f"https://raw.githubusercontent.com/{UPSTREAM}/main/{SCRIPT}"}:
            raise ValueError("Unexpected script URL")
        re.compile(pattern)
        # Match sample URLs rather than guessing the body mode from script filename.
        samples = {
            "i.video.qq.com": "https://i.video.qq.com/",
            "iacc.qq.com": "https://iacc.qq.com/",
            "config.ab.qq.com": "https://config.ab.qq.com/tab/GetTabRemoteConfig",
            "rdelivery.qq.com": "https://rdelivery.qq.com/v1/sdkconfig/get",
        }
        matched = [host for host, sample in samples.items() if re.search(pattern, sample)]
        if len(matched) != 1:
            raise ValueError("Ambiguous script pattern")
        host = matched[0]
        key = (kind, host)
        if key in seen:
            raise ValueError("Duplicate script")
        seen.add(key)
        binary = "false" if host == "rdelivery.qq.com" else "true"
        scripts.append(f"http-{kind} {pattern} script-path={js_url},requires-body=true,binary-body-mode={binary},timeout=15,tag=Txvideo-{kind}-{host}")
    expected = {("request", "i.video.qq.com")} | {("response", h) for h in EXPECTED_HOSTS}
    if seen != expected or set(hosts) != EXPECTED_HOSTS or len(hosts) != 4:
        raise ValueError("Changed script routes or MITM hosts: manual review required")
    if len(rules) != 2 or len(set(rules)) != 2:
        raise ValueError("Changed domain rules: manual review required")
    return "\n".join(headers + ["", "[Rule]"] + rules + ["", "[Script]"] + scripts + ["", "[MITM]", "hostname = " + ", ".join(hosts), ""])

if __name__ == "__main__":
    from audit_local import check
    check("TxvideoAD")
