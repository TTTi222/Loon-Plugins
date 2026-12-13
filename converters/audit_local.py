"""Validate the installed snapshot. Legacy conversion routines remain importable."""
import hashlib
import json
from pathlib import Path


def check(plugin):
    root = Path(__file__).resolve().parents[1]
    nodes = json.loads((root / "audit/dependencies.json").read_text("utf8"))["nodes"]
    graph = {n["url"]: n for n in nodes.values()}
    url = "https://raw.githubusercontent.com/TTTi222/Loon-Plugins/main/plugins/" + plugin + ".lpx"
    node = graph[url]
    files = [node] + [graph[u] for u in sorted({e["target"] for e in node["edges"] if e["kind"] == "script-path"})]
    for resource in files:
        if "local_path" in resource:
            data = (root / resource["local_path"]).read_bytes().replace(b"\r\n", b"\n")
            if hashlib.sha256(data).hexdigest() != resource["sha256"]:
                raise SystemExit("Local file differs from reviewed source: " + resource["local_path"])
        elif not resource.get("sha256") or not resource.get("fixed_commit"):
            raise SystemExit("Missing fixed dependency or recorded digest")
    print(plugin, "checkout verified against audit snapshot; remote content is not refreshed")
