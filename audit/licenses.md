# 来源、版本和授权

按 [来源索引](sources.json) 的 ID 关联 [作者自述](authors.json)、[原始及最终地址和字节摘要](dependencies.json) 和 [许可证查询](license-evidence.json)。未确认作者留空。仓库所有者、文件署名、维护者和打包库的著作权人可能不同。公开可读与再分发许可分开记录。

42 个 GitHub 仓库版本中 17 个取得 SPDX 元数据，含 GPL-3.0 9 个、Apache-2.0 3 个、MIT 3 个、GPL-2.0 和 AGPL-3.0 各 1 个。另有 23 个 404，一个 301 和一个 451。响应缺失、跳转或受限的许可保持未知。节点 license 是仓库级线索，尚需逐文件核实例外、作者和捆绑内容。浮动分支的许可查询时间与脚本快照可能有偏差。

|成果|出处与处理|
|---|---|
|VGTime|#5 L8434 与 #6 L5080 指向同一个 app2smile 脚本。固定 df6366a7024e0b3f0aa3510c5b791eea6f3cba89，核验脚本与原始抓取逐字节一致。保留 [MIT 全文](../reviewed/vgtime/LICENSE.md)、[来源摘要](../reviewed/vgtime/provenance.json) 和 [经审查离线函数](../reviewed/vgtime/filter.cjs)。候选使用 JQ，去掉原脚本的响应正文日志。|
|DianpingSearch、IDaily、ChinaBroadnet|依据已核对的主机、接口与展示行为独立编写，未镜像上游文件。版本摘要和来源 ID 在 [候选锁](../candidates/plugins.lock.json)。上游完整作品授权仍待确认。|
|#57、65、80、89|保留原安装路径。#57 原始作者不明。其余三项依据仓库声明为学习和自用，未核实公开再分发授权。#80 上游 JS 的固定提交和版本文件哈希一致。#65、89 实际 URL 仍跟随 main。|
|其他资源|仅存取证元数据、域名、行号、指纹和分析。传递依赖或混合许可证未清除时保留隔离，不复制到候选。|

核对同版本声明及内容可查 [MIT 许可原文](https://github.com/app2smile/rules/blob/df6366a7024e0b3f0aa3510c5b791eea6f3cba89/LICENSE.md) 和 [上游文件](https://github.com/app2smile/rules/blob/df6366a7024e0b3f0aa3510c5b791eea6f3cba89/js/vgtime.js)。
