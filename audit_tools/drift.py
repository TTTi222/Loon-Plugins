"""Report upstream changes without writing to the checked-in snapshot."""
import json
import os
from collections import Counter

from audit_tools.fetch import AUDIT, CACHE, save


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


if __name__ == "__main__":
    baseline = json.loads((AUDIT / "dependencies.json").read_text("utf8"))["nodes"]
    fresh = json.loads((CACHE / "graph.json").read_text("utf8"))["nodes"]
    changes = compare(baseline, fresh)
    save(CACHE / "drift.json", changes)
    result = "Upstream review: " + str(dict(Counter(item["kind"] for item in changes))) + "\n"
    print(result)
    # URLs can be untrusted. Only emit counts and URL fingerprints in CI logs.
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        import hashlib
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as stream:
            stream.write(result)
            for item in changes:
                stream.write("- " + item["kind"] + " " + hashlib.sha256(item["url"].encode()).hexdigest()[:16] + "\n")
    if changes or any(node.get("format") == "javascript" and node.get("ast_status") != "parsed"
                      for node in fresh.values()):
        raise SystemExit(1)
