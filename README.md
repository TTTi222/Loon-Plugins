# Loon-Plugins

**[打开个人插件中心，选择 41 个独立安装地址](candidates/README.md)** · [批量导入片段](configs/plugins.lcf) · [原编号替换表](candidates/REPLACEMENTS.md) · [一次性补充清单](candidates/DEVICE.md)

候选 v1.1 采用原生规则和内联 JQ，无外部脚本。三项纯域名拦截无需解密。请在副本中按需测试，先停用同接口旧规则。批量片段默认全关。[配置模板](configs/audit.lcf) 需在设备本地补齐参数。原正式插件保持不变。

[项目进度](AUDIT_PROGRESS.md) · [原插件审计](audit/security-report.md) · [安装与回滚](docs/DEPLOYMENT.md)

|审查内容|文件|
|---|---|
|来源、作者与版本|[119 项索引](audit/inventory.json) · [许可证](audit/licenses.md) · [依赖图](audit/dependencies.json)|
|风险及隔离|[优先处理项与哈啰数据流](audit/risks.md) · [权限](audit/permissions.md) · [MITM](audit/mitm.md) · [DNS 与分流](audit/dns-routing.md)|
|功能与冲突|[逐项矩阵](audit/feature-matrix.md) · [优化前后对照](audit/comparison.md) · [候选版本锁](candidates/plugins.lock.json)|
|验收与恢复|[本地测试](audit/test-report.md) · [真机清单](audit/loon-device-checklist.md) · [交接](HANDOFF.md)|

本仓库主要用于个人学习、网络规则研究及 Loon 插件管理，按需适配来自不同作者、不同代理工具的规则与脚本。

## 项目功能

- 获取上游规则与脚本，按插件进行独立适配。
- 将 Quantumult X 重写规则转换为 Loon 插件格式。
- 检查 JavaScript 语法、脚本接口、规则格式及 MITM 域名。
- 通过开发分支推送或手动触发 GitHub Actions 检查上游差异，仅输出审核结果。
- 后续可按需扩展 Surge、Stash 等来源；具体兼容性以各插件适配情况为准。

## 目录说明

| 目录 | 用途 |
| --- | --- |
| `plugins/` | 生成的 Loon 插件及版本信息 |
| `scripts/` | 适配后的 JavaScript 脚本 |
| `converters/` | 独立的插件转换程序 |
| `.github/workflows/` | 自动同步与检查工作流 |
| `docs/` | 部署及维护说明 |

## 插件来源与适配记录

| 插件 | 原作者 | 上游来源 | 远程订阅 | 测试状态 |
| :--- | :--- | :---: | :---: | :---: |
| 腾讯视频净化 | ZenMoFiShi | [源码](https://github.com/ZenmoFeiShi/Qx/blob/main/TxvideoAD.snippet) | [LPX](https://raw.githubusercontent.com/TTTi222/Loon-Plugins/main/plugins/TxvideoAD.lpx) | 静态通过 |
| 美团净化 | ZenMoFiShi | [源码](https://github.com/ZenmoFeiShi/Qx/blob/main/MT.snippet) | [LPX](https://raw.githubusercontent.com/TTTi222/Loon-Plugins/main/plugins/MT.lpx) | 模拟通过 |
| 哈啰净化 | ZenMoFiShi | [源码](https://github.com/ZenmoFeiShi/Qx/blob/main/helloobike.snippet) | [LPX](https://raw.githubusercontent.com/TTTi222/Loon-Plugins/main/plugins/helloobike.lpx) | 模拟通过 |

### 适配说明

- **腾讯视频**：适配二进制请求及响应接口。
- **美团**：直接引用经过检查的上游 JS；域名通配符需要 Loon Build 1008 或以上版本。
- **哈啰**：适配本地存储及模拟响应；请求上下文缺失时原样放行。

以上插件均尚未完成 Loon 真机验证。当前三个插件的上游均声明仅供学习与自用，公开再分发授权尚未独立确认。

新增插件时，应分别记录原作者、上游地址、许可证或使用声明、适配范围及测试状态。本表不代表原作者已经授权本仓库公开再分发其作品。

## 自动更新

本分支以只读检查替代旧的三个同步发布任务。默认分支工作流由维护者单独处理。美团引用固定上游提交的 JS，DOMAIN-WILDCARD 需 Build 1008+。本地转换器入口核对冻结摘要，更新检测、审核与回滚见部署说明。

静态检查不能替代真机测试；上游接口、规则或应用版本变化均可能导致插件失效。

## 使用声明

> [!CAUTION]
> - 本仓库以个人学习、测试、技术研究及兼容性适配为目的，请勿将相关内容用于违法活动、商业销售或未经授权的传播。
> - 请勿在社交媒体、自媒体、论坛或其他公共平台擅自转载、推广及分发本仓库中的第三方资源，并遵守原作者的使用限制及所在地适用法律。

> [!IMPORTANT]
> - **资源来源：** 本仓库收集、整理并适配来自不同作者的网络规则与脚本，尽可能标注原作者、上游链接及适配范围。如发现错误、遗漏或署名不当，欢迎反馈。
> - **版权归属：** 尊重每一位原作者及贡献者的劳动成果。第三方插件、脚本、规则及相关内容的权利归各自权利人所有。本仓库仅进行格式转换、接口适配、自动同步及技术研究，不主张第三方原始作品的著作权，也不代表与相关作者或应用存在官方合作关系。
> - **授权与转载：** 使用、修改、转载及再分发须遵守对应的许可证、原作者声明和适用法律，并保留必要的署名、来源及版权信息。对于仅限自用、未明确授权再分发或明确禁止转载的资源，不应在未获得相应授权的情况下公开发布。个人使用、非商业用途及保留署名均不自动构成再分发授权。
> - **使用风险：** 本仓库资源按现状提供，不保证其准确性、完整性、安全性、合法性、兼容性或持续有效性。使用前请自行评估风险、检查配置并备份必要数据；涉及 MITM、登录、支付、订单或出行等业务时尤其应谨慎。
> - **责任说明：** 对因第三方接口变化、脚本错误、配置冲突或不当使用造成的损失，维护者在适用法律允许的范围内不承担责任。本声明不排除依法不得免除的责任。
> - **侵权处理：** 如权利人认为本仓库内容侵犯其版权或其他合法权益，请通过 [Issues](https://github.com/TTTi222/Loon-Plugins/issues) 联系维护者并提供相关来源及说明，以便核实、修改或移除相关内容。
> - **声明更新：** 本声明可能随项目维护及上游授权情况调整。使用前请阅读最新说明；如对相关条款或资源授权存在异议，请停止使用相应内容。
>
> 第三方资源仍适用各自的原始许可证和使用条件。本声明不授予任何未经权利人许可的权利，也不替代原作者的授权。

## 维护说明

本仓库不保证所有第三方插件持续有效。请根据自身使用环境进行测试，并自行判断是否启用相关规则及 MITM 功能。

新增插件时，优先检查上游授权与兼容性，再决定是否纳入自动发布流程。
