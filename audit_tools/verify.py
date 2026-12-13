"""Run local tests and publish sanitized results only on explicit request."""
import platform
import subprocess
import sys
import unittest
from datetime import datetime, timezone

from audit_tools.fetch import AUDIT, CACHE, ROOT
from audit_tools.report import markdown, read
from tests.test_candidates import jq_binary


def version(binary):
    return subprocess.check_output([binary, "--version"], text=True, timeout=5).strip()


def case_names(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from case_names(test)
        else:
            yield test.id()


def run():
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"))
    names = list(case_names(suite))
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    failures = {test.id() for test, _ in result.errors + result.failures + result.skipped}
    graph = read(AUDIT / "dependencies.json")["nodes"]
    scripts = [node for node in graph.values() if node.get("format") == "javascript"]
    wrapped = sum(node.get("ast", {}).get("parseMode") == "commonjs-wrapper" for node in scripts)
    parsed = sum(node.get("ast_status") == "parsed" for node in scripts)
    lines = ["# 测试记录", "", datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "", f"Python {platform.python_version()}，{platform.system()}，Node {version('node')}，{version(jq_binary())}。",
             "", "运行命令为 `python -m audit_tools.verify --record`。可用 `python -m unittest discover -s tests -v` 逐项重放。",
             "", f"共运行 {result.testsRun} 项，失败 {len(result.failures)} 项，错误 {len(result.errors)} 项，跳过 {len(result.skipped)} 项。", "",
             *["- " + name + (" 未通过或跳过" if name in failures else " 通过") for name in names],
             "", "## 覆盖范围", "",
             f"- 对照 119 项、分组和依赖闭包，核验 {len(read(ROOT / 'candidates/plugins.lock.json'))} 个候选锁、固定提交、版本清单、配置段、导入与下载地址、脱敏配置语法子集和工作流授权。",
             "- 自建样本覆盖正则、近似路径、JQ 空值和结构变化。游戏时光用已核验纯函数与内联 JQ 对照。",
             "- 模拟超时、重定向、缓存篡改、语法异常、循环引用、规则冲突、上游差异及旧提交读取。回滚在内存读取历史字节。",
             "", "## 冻结的上游证据", "",
             f"python -m audit_tools.collect --network 采集图中 {len(scripts)} 个 JS 节点，Acorn 解析 {parsed} 个，{wrapped} 个依赖函数包裹语义。上游脚本只做静态解析。",
             "", "## 未验证", "",
             "未运行 Loon 内核、真实帐号或设备测试。Python 正则、桌面 jq、Node 与工作流文件检查无法证明 iOS 解析、耗电、推送、登录支付、DNS 泄漏或云端运行结果。见 loon-device-checklist.md。"]
    lines += ["", "## 候选逐项模拟覆盖", "",
              "统计实际测试读取的规则。每条复写都有至少一个命中样本，另测近似路径、其他主机和跨插件重复命中。域名项检查完整主机、冲突和锁文件。JQ 使用桌面工具运行正常和结构异常样本。所有项均无运行时 JS，未测 Loon 真机。", "",
              "|文件|精确拒绝域|请求规则|响应 JQ|静态与模拟|", "|---|---:|---:|---:|---|"]
    status = "通过" if result.wasSuccessful() and not result.skipped and result.testsRun else "需核查"
    for path in sorted((ROOT / "candidates/plugins").glob("*.lpx")):
        rules = path.read_text("utf8").splitlines()
        counts = [sum(line.startswith(prefix) for line in rules) for prefix in ("DOMAIN,", "request ", "response ")]
        lines.append(f"|{path.stem}|{counts[0]}|{counts[1]}|{counts[2]}|{status}|")
    CACHE.mkdir(exist_ok=True)
    markdown(CACHE / "test-report.md", lines)
    if not result.wasSuccessful() or result.skipped or not result.testsRun:
        raise SystemExit(1)
    if "--record" in sys.argv:
        markdown(AUDIT / "test-report.md", lines)


if __name__ == "__main__":
    run()
