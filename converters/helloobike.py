#!/usr/bin/env python3
"""HelloBike QX -> Loon; strict routes and fail-open runtime compatibility."""
import re

UPSTREAM = "ZenmoFeiShi/Qx"
HOSTS = {"api.hellobike.com", "taxiapi.hellobike.com", "marketingapi.hellobike.com",
         "entertainment.hellobike.com", "api-htp.beizi.biz", "adservice.sigmob.cn",
         "tm.sigmob.cn", "mi.gdt.qq.com", "v2mi.gdt.qq.com", "resource.51downapp.cn"}
SAMPLES = [
    ("script-echo-response", "https://resource.51downapp.cn/f414fbc17c411b4e986ba8891c738a49.json?md5=e5230c919f7e3f3af3256161fbfaa0e2&hbe_qx_ui=1.3"),
    ("script-response-body", "https://api.hellobike.com/secretkey"),
    ("script-request-body", "https://api.hellobike.com/api"),
    ("script-response-body", "https://api.hellobike.com/api"),
    ("script-response-body", "https://taxiapi.hellobike.com/api"),
]
REJECT_SAMPLES = [
    "https://api-htp.beizi.biz/mb/sdk0/json",
    "https://adservice.sigmob.cn/hb/v2/ad",
    "https://tm.sigmob.cn/waterfall/v1",
    "https://mi.gdt.qq.com/gdt_mview.fcg",
]

# Use local persistent storage only. Never clear the global store.
# Loon does not document QX sessionIndex; original direct request-body fallback
# is retained. Do not synthesize session IDs or guess across concurrent requests.
SHIM = r"""
/* Loon compatibility layer; upstream author TG@ZenMoFiShi. */
(function (loonDone, loonRequest, loonResponse) {
    const $request = loonRequest;
    const $response = loonResponse && Object.assign({}, loonResponse, {
        statusCode: Number(loonResponse.status || loonResponse.statusCode)
    });
    const $prefs = {
        valueForKey: key => $persistentStore.read("LoonHelloBike:" + key),
        setValueForKey: (value, key) => $persistentStore.write(value, "LoonHelloBike:" + key),
        removeValueForKey: key => $persistentStore.write(undefined, "LoonHelloBike:" + key)
    };
    const $notify = (title, subtitle, message) => {
        if (typeof $notification !== "undefined")
            $notification.post(title, subtitle, message.replace("QX 本机", "Loon 本机"));
    };
    const $done = result => {
        result = result || {};
        if (!loonResponse && typeof result.status === "string") {
            const match = /^HTTP\/\d(?:\.\d)?\s+(\d{3})\b/.exec(result.status);
            if (!match) return loonDone({});
            return loonDone({response: {status: Number(match[1]), headers: result.headers || {}, body: result.body || ""}});
        }
        return loonDone(result);
    };
"""
END_SHIM = '\n})( $done, typeof $request === "undefined" ? {} : $request, typeof $response === "undefined" ? undefined : $response );\n'

def adapt_js(js):
    # Contract changes require review. No unreviewed changed JS is published.
    expected = ["$prefs.valueForKey", "$prefs.setValueForKey", "$prefs.removeValueForKey",
                "$notify(", ".sessionIndex", "function hbeTakeContext", "var hbeDirect = hbeRequestMeta(hbeRequest)",
                "function hbeCapitalTemplateEcho", "hbeResponse.statusCode", "hbeRes.statusCode"]
    if not all(x in js for x in expected):
        raise ValueError("Changed upstream API contract")
    for bad in ("$task", "$httpClient", "$fetch", "$response.bodyBytes", "$request.bodyBytes"):
        if bad in js:
            raise ValueError("Unexpected upstream API: " + bad)
    return SHIM + js + END_SHIM

def convert(source, js_url):
    headers, rewrites, scripts, hosts = [], [], [], []
    seen, rejected = set(), set()
    expected_urls = {f"https://raw.githubusercontent.com/{UPSTREAM}/main/easybike-ad.js",
                     f"https://raw.githubusercontent.com/{UPSTREAM}/refs/heads/main/easybike-ad.js"}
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
        m = re.fullmatch(r"(.+?)\s+url\s+reject-200", line)
        if m:
            pattern = m[1]
            matches = [i for i,u in enumerate(REJECT_SAMPLES) if re.search(pattern,u)]
            if len(matches) != 1 or matches[0] in rejected:
                raise ValueError("Changed ad reject route")
            rejected.add(matches[0])
            rewrites.append(pattern + " reject-200")
            continue
        m = re.fullmatch(r"(.+?)\s+url\s+(script-echo-response|script-request-body|script-response-body)\s+(\S+)", line)
        if not m or m[3] not in expected_urls:
            raise ValueError("Unsupported rule: " + line)
        pattern, kind = m[1], m[2]
        matches = [i for i,(k,u) in enumerate(SAMPLES) if kind == k and re.search(pattern,u)]
        if len(matches) != 1 or matches[0] in seen:
            raise ValueError("Changed script route")
        idx = matches[0]
        seen.add(idx)
        phase = "response" if kind == "script-response-body" else "request"
        body = "false" if kind == "script-echo-response" else "true"
        scripts.append(f"http-{phase} {pattern} script-path={js_url},requires-body={body},binary-body-mode=false,timeout=20,tag=HelloBike-{idx+1}")
    if seen != set(range(5)) or rejected != set(range(4)) or set(hosts) != HOSTS or len(hosts) != 10:
        raise ValueError("Changed route or MITM inventory")
    if not any(h.startswith("#!author") for h in headers):
        raise ValueError("Missing upstream author")
    return "\n".join(headers + ["# Loon: safe pass-through when request context is unavailable.", "", "[Rewrite]"] + rewrites +
                     ["", "[Script]"] + scripts + ["", "[MITM]", "hostname = " + ", ".join(hosts), ""])

if __name__ == "__main__":
    from audit_local import check
    check("helloobike")
