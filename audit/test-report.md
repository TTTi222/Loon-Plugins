# 测试记录

2026-12-13T16:44:06+00:00

Python 3.11.9，Windows，Node v24.22.3，jq-1.8.1。

运行命令为 `python -m audit_tools.verify --record`。可用 `python -m unittest discover -s tests -v` 逐项重放。

共运行 22 项，失败 0 项，错误 0 项，跳过 0 项。

- test_audit.Evidence.test_inventory_and_handoff 通过
- test_audit.Evidence.test_protected_assets 通过
- test_audit.Evidence.test_reviewed_code_pin 通过
- test_audit.Evidence.test_state_and_review_fingerprints 通过
- test_audit.Evidence.test_template 通过
- test_audit.Evidence.test_workflow 通过
- test_audit.Isolation.test_cache_and_network_failure 通过
- test_audit.Isolation.test_conflict_and_dependencies 通过
- test_audit.Isolation.test_drift_and_rollback 通过
- test_audit.Isolation.test_drift_diagnostics 通过
- test_audit.Isolation.test_sensitive_content 通过
- test_audit.Isolation.test_sources_and_redirects 通过
- test_audit.Isolation.test_static_parser_handles_errors 通过
- test_candidates.Candidates.test_domain_only_and_shared_hosts 通过
- test_candidates.Candidates.test_each_jq_against_invalid_shapes 通过
- test_candidates.Candidates.test_idaily_json_scope 通过
- test_candidates.Candidates.test_lock_and_grammar 通过
- test_candidates.Candidates.test_native_response_filters 通过
- test_candidates.Candidates.test_navigation_and_schema_drift 通过
- test_candidates.Candidates.test_posters_and_schema_drift 通过
- test_candidates.Candidates.test_routes_and_near_misses 通过
- test_candidates.Candidates.test_vgtime_reviewed_js_and_native_equivalence 通过

## 覆盖范围

- 对照 119 项、分组和依赖闭包，核验 41 个候选锁、固定提交、版本清单、配置段、导入与下载地址、脱敏配置语法子集和工作流授权。
- 自建样本覆盖正则、近似路径、JQ 空值和结构变化。游戏时光用已核验纯函数与内联 JQ 对照。
- 模拟超时、重定向、缓存篡改、语法异常、循环引用、规则冲突、上游差异及旧提交读取。回滚在内存读取历史字节。

## 冻结的上游证据

python -m audit_tools.collect --network 采集图中 257 个 JS 节点，Acorn 解析 257 个，2 个依赖函数包裹语义。上游脚本只做静态解析。

## 未验证

未运行 Loon 内核、真实帐号或设备测试。Python 正则、桌面 jq、Node 与工作流文件检查无法证明 iOS 解析、耗电、推送、登录支付、DNS 泄漏或云端运行结果。见 loon-device-checklist.md。

## 候选逐项模拟覆盖

统计实际测试读取的规则。每条复写都有至少一个命中样本，另测近似路径、其他主机和跨插件重复命中。域名项检查完整主机、冲突和锁文件。JQ 使用桌面工具运行正常和结构异常样本。所有项均无运行时 JS，未测 Loon 真机。

|文件|精确拒绝域|请求规则|响应 JQ|静态与模拟|
|---|---:|---:|---:|---|
|AdHosts|12|0|0|通过|
|AMap|0|4|0|通过|
|BaiduPan|0|5|0|通过|
|Bili|0|0|5|通过|
|Chelaile|0|6|0|通过|
|ChinaBroadnet|0|1|2|通过|
|CloudMusic|0|6|0|通过|
|CMCC|0|1|0|通过|
|Dewu|0|1|0|通过|
|DianpingSearch|0|4|0|通过|
|Didi|0|0|1|通过|
|DriveExam|0|2|0|通过|
|Fliggy|0|3|0|通过|
|Goofish|0|4|2|通过|
|HelloLite|0|9|0|通过|
|Huazhu|0|1|0|通过|
|Hupu|0|3|0|通过|
|IDaily|0|3|1|通过|
|IQiyi|0|2|0|通过|
|JD|0|3|0|通过|
|Job51|0|4|0|通过|
|Kugou|5|0|0|通过|
|LaunchLite|0|7|0|通过|
|Mango|0|4|0|通过|
|MiniAds|0|2|0|通过|
|MT|0|3|4|通过|
|PDD|0|4|0|通过|
|Qishui|0|4|2|通过|
|Railway|0|0|1|通过|
|RedNote|0|2|3|通过|
|SpotifyAds|0|2|0|通过|
|Sunlogin|0|3|0|通过|
|Taobao|0|2|0|通过|
|Tieba|0|2|0|通过|
|TxvideoAD|6|0|0|通过|
|Unicom|0|2|0|通过|
|VGTime|0|0|1|通过|
|Weibo|1|2|0|通过|
|Xunlei|0|2|0|通过|
|Youku|0|2|0|通过|
|Zhihu|0|6|0|通过|
