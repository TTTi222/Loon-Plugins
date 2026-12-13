# 交接与恢复

工作目录为仓库根目录。原工作树 security-audit-v1 自 ca4d932 分出，30811c1 增加三个原生候选，9574717 增加游戏时光和已复核的 MIT 适配。最新提交以 git log -1 --format="%H %s" 为准。中断时旧同步工作流、转换器修改和 audit/、audit_tools/ 均尚未提交，索引为空。先核对 git status --short --untracked-files=all。

需要 Python 3.11、Node 24（含 Acorn）和 jq，Windows 可使用已校验的 .audit-cache/toolchain/jq.exe。运行 python -m unittest discover -s tests -v。只执行项目测试和受审适配。依赖的原始字节保存在 .audit-cache/ 下，以 SHA-256 命名，禁止作为脚本加载。

1d0226b 已保存原现场和恢复工具。双 DNS 复测、#52 新附件、模板与 18 项离线测试已落盘。优先读取 AUDIT_STATE.json 中 failures、next 和 alternative。已有图的节点按 URL 索引。上游字节在本机隔离区，换机器后缺失则按 docs/DEPLOYMENT.md 补取。没有设备导出时不得推测 Script Hub 的安装参数。复核流程见 AGENTS.md。
