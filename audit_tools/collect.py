"""Build the bounded dependency graph. Network access is opt-in."""
import argparse
import json
import os
import re
import subprocess
from collections import Counter

from audit_tools.fetch import AUDIT, CACHE, EXTRA, MAX_DEPTH, MAX_NODES, ROOT, allowed, batch, digest, roots, save
from audit_tools.inspect_source import evidence_url, inspect

PASSIVE = {"runtime-literal", "metadata"}
SELF = "https://raw.githubusercontent.com/TTTi222/Loon-Plugins/main/"
ALTERNATIVES = {
    "52": "https://github.com/Biliverse/Enhanced/releases/download/v0.6.4/Biliverse.Enhanced.plugin",
}


def syntax(data):
    env = {k: v for k, v in os.environ.items() if k.upper() not in {"NODE_OPTIONS", "NODE_PATH"}}
    try:
        for mode in ("commonjs", "module"):
            proc = subprocess.run(["node", "--check", "--input-type=" + mode], input=data,
                                  capture_output=True, env=env, timeout=8)
            if proc.returncode == 0:
                return "parsed-" + mode
        return "parse-failed"
    except (OSError, subprocess.TimeoutExpired):
        return "parser-unavailable"


def javascript_facts(url, node, data):
    env = {k: v for k, v in os.environ.items() if k.upper() not in {"NODE_OPTIONS", "NODE_PATH"}}
    try:
        proc = subprocess.run(["node", "--max-old-space-size=384", "--expose-internals",
                               str(ROOT / "audit_tools/js_facts.cjs")], input=data,
                              capture_output=True, timeout=20, env=env)
        if proc.returncode:
            node["ast_status"] = "parse-failed"
            return
        ast = json.loads(proc.stdout)
    except (OSError, subprocess.TimeoutExpired, ValueError):
        node["ast_status"] = "unavailable"
        return
    node["ast_status"] = "parsed"
    # Configuration examples inside JS comments are not executable imports.
    node["edges"] = [e for e in node["edges"] if e["kind"] in PASSIVE]
    if "dynamic-code" in node["signals"]:
        for edge in list(node["edges"]):
            if edge["kind"] == "runtime-literal" and allowed(edge["target"]) and edge["target"].endswith((".js", ".mjs")):
                node["edges"].append(dict(edge, kind="possible-runtime-code"))
    for item in ast.pop("imports"):
        kind = item["kind"]
        dest = evidence_url(url, item["value"], kind)
        node["edges"].append(dict(kind=kind, target=dest, line=item["line"]))
    node["ast"] = ast


def examine(url, record):
    node = dict(record)
    data = None
    if node.get("sha256"):
        sha = node["sha256"]
        if not re.fullmatch("[a-f0-9]{64}", sha):
            raise ValueError("invalid cache digest")
        data = (CACHE / (sha + ".blob")).read_bytes()
        if digest(data) != sha:
            raise ValueError("cache digest mismatch")
    if url.startswith(SELF):
        rel = url[len(SELF):]
        if re.fullmatch(r"(?:plugins|scripts)/[A-Za-z0-9_.-]+\.(?:lpx|js)", rel) and (ROOT / rel).is_file():
            local = (ROOT / rel).read_bytes()
            node.update(local_path=rel, local_sha256=digest(local))
            if data is None:
                data = local
                node["source_basis"] = "checkout-only"
            elif local.replace(b"\r\n", b"\n") == data.replace(b"\r\n", b"\n"):
                node["checkout_comparison"] = "same-text-after-EOL"
            else:
                node["checkout_comparison"] = "different"
    if data is None:
        return node, []
    base = node.get("final_url") or url
    if base.startswith("https://release-assets.githubusercontent.com/"):
        base = url
    parser = digest(b"".join((ROOT / "audit_tools" / file).read_bytes()
                             for file in ("inspect_source.py", "js_facts.cjs", "collect.py", "fetch.py")))
    cache_key = digest((parser + base + node.get("mime", "") + digest(data)).encode())
    path = CACHE / "parsed" / (cache_key + ".json")
    if path.is_file():
        cached = json.loads(path.read_text("utf8"))
        return dict(node, **cached["info"]), cached["features"]
    info = inspect(base, data, node.get("mime", ""))
    features = info.pop("features")
    if info["format"] == "javascript":
        info["node_check"] = syntax(data)
        javascript_facts(base, info, data)
    if info.get("ast_status") != "unavailable" and info.get("node_check") != "parser-unavailable":
        save(path, {"features": features, "info": info})
    node.update(info)
    return node, features


def collect(network=False, fresh=False):
    CACHE.mkdir(exist_ok=True)
    index_path = CACHE / "index.json"
    index = json.loads(index_path.read_text("utf8")) if index_path.exists() else {}
    queue = set(roots()) | set(ALTERNATIVES.values())
    nodes, facts = {}, {}
    for depth in range(MAX_DEPTH + 1):
        wave = sorted(queue - nodes.keys())
        if not wave:
            break
        todo = wave[:max(0, MAX_NODES - len(nodes))]
        if network:
            batch([u for u in todo if allowed(u)], index, refresh=fresh)
        queue = set()
        for url in wave:
            fallback = "node-budget" if url not in todo else "not-fetched" if allowed(url) else "policy-blocked"
            node, features = examine(url, index.get(url, {"url": url, "status": fallback}))
            if node.get("format") == "html-response":
                raw_path = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/(?:blob|tree)/(.+\.js)", url)
                if raw_path:
                    raw_url = "https://raw.githubusercontent.com/" + raw_path[1] + "/" + raw_path[2]
                    if allowed(raw_url):
                        node["edges"].append(dict(kind="source-alternative", target=raw_url, line=None))
            node["depth"] = depth
            node["fixed_commit"] = bool(re.match(r"https://(?:raw\.githubusercontent\.com/[^/]+/[^/]+/|github\.com/[^/]+/[^/]+/raw/)[0-9a-f]{40}/", url))
            nodes[url], facts[url] = node, features
            queue.update(e["target"] for e in node.get("edges", []) if e["kind"] not in PASSIVE)
    for u in sorted(queue - nodes.keys()):
        nodes[u] = dict(url=u, status="depth-limit")
    save(CACHE / "graph.json", {"supplemental": EXTRA, "alternatives": ALTERNATIVES, "nodes": nodes})
    save(CACHE / "features.json", facts)
    print(len(nodes), dict(Counter(v.get("format", v["status"]) for v in nodes.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--network", action="store_true")
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    collect(args.network, args.fresh)
