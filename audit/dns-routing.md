# DNS 与分流核查

## 来源与失败证据

2026-12-13 再查 loon.103516.xyz 和作者所列 loonlab.103516.xyz。系统解析首个主机返回非公网地址，抓取器没有连接该地址。Cloudflare 和 Google 两个 HTTPS 解析端点对两个名字的 A、AAAA 共八次查询均返回 RCODE 3。该时点未取得公网地址，不能推断永久失效。39 条原地址逐条保留，包括 #12、21、23、109。

原 sooyaaabo/Loon 查询返回 404。作者公开 LoonLab 在 c30c1605 的目录只有配置、说明等六项，README 指向 loonlab 子域。该仓库查询 Plugin/Bank.lpx 历史和 Releases 均为空。可莉公开 ProxyResource 树在 b7f70ce6 未发现 lpx、plugin、lsr 文件。原 kelee.one 的 42 个入口直接返回 403。保留这些访问限制，后续仅接受作者开放的明文本、核准地址或合法脱敏导出。[作者说明](https://github.com/sooyaaabo/LoonLab/blob/c30c16056272586d117b8ca74af28905f96273ed/README.md) · [可莉公开仓库](https://github.com/luestr/ProxyResource/tree/b7f70ce6ed207a2225851f0a2827675a3a538fe3)

## 主配置附加资源

完整地址、时间、版本与响应见 [依赖图](dependencies.json) 的 supplemental 及 nodes。摘要列为 SHA-256 前 12 位。

|资源|证据|影响与处理|
|---|---|---|
|LAN_SPLITTER、REGION_SPLITTER|均 HTTP 403|局域网与地区策略顺序不可复现。保留现网副本，不用空规则覆盖。|
|AdRules|353cd42118a7，206201 个非注释行|大量域名后缀继承外部策略，注意内存、加载和误杀。|
|rejectAd|0683ba1c40d8，2745 个非注释行|与 AdRules 和合集重叠，缺原始绑定策略时不能确定实际处置。|
|Sub-Store resource-parser|1785eb27fad7，release 浮动引用|解析订阅可接触节点信息。含动态目标、读写和通知调用，未投喂真实订阅，候选不加载。|
|GeoIP、ASN|均 HTTP 403|MMDB 构建时间和内容未知。模板中的 CN 分类依赖设备可用数据库，需核实版本和命中。|

## 网络路径

- #13、23、25 的 DNS、skip-proxy、HTTPDNS 正文未知。#7 L17 和 #53 L24 拦截公共 DNS 端点。#80 L8–53 含域名、IPv4、IPv6 拒绝和 HTTPDNS 处理。#89 的响应脚本还会变更应用 QUIC 与预解析开关。插件可能令应用回退到系统解析或超时，静态记录无法确认泄漏或网络是否可用。
- #5 L751–753 拦截 4480、4483、9102 三个全局目标端口。#105 的 UDP 443 建议只在注释出现。#53 L46–48 涉及解析与直播 tracker。测试模板保持 v4-only、ipv6-vif=off、system、disable-stun=true、udp-fallback-mode=REJECT 和局域网代理关闭。保留服务器证书校验，未加入全局 QUIC 拒绝、跳过代理或 TUN 绕行。
- 主配置只有单节点线索。模板按交接给出 APNs 后缀直连及 FINAL,🚀，加入 GEOIP,CN,DIRECT 作为待验证近似。原 LAN/国内规则、APNs 例外及策略次序需在副本中补全。节点失效时兜底流量可能失败，已命中直连的服务仍受 DNS 和其他重写影响。微信、银行推送还依赖各自后台接口，不能由 APNs 单条规则证明。
- #22 L16 的 PROXY 需通过插件 policy 参数映射到实际策略组。模板显式映射到 🚀，四个候选本身无 PROXY 规则。Script Hub 仍须用原参数验证，缺省策略不可推测。[官方配置示例](https://nsloon.app/docs/Loon/config-example/) · [通用配置](https://nsloon.app/docs/General/)
