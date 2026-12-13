#!/usr/bin/env python3
"""Strict QX MT.snippet -> Loon converter; upstream JS remains upstream-hosted."""
import ipaddress
import re

UPSTREAM = "ZenmoFeiShi/Qx"
ROUTES = [
    "https://apimobile.meituan.com/aggroup/indexTab",
    "https://feedguess.meituan.com/lycoris/scene/gwc_feed1_2265",
    "https://mt-personalcenter.meituan.com/usercenter/display",
    "https://apimobile.meituan.com/group/v1/deal/searchpage/defaultword",
    "https://apimobile.meituan.com/group/v1/deal/searchpage/hotword/city/divide/hotrecommend/",
    "https://assistify.meituan.com/assistant/getAppClientHornConfig",
    "https://mop.meituan.com/mop/entry/shoppingCartEntry",
    "https://mop.meituan.com/api/entryModule/startupPicture",
]
HOSTS = {"apimobile.meituan.com", "feedguess.meituan.com", "mop.meituan.com",
         "mt-personalcenter.meituan.com", "assistify.meituan.com",
         "httpdns.meituan.com", "httpdnsmultiapi.meituan.com"}

def convert(source, script_url):
    headers, rules, rewrites, scripts, hosts = [], [], [], [], []
    seen_routes = set()
    counts = {"host": 0, "host-wildcard": 0, "ip-cidr": 0, "ip6-cidr": 0}
    allowed_scripts = {f"https://raw.githubusercontent.com/{UPSTREAM}/refs/heads/main/MT.js",
                       f"https://raw.githubusercontent.com/{UPSTREAM}/main/MT.js"}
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
        m = re.fullmatch(r"(host|host-wildcard|ip-cidr|ip6-cidr)\s*,\s*([^,\s]+)\s*,\s*reject", line, re.I)
        if m:
            kind, value = m.groups()
            kind = kind.lower()
            counts[kind] += 1
            if kind.startswith("ip"):
                net = ipaddress.ip_network(value, strict=True)
                if net.version != (4 if kind == "ip-cidr" else 6):
                    raise ValueError("IP family mismatch")
                rule = ("IP-CIDR" if net.version == 4 else "IP-CIDR6") + "," + str(net) + ",REJECT,no-resolve"
            elif kind == "host-wildcard":
                if not re.fullmatch(r"[a-zA-Z0-9.*?-]+", value) or "*" not in value:
                    raise ValueError("Unsupported glob")
                rule = "DOMAIN-WILDCARD," + value + ",REJECT"
            else:
                if not re.fullmatch(r"[a-zA-Z0-9.-]+", value):
                    raise ValueError("Invalid hostname")
                rule = "DOMAIN," + value + ",REJECT"
            if rule in rules:
                raise ValueError("Duplicate network rule")
            rules.append(rule)
            continue
        m = re.fullmatch(r"(.+?)\s+url\s+reject", line)
        if m:
            re.compile(m[1])
            rewrites.append(m[1] + " reject")
            continue
        m = re.fullmatch(r"(.+?)\s+url\s+script-response-body\s+(\S+)", line)
        if not m or m[2] not in allowed_scripts:
            raise ValueError("Unsupported rule: " + line)
        pattern = m[1]
        matches = [i for i, url in enumerate(ROUTES) if re.search(pattern, url)]
        if len(matches) != 1 or matches[0] in seen_routes:
            raise ValueError("Changed or overlapping response route")
        idx = matches[0]
        seen_routes.add(idx)
        scripts.append(f"http-response {pattern} script-path={script_url},requires-body=true,binary-body-mode=false,timeout=15,tag=MT-response-{idx+1}")
    if set(hosts) != HOSTS or len(hosts) != len(HOSTS):
        raise ValueError("Changed MITM hosts: review required")
    if seen_routes != set(range(len(ROUTES))) or len(rewrites) != 2 or len(set(rewrites)) != 2:
        raise ValueError("Changed response/rewrite routes: review required")
    if not all(counts.values()):
        raise ValueError("Missing rule category")
    if not any(h.startswith("#!author") for h in headers):
        raise ValueError("Missing upstream author")
    result = "\n".join(headers + ["#!desc = Loon compatibility conversion; upstream JS referenced directly",
        "# Requires Loon Build 1008+ for DOMAIN-WILDCARD.", "", "[Rule]"] + rules +
        ["", "[Rewrite]"] + rewrites + ["", "[Script]"] + scripts +
        ["", "[MITM]", "hostname = " + ", ".join(hosts), ""])
    print("Network rules:", counts, "Rewrite:", len(rewrites), "Scripts:", len(scripts), "MITM:", len(hosts))
    return result

if __name__ == "__main__":
    from audit_local import check
    check("MT")
