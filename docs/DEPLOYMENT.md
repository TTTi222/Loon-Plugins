# 安装、维护与回滚

## 在设备副本测试

先在设备本地备份现用配置及插件版本。将 configs/audit.lcf 作为差异模板，保留原节点、订阅、证书、直连例外和策略顺序。LOCAL_NODE 未定义，必须替换为本机有效节点。模板按交接基线给出系统 DNS 和 🚀 兜底，GEOIP,CN 只是测试用国内直连近似。检查原有局域网、APNs 和国内域名规则后才可切换副本。

41 项候选固定在 08b1999，原生 Rewrite v2 需 Loon 3.5.1 Build 978 起。按 candidates/plugins.lock.json 验证本地 LF 文本摘要。从 [个人插件中心](../candidates/README.md) 单独导入，或将 [批量片段](../configs/plugins.lcf) 的条目粘贴至现有配置副本的 [Plugin] 节。原策略组不叫 🚀 时先在本地调整。只拦截域名的三项无需解密，其他项目仅按插件声明解密。每次仅开启一项，关闭副本中相同接口的旧规则，按 audit/loon-device-checklist.md 验证。出现异常即停用该项并恢复原副本。保留整套原配置，尤其是未迁移的动态条目。[Loon 复写文档](https://nsloon.app/docs/Rewrite/rewrite_v2/)

## 更新与复核

1. 仓库根目录使用 Python 3.11、Node 24、jq 1.8.1。执行 `python -m audit_tools.verify`。Windows 缓存工具需匹配 tests/test_candidates.py 中的 WinGet 校验值，也可使用 PATH 中受信任的 jq。
2. 有缓存先用 `python -m audit_tools.collect` 离线重建解析结果。无缓存用 `python -m audit_tools.collect --network` 补缺。每个请求完成后保存索引。仅在核查更新时加 --fresh，支持 ETag 时条件请求。受限域名、动态目标、HTML 错误页和缺失依赖按未知处理。遇到中断用普通 --network 续取，先前失败的项需在复查时用 --fresh 重试。
3. `python -m audit_tools.drift` 比对已提交快照和新图。变化返回非零，查看 .audit-cache/drift.json，再按新旧摘要在本地用纯文本比较两个 blob。未变的失败仍属未知。`python -m audit_tools.licenses` 只查公开许可元数据。检查许可证原文、作者、打包依赖及文件例外。
4. 逐文件复核新的数据流和权限。audit/reviews.json 的摘要绑定入口与实际依赖，变更会使旧结论失效。对已复核的项目调用 audit_tools.report.snapshot(closure(url, nodes), nodes) 取得新摘要，人工更新对应 finding 和 risk。禁止批量签认。完整检查缓存图、许可证和输入后才能运行 `python -m audit_tools.report --write-reviewed-snapshot`，再运行 `python -m audit_tools.state` 与 `python -m audit_tools.verify --record`。检查差异和工作树，暂存明确路径后运行 `python -m audit_tools.guard`。
5. 提交开发分支、只读 CI、人工审核、设备验收，全部通过后另由维护者发布。旧转换器只做离线核对，ZenmoFeiShi/Qx 公开再分发许可待确认。开发分支不会关闭 main 已存在的定时工作流，维护者需单独审查旧发布变量和运行记录。

### 读取云端差异

在 Actions 的比较步骤查找 `Drift`。ref 为审计图中 URL 的 UTF-8 SHA-256 前 16 位，ids 汇总变化前后可达该节点的清单编号，包含单独检查的替代入口。supplemental 表示未关联清单入口。type 是内容分类或请求状态，sha 显示内容摘要前 16 位。查找时在仓库根目录运行以下命令，只列出冻结图中的指纹与类型。

```sh
python -c "from audit_tools.report import AUDIT,read,digest; print(*[(digest(u.encode())[:16],n.get('format',n['status'])) for u,n in read(AUDIT/'dependencies.json')['nodes'].items()],sep=chr(10))"
```

本地隔离区有新图时可用同一方法核对 graph.json。前缀只用于定位，更新必须比对完整哈希和原文。HTML 展示页也可能变化，不能由此认定脚本发生变更。未核实前保持阻断。

## 回滚

设备端关闭新候选、切回备份并重连，检查 DNS、直连、代理、推送和登录。仓库端从已验证 SHA 读取同一版本的插件、锁和授权记录，创建独立修复提交并重跑测试。前四项旧版本可从 9574717 读取，例如 `git show 9574717:candidates/plugins/IDaily.lpx`。新增项没有上个审定版本，应直接停用并恢复设备副本。禁止强制推送、覆盖正式路径或把已过期的评审结果套到新字节。
