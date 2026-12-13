# 交接与恢复

最新进展（2026-12-14）：dbc2f17 已推送至 [草稿 PR #1](https://github.com/TTTi222/Loon-Plugins/pull/1)，未合并。首次云端复查有 7 个响应与冻结快照不同，详见 AUDIT_PROGRESS.md。后续运行在比较步骤输出 Drift 行，定位方法见 docs/DEPLOYMENT.md。继续时先查分支最新检查，保留初次失败和后续证据。以下为各阶段的历史记录。

工作目录为仓库根目录。原工作树 security-audit-v1 自 ca4d932 分出，30811c1 增加三个原生候选，9574717 增加游戏时光和已复核的 MIT 适配。最新提交以 git log -1 --format="%H %s" 为准。中断时旧同步工作流、转换器修改和 audit/、audit_tools/ 均尚未提交，索引为空。先核对 git status --short --untracked-files=all。

需要 Python 3.11、Node 24（含 Acorn）和 jq，Windows 可使用已校验的 .audit-cache/toolchain/jq.exe。运行 python -m unittest discover -s tests -v。只执行项目测试和受审适配。依赖的原始字节保存在 .audit-cache/ 下，以 SHA-256 命名，禁止作为脚本加载。

1d0226b 已保存原现场和恢复工具。双 DNS 复测、#52 新附件、模板与 18 项离线测试已落盘。优先读取 AUDIT_STATE.json 中 failures、next 和 alternative。已有图的节点按 URL 索引。上游字节在本机隔离区，换机器后缺失则按 docs/DEPLOYMENT.md 补取。没有设备导出时不得推测 Script Hub 的安装参数。复核流程见 AGENTS.md。

1eea976 保存 423 节点快照、同接口冲突索引和固定版本的配置副本。后续提交补齐报告与测试记录。当前工作进入人工复核，首要缺口是 82 项缺原始正文、18 项缺设备转换产物和四个候选的真机结果。详细清单见 audit/risks.md、audit/comparison.md 和 audit/dns-routing.md。使用 git log -1 获取包含本文件的精确最新提交，工作区是否仍有未提交差异以 git status 为准。
