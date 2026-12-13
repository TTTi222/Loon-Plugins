"""Report upstream changes without writing to the checked-in snapshot."""
import hashlib
import os
import re
from collections import Counter, defaultdict

from audit_tools.fetch import AUDIT, CACHE, save
from audit_tools.report import closure, read


def compare(old, new):
    diffs = []
    for url in sorted(old.keys() | new.keys()):
        before, after = old.get(url), new.get(url)
        if before is None:
            kind = "new-reference"
        elif after is None:
            kind = "reference-no-longer-observed"
        elif before.get("sha256") != after.get("sha256"):
            kind = "bytes-changed" if before.get("sha256") and after.get("sha256") else "availability-changed"
        elif (before.get("status"), before.get("http"), before.get("format")) != (after.get("status"), after.get("http"), after.get("format")):
            kind = "status-changed"
        elif before.get("edges") != after.get("edges"):
            kind = "references-changed"
        elif any(before.get(field) != after.get(field) for field in ("node_check", "ast_status", "mitm", "signals")):
            kind = "analysis-changed"
        else:
            continue
        diffs.append({"kind": kind, "url": url, "before": (before or {}).get("sha256"), "after": (after or {}).get("sha256")})
    return diffs


def diagnostics(changes, old, new, sources):
    """Only emit numeric IDs, fingerprints and bounded parser labels to CI."""
    owners = defaultdict(set)
    for graph in (old, new):
        nodes = graph["nodes"]
        roots = [(s["id"], s["source_url"]) for s in sources]
        roots.extend((int(i), u) for i, u in graph.get("alternatives", {}).items())
        for ident, root in roots:
            if root in nodes:
                for url in closure(root, nodes):
                    owners[url].add(int(ident))

    def label(node):
        value = node.get("format") or node.get("status") or "absent"
        return value if re.fullmatch(r"[a-z-]{1,32}", value) else "unknown"

    def fingerprint(value):
        return value[:16] if re.fullmatch(r"[0-9a-f]{64}", value or "") else "-"

    for item in changes:
        url = item["url"]
        key = hashlib.sha256(url.encode()).hexdigest()[:16]
        ids = ",".join(map(str, sorted(owners[url]))) or "supplemental"
        prev = label(old["nodes"].get(url, {}))
        curr = label(new["nodes"].get(url, {}))
        yield (f"Drift {item['kind']} ref={key} ids={ids} type={prev}->{curr} "
               f"sha={fingerprint(item['before'])}->{fingerprint(item['after'])}")


if __name__ == "__main__":
    old = read(AUDIT / "dependencies.json")
    new = read(CACHE / "graph.json")
    baseline, fresh = old["nodes"], new["nodes"]
    changes = compare(baseline, fresh)
    save(CACHE / "drift.json", changes)
    result = "Upstream review: " + str(dict(Counter(item["kind"] for item in changes))) + "\n"
    result += "".join(line + "\n" for line in diagnostics(changes, old, new, read(AUDIT / "sources.json")))
    print(result, end="")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as stream:
            stream.write("~~~text\n" + result + "~~~\n")
    if changes or any(node.get("format") == "javascript" and node.get("ast_status") != "parsed"
                      for node in fresh.values()):
        raise SystemExit(1)
