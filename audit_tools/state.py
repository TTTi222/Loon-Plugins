"""Build an offline, resumable index of the reviewed snapshot."""
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from audit_tools.report import AUDIT, ROOT, PASSIVE, READABLE, closure, read, save, snapshot


def build():
    graph = read(AUDIT / "dependencies.json")
    nodes = graph["nodes"]
    items = read(AUDIT / "inventory.json")
    reviews = read(AUDIT / "reviews.json")
    authors = read(AUDIT / "authors.json")
    conflict_data = read(AUDIT / "conflicts.json")
    conflicts = defaultdict(Counter)
    for group in conflict_data["groups"]:
        for owner in {ref[0] for ref in group["refs"]}:
            conflicts[owner][group["kind"]] += 1
    candidates = read(ROOT / "candidates/plugins.lock.json")
    records = []
    for item in items:
        ident, url = item["id"], item["source_url"]
        node = nodes[url]
        direct = {edge["target"] for edge in node.get("edges", []) if edge["kind"] not in PASSIVE}
        chain = closure(url, nodes)
        failures = {target: nodes[target].get("format", nodes[target]["status"])
                    for target in sorted(chain) if nodes[target].get("format") not in READABLE}
        observed = node.get("format") in READABLE
        review = reviews.get(str(ident), {})
        reviewed = review.get("snapshot_sha256") == snapshot(chain, nodes)
        flags = Counter(tag for target in chain for tag in nodes[target].get("signals", {}))
        calls = Counter(name for target in chain for name in nodes[target].get("ast", {}).get("calls", {}))
        destinations = {host for target in chain for host in nodes[target].get("ast", {}).get("destinations", [])}
        tests = [name for name, entry in candidates.items() if ident in entry["functional_evidence_ids"]]
        alternatives = [name for name, entry in candidates.items() if ident in entry.get("original_ids", [])]
        next_step = "复核依赖和授权，再用脱敏样本核对功能"
        if not observed:
            next_step = "核实作者公开入口或取得脱敏导出，继续禁用候选"
        elif item["source_code"] == "S":
            next_step = "补齐转换参数和实际输出，对照上游各接口"
        if not item["enabled"]:
            next_step = "保持禁用。" + next_step
        records.append({
            "id": ident, "category": item["category"], "name": Path(url).name,
            "declared_author": authors.get(str(ident)), "source_url": url,
            "enabled": item["enabled"], "source_state": item["source_state"],
            "alternative": graph.get("alternatives", {}).get(str(ident)),
            "attempted_at": node.get("checked_at"), "fetched_at": node.get("checked_at") if observed else None,
            "sha256": node.get("sha256"), "ref": node.get("ref"), "fixed_commit": node["fixed_commit"],
            "direct": sorted(direct), "indirect": sorted(chain - direct - {url}),
            "license": node.get("license"), "redistribution": "原入口未整体批准",
            "audit": "部分完成" if reviewed else "无法验证", "risk": item["risk"] if reviewed else "U",
            "evidence": item["finding"] if reviewed or not observed else "原复核摘要过期",
            "mitm_lines": node.get("mitm"), "dns_signal_files": flags["dns"] if observed else None,
            "network_targets": sorted(destinations) if observed else None, "api_files": dict(sorted(calls.items())),
            "signal_files": dict(sorted(flags.items())), "permissions": "五项关闭，详见 audit/permissions.md",
            "coverage": node.get("sections"), "same_category": [peer for peer in conflict_data["same_app_ids"][item["category"]] if peer != ident],
            "match_groups": dict(conflicts[ident]) if observed else None, "candidates": tests,
            "partial_alternatives": alternatives,
            "refactor": "部分完成" if tests else "尚未开始",
            "js_syntax": dict(Counter(nodes[target]["node_check"] for target in chain if "node_check" in nodes[target])),
            "original_function_test": "无法验证",
            "candidate_test_evidence": "audit/test-report.md" if tests else None,
            "device": "待真机测试", "failures": failures,
            "next": next_step, "updated": str(date.today()),
        })
    return {"baseline": "ca4d932d7e9e27f91b66422824d5e8ec42849103", "items": records,
            "summary": dict(Counter(record["source_state"] for record in records))}


if __name__ == "__main__":
    state = build()
    save(ROOT / "AUDIT_STATE.json", state)
    progress = ROOT / "AUDIT_PROGRESS.md"
    marker = "<!-- snapshot-counts -->"
    content = progress.read_text("utf8").split(marker)[0].rstrip()
    counts = Counter(record["risk"] for record in state["items"])
    detail = "、".join(f"{label} {num}" for label, num in sorted(state["summary"].items()))
    risk = "、".join(f"{label} {num}" for label, num in sorted(counts.items()))
    progress.write_text(f"{content}\n\n{marker}\n\n{date.today()} 从当前快照计算，{detail}。风险分布为 {risk}。\n", encoding="utf8", newline="\n")
    print(len(state["items"]), "entries saved")
