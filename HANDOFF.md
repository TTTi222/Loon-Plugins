# 交接与恢复

当前插件源码固定在 08b1999（7336237 后增加 10 个插件的 HTTP 200 限制）。[安装中心](candidates/README.md) 和 [批量配置](configs/plugins.lcf) 均已生成。22 组本地测试通过。远程验证结果查 [PR #1](https://github.com/TTTi222/Loon-Plugins/pull/1)。接下来按 [一次性补充清单](candidates/DEVICE.md) 补证和真机反馈优化，避免重做已完成的审计。下文为先前检查点。

2026-12-14 转向实际插件交付。自 a0ab536 增加 37 个独立插件、扩展大众点评、收紧其余三个候选。共 41 个。候选测试使用 python -m unittest tests.test_candidates -v。先看 candidates/plugins.lock.json、tests/routes.json 和最近两个提交。如中断在插件提交之后、链接固定之前，用含本轮插件的提交更新两个配置和插件中心，再运行全套验证。旧审计图仍是初次快照。

最新进展（2026-12-14）见 [草稿 PR #1](https://github.com/TTTi222/Loon-Plugins/pull/1)，未合并。812fbb1 复跑定位到 #11 展示页和 AdRules。新规则已在本机隔离区单独对比，完整摘要与增减数见 audit/dns-routing.md。候选链接已验证，设备测试未开始。继续时先查分支最新检查，对照 AUDIT_PROGRESS.md 和 docs/DEPLOYMENT.md 处理 Drift 行，切勿直接覆盖冻结图。以下为各阶段的历史记录。

工作目录为仓库根目录。原工作树 security-audit-v1 自 ca4d932 分出，30811c1 增加三个原生候选，9574717 增加游戏时光和已复核的 MIT 适配。最新提交以 git log -1 --format="%H %s" 为准。中断时旧同步工作流、转换器修改和 audit/、audit_tools/ 均尚未提交，索引为空。先核对 git status --short --untracked-files=all。

需要 Python 3.11、Node 24（含 Acorn）和 jq，Windows 可使用已校验的 .audit-cache/toolchain/jq.exe。运行 python -m unittest discover -s tests -v。只执行项目测试和受审适配。依赖的原始字节保存在 .audit-cache/ 下，以 SHA-256 命名，禁止作为脚本加载。

1d0226b 已保存原现场和恢复工具。双 DNS 复测、#52 新附件、模板与 18 项离线测试已落盘。优先读取 AUDIT_STATE.json 中 failures、next 和 alternative。已有图的节点按 URL 索引。上游字节在本机隔离区，换机器后缺失则按 docs/DEPLOYMENT.md 补取。没有设备导出时不得推测 Script Hub 的安装参数。复核流程见 AGENTS.md。

1eea976 保存 423 节点快照、同接口冲突索引和固定版本的配置副本。后续提交补齐报告与测试记录。当前工作进入人工复核，首要缺口是 82 项缺原始正文、18 项缺设备转换产物和四个候选的真机结果。详细清单见 audit/risks.md、audit/comparison.md 和 audit/dns-routing.md。使用 git log -1 获取包含本文件的精确最新提交，工作区是否仍有未提交差异以 git status 为准。
