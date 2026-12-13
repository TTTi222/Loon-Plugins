"""Explicit snapshot promotion. Reads static evidence, never downloads or executes source."""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from audit_tools.collect import PASSIVE
from audit_tools.fetch import AUDIT, CACHE, ROOT, digest, save
from audit_tools.licenses import repo_ref

READABLE = {"manifest", "rewrite-source", "rules", "javascript", "jq-source", "json-data"}


def read(path):
    return json.loads(path.read_text("utf8"))


def closure(root, nodes):
    seen, queue = set(), [root]
    while queue:
        url = queue.pop()
        if url in seen:
            continue
        seen.add(url)
        queue.extend(e["target"] for e in nodes[url].get("edges", []) if e["kind"] not in PASSIVE)
    return seen


def snapshot(urls, nodes):
    records = [(u, nodes[u].get("sha256"), nodes[u]["status"]) for u in sorted(urls)]
    return digest(json.dumps(records, separators=(",", ":")).encode())


def reason(node):
    if node.get("http") in (403, 404):
        return "HTTP " + str(node["http"])
    if node.get("format") in READABLE:
        return node["format"]
    return node.get("format") or node.get("reason") or node["status"]


def markdown(path, lines):
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf8", newline="\n")


def conflicts(features, items, extras):
    matches = defaultdict(list)
    names = {x["source_url"]: x["id"] for x in items}
    names.update({url: kind for kind, url in extras.items()})
    for url, owner in names.items():
        for section, condition, action, line, policy in features.get(url, ()):
            matches[(section, condition)].append([owner, line, action, policy])
    groups = []
    for (section, condition), refs in sorted(matches.items()):
        if len(refs) > 1:
            kind = "different-definition"
            policies = {r[3] for r in refs}
            explicit = policies - {"INHERIT", "OTHER", ""}
            if section.startswith("endpoint-") and len({r[3] for r in refs if r[3].startswith("reject-")}) > 1:
                kind = "different-rejection-status"
            elif len({r[2] for r in refs}) == 1:
                kind = "identical-definition"
            elif section == "route" and len(explicit) > 1:
                kind = "different-explicit-policy"
            elif "INHERIT" in policies:
                kind = "check-inherited-policy"
            groups.append(dict(section=section, condition=condition, kind=kind, refs=refs))
    return groups


def render():
    graph = read(CACHE / "graph.json")
    nodes = graph["nodes"]
    items = read(AUDIT / "sources.json")
    reviews = read(AUDIT / "reviews.json")
    licenses = read(CACHE / "licenses.json")
    known = {(r["repository"], r["ref"]): r for r in licenses}
    for u, n in nodes.items():
        ref = repo_ref(u)
        n["license"] = known.get(ref, {}).get("spdx") or "unconfirmed"
        if ref:
            n["repository"], n["ref"] = ref
    save(AUDIT / "dependencies.json", graph)
    save(AUDIT / "license-evidence.json", licenses)
    candidate_domains = {15: "IDaily", 57: "DianpingSearch", 118: "ChinaBroadnet"}
    lock = read(ROOT / "candidates/plugins.lock.json")
    output, by_domain, by_app = [], defaultdict(list), defaultdict(list)
    security = ["# 逐项安全审计", "",
                "范围为交接清单及本轮取得的公开字节。每项原始地址、HTTP 状态、时间、摘要、观察到的依赖和失败原因可由 ID 在 inventory.json 与 dependencies.json 之间关联。行号从 1 开始。AST 静态调用点包含未必可达的库代码。", "",
                "H 表示已定位敏感行为，M 表示有需隔离验证的行为，L 仅表示列出的窄范围逻辑风险较低，U 表示证据不足。所有行的设备状态均为未测。", ""]
    perms = ["# 逐项最小权限", "", "五列分别指脚本主动联网、持久化、读配置、写配置、设备信息。建议用于候选测试配置。旧版无法分项控制时，整项保持关闭。通知、请求头和正文信号另列在依赖节点 signals 与 ast。关闭主动联网仍可由 Loon 按安装地址更新资源。", "",
             "|ID|联网|存储|读配置|写配置|设备信息|候选最小 MITM|理由与证据|", "|---:|---|---|---|---|---|---|---|"]
    mitm = ["# MITM 范围", "", "以下是已读声明。动态项只统计上游明文中的声明。JS 注释中的安装示例记在节点 example_mitm。设备有效范围还取决于主配置、启用状态、排除项及目标应用的证书固定。", "",
            "|ID|声明数|通配或排除|敏感域示例|", "|---:|---:|---:|---|"]
    matrix = ["# 功能与重叠矩阵", "", "每项的实际模块数来自非注释配置行。同 App 名称仅用于安排对比。conflicts.json 的每条 refs 保存来源 ID（或附加规则集名称）、行号和完整定义的摘要。条件相同而定义不同需要复核参数、策略、动作和顺序。", "",
              "|ID|App|可见模块／有效行|处置与已知功能|", "|---:|---|---|---|"]
    finding_counts = Counter()
    for x in items:
        ident, url = x["id"], x["source_url"]
        node = nodes[url]
        chain = closure(url, nodes)
        pending = [u for u in chain if nodes[u].get("format") not in READABLE or
                   (nodes[u].get("format") == "javascript" and nodes[u].get("ast_status") != "parsed")]
        review = reviews.get(str(ident), {})
        current = review.get("snapshot_sha256") == snapshot(chain, nodes)
        risk = review["risk"] if current else "U"
        observed = node.get("format") in READABLE
        finding_counts[observed] += 1
        dynamic = x["source_code"] == "S"
        status = ("仅上游正文" if dynamic else "入口正文") if observed else "未取得可复核正文"
        why = reason(node)
        if why == "non-public DNS address" and urlsplit(url).hostname == "loon.103516.xyz":
            why = "源域未解析到公网地址；本轮独立 A/AAAA 查询返回 NXDOMAIN"
        finding = review["finding"] if current else why
        if ident == 52 and not observed and graph.get("alternatives", {}).get("52") in nodes:
            alternative = nodes[graph["alternatives"]["52"]]
            finding += "。作者更名为 Biliverse.Enhanced.plugin，另查 v0.6.4（" + reason(alternative) + "），独立记录于 alternatives。旧安装项及其设置迁移仍待验证。"
        if not observed and ident in (12, 109, 20, 21, 13, 23, 25):
            finding += {12: "；Cookie 任务保持禁用", 109: "；银行解密、支付与认证数据流未知，测试配置不启用",
                        20: "；转换器正文和执行依赖未知", 21: "；转换器正文和执行依赖未知", 13: "；DNS 防泄漏策略及 PROXY 映射未知",
                        23: "；绕过代理与 TUN 的范围未知", 25: "；HTTPDNS 拦截范围未知"}[ident]
        if review and not current:
            finding += "；既有逻辑复核已过期"
        action = "保持禁用" if not x["enabled"] else "独立候选待真机" if ident in candidate_domains else "保留原项，候选不启用"
        if ident in (5, 6):
            action = "保留合集独有功能记录，仅拆出游戏时光与广电开屏"
        refs = [e for e in node.get("edges", []) if e["kind"] not in PASSIVE]
        domains = node.get("mitm", {})
        scope = ", ".join(lock[candidate_domains[ident]]["domains"]) if ident in candidate_domains else "暂不授予"
        if ident in (5, 6):
            scope = "仅独立候选 app02.vgtime.com、app.10099.com.cn"
        row = dict(x, normalized_url=url, installed_output="missing" if dynamic else "device-copy-unavailable",
                   source_state=status, evidence=why, risk=risk, closure_unverified=True,
                   device="untested", disposition=action, unique_direct_dependencies=len({e["target"] for e in refs}),
                   unique_transitive_including_direct=len(chain)-1, blocked_or_unparsed=len(pending),
                   source_sha256=node.get("sha256"), license=node.get("license"), upstream_ref=node.get("ref"),
                   review_scope="selected-logic" if current else "unverified",
                   finding=finding)
        output.append(row)
        security += [f"## {ident}. {x['category']} · {Path(urlsplit(url).path).name}", "",
                     f"{status}（{why}）。{risk}。{action}。直接依赖 {row['unique_direct_dependencies']} 个，递归链含入口有 {len(pending)} 个获取或解析缺口。", "", finding, ""]
        perms.append(f"|{ident}|关闭|关闭|关闭|关闭|关闭|{scope}|{finding}|")
        sensitive = [d for d in domains if re.search(r"bank|alipay|tenpay|unionpay|passport|oauth|login|auth|appleid|idmsa|weixin|push\.apple", d, re.I)]
        mitm.append(f"|{ident}|{len(domains) if observed else '未知'}|{sum('*' in d or d.startswith('-') for d in domains) if observed else '未知'}|{', '.join(sensitive[:4]) or '—'}|")
        for d, n in domains.items():
            by_domain[d].append([ident, n])
        by_app[x["category"]].append(ident)
        modules = "、".join(f"{k} {v}" for k, v in node.get("sections", {}).items())
        matrix.append(f"|{ident}|{x['category']}|{modules or '未知'}|{finding}|")
    save(AUDIT / "inventory.json", output)
    save(AUDIT / "mitm-domains.json", dict(sorted(by_domain.items())))
    groups = conflicts(read(CACHE / "features.json"), items, graph["supplemental"])
    save(AUDIT / "conflicts.json", {"same_app_ids": by_app, "groups": groups})
    security[2:2] = [f"共 {len(items)} 项。入口或上游正文 {finding_counts[True]} 项，未读 {finding_counts[False]} 项。依赖图共 {len(nodes)} 个节点，包含七个主配置附加资源及未解析引用。", ""]
    markdown(AUDIT / "security-report.md", security)
    markdown(AUDIT / "permissions.md", perms)
    markdown(AUDIT / "mitm.md", mitm + ["", f"域名索引包含 {len(by_domain)} 种声明，mitm-domains.json 按原始域名模式列出所有来源 ID 和行号。"])
    markdown(AUDIT / "feature-matrix.md", matrix + ["", f"共发现 {len(groups)} 组条件指纹在一个或多个来源重复。不同方言、正则交集、后缀或通配覆盖仍需按源码与真机顺序核对。"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write-reviewed-snapshot", action="store_true", required=True)
    cli.parse_args()
    render()
