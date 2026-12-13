# 原插件与候选对照

[返回安装中心](README.md) · 93 个编号有同类候选，26 个暂无同类候选。没有任何一项取得整包替换验收。编号是比对范围，原入口不可读时仅表示功能方向接近。脚本、转换、会员、字幕及工具等独有功能仍需保留原记录，不要批量删除。#11、#12、#74 继续保持禁用。

- #57 的搜索发现和热点已纳入大众点评，额外合并开屏与广告购物。可仅对这两条搜索规则做切换试验。
- #80 的启动图、顶部横幅、搜索词和交叉推荐转成原生 JQ。保留旧配置中的其他需求，勿同时处理相同响应。
- #65 仅替代第三方 SDK 规则。#89 改成独立域名方案，无原二进制过滤功能。测试精简版时在副本中停用原项，避免原脚本仍接触业务数据。
- #3、#5–7 合集按具体功能分散给通用与各 App 插件。通用两项没有集成全部专用插件。#30 的歌词翻译、#32 和 #74 的会员相关功能均不在替换范围内。

## 暂无对应候选

- #9 网页 `WebPage.lpx`
- #10 转换工具 `ScriptHub.Loon.plugin`
- #11 Cookie任务（原禁用） `cookies.plugin`
- #12 Cookie任务（原禁用） `CookieTask.lpx`
- #13 DNS `Prevent_DNS_Leaks.lpx`
- #14 转换/合集待确认 `ddgksf2Loon.lpx`
- #16 GitHub `GitHub.lpx`
- #17 工具 `LoonGallery.lpx`
- #18 音乐工具 `Listenify.lpx`
- #19 重定向 `Redirect.lpx`
- #20 转换工具 `Script-Hub.lpx`
- #21 转换工具 `Script-Hub.lpx`
- #22 转换工具 `script-hub.loon.plugin`
- #23 DNS/绕过 `SkipProxy.lpx`
- #25 DNS `Block_HTTPDNS.lpx`
- #33 重定向 `YuRedirect.lpx`
- #34 搜索 `QuickSearch.lpx`
- #35 123云盘 `123Pan.lpx`
- #36 123云盘 `123NetWorkDisk_remove_ads.lpx`
- #40 阿里云盘 `Alipan.lpx`
- #41 阿里云盘 `AliYunDrive_remove_ads.lpx`
- #72 夸克 `QuarkBrowser_remove_ads.lpx`
- #76 电视助手 `TV_Assistant_remove_ads.lpx`
- #109 银行 `Bank.lpx`
- #112 YouTube `YouTube_remove_ads.lpx`
- #113 YouTube `YouTubeSubtitlesTranslation.lpx`

## 逐项对照

|编号与类别|原入口|证据可用性|仅供对照的候选源码|
|---|---|---|---|
|#1 基础去广告|`Remove_ads_by_keli.lpx`|未取得可复核正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#2 基础去广告|`StartUpAds.lpx`|未取得可复核正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#3 基础去广告|`StartUpAds.conf`|仅上游正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#4 基础去广告|`BlockAds.lpx`|未取得可复核正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#5 基础去广告|`blockAds.plugin`|入口正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)、[中国广电](plugins/ChinaBroadnet.lpx)、[游戏时光](plugins/VGTime.lpx)|
|#6 基础去广告|`adultraplus.plugin`|入口正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)、[中国广电](plugins/ChinaBroadnet.lpx)、[游戏时光](plugins/VGTime.lpx)|
|#7 基础去广告|`myblockads.lpx`|入口正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#8 基础去广告|`CMS_Adblock.lpx`|未取得可复核正文|[通用开屏 · 精选](plugins/LaunchLite.lpx)、[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#9 网页|`WebPage.lpx`|未取得可复核正文|无|
|#10 转换工具|`ScriptHub.Loon.plugin`|入口正文|无|
|#11 Cookie任务（原禁用）|`cookies.plugin`|入口正文|无|
|#12 Cookie任务（原禁用）|`CookieTask.lpx`|未取得可复核正文|无|
|#13 DNS|`Prevent_DNS_Leaks.lpx`|未取得可复核正文|无|
|#14 转换/合集待确认|`ddgksf2Loon.lpx`|入口正文|无|
|#15 日历|`iDailyAds.conf`|仅上游正文|[iDaily 系列](plugins/IDaily.lpx)|
|#16 GitHub|`GitHub.lpx`|未取得可复核正文|无|
|#17 工具|`LoonGallery.lpx`|未取得可复核正文|无|
|#18 音乐工具|`Listenify.lpx`|未取得可复核正文|无|
|#19 重定向|`Redirect.lpx`|未取得可复核正文|无|
|#20 转换工具|`Script-Hub.lpx`|未取得可复核正文|无|
|#21 转换工具|`Script-Hub.lpx`|未取得可复核正文|无|
|#22 转换工具|`script-hub.loon.plugin`|入口正文|无|
|#23 DNS/绕过|`SkipProxy.lpx`|未取得可复核正文|无|
|#24 Spotify|`Spotify_CN.lpx`|未取得可复核正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#25 DNS|`Block_HTTPDNS.lpx`|未取得可复核正文|无|
|#26 基础去广告|`BlockAdvertisers.lpx`|未取得可复核正文|[通用广告 · 精确域名](plugins/AdHosts.lpx)|
|#27 Spotify|`Spotify.lpx`|未取得可复核正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#28 Spotify|`Spotify_remove_ads.lpx`|未取得可复核正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#29 Spotify|`spotify.conf`|仅上游正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#30 Spotify|`Spotify_lyrics_translation.lpx`|未取得可复核正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#31 Spotify|`spotify.plugin`|入口正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#32 Spotify|`SpotifyPremium.plugin`|入口正文|[Spotify · 普通广告](plugins/SpotifyAds.lpx)|
|#33 重定向|`YuRedirect.lpx`|入口正文|无|
|#34 搜索|`QuickSearch.lpx`|未取得可复核正文|无|
|#35 123云盘|`123Pan.lpx`|未取得可复核正文|无|
|#36 123云盘|`123NetWorkDisk_remove_ads.lpx`|未取得可复核正文|无|
|#37 12306|`Railway12306.lpx`|未取得可复核正文|[铁路 12306](plugins/Railway.lpx)|
|#38 12306|`12306_remove_ads.lpx`|未取得可复核正文|[铁路 12306](plugins/Railway.lpx)|
|#39 12306|`12306.js`|仅上游正文|[铁路 12306](plugins/Railway.lpx)|
|#40 阿里云盘|`Alipan.lpx`|未取得可复核正文|无|
|#41 阿里云盘|`AliYunDrive_remove_ads.lpx`|未取得可复核正文|无|
|#42 爱奇艺|`IQIYI.lpx`|未取得可复核正文|[爱奇艺](plugins/IQiyi.lpx)|
|#43 爱奇艺|`iQiYi_Video_remove_ads.lpx`|未取得可复核正文|[爱奇艺](plugins/IQiyi.lpx)|
|#44 百度网盘|`BaiduCloud.plugin`|入口正文|[百度网盘](plugins/BaiduPan.lpx)|
|#45 百度贴吧|`BaiduTieba.lpx`|未取得可复核正文|[百度贴吧](plugins/Tieba.lpx)|
|#46 百度贴吧|`Tieba_remove_ads.lpx`|未取得可复核正文|[百度贴吧](plugins/Tieba.lpx)|
|#47 百度网盘|`BaiduNetDisk.lpx`|未取得可复核正文|[百度网盘](plugins/BaiduPan.lpx)|
|#48 百度网盘|`BaiduNetDisk_remove_ads.lpx`|未取得可复核正文|[百度网盘](plugins/BaiduPan.lpx)|
|#49 百度网盘|`bdpan.unlock.js`|仅上游正文|[百度网盘](plugins/BaiduPan.lpx)|
|#50 百度网盘|`bdpan.ads.js`|仅上游正文|[百度网盘](plugins/BaiduPan.lpx)|
|#51 哔哩哔哩|`BiliBili.ADBlock.plugin`|入口正文|[哔哩哔哩](plugins/Bili.lpx)|
|#52 哔哩哔哩|`BiliBili.Enhanced.plugin`|未取得可复核正文|[哔哩哔哩](plugins/Bili.lpx)|
|#53 哔哩哔哩|`bilibili.lpx`|入口正文|[哔哩哔哩](plugins/Bili.lpx)|
|#54 哔哩哔哩|`Bilibili.lpx`|未取得可复核正文|[哔哩哔哩](plugins/Bili.lpx)|
|#55 哔哩哔哩|`Bilibili_remove_ads.lpx`|未取得可复核正文|[哔哩哔哩](plugins/Bili.lpx)|
|#56 车来了|`CheLaiLeAds.conf`|仅上游正文|[车来了](plugins/Chelaile.lpx)|
|#57 大众点评|`Dianping_Search.lpx`|入口正文|[大众点评](plugins/DianpingSearch.lpx)|
|#58 得物|`Dewu_remove_ads.lpx`|未取得可复核正文|[得物](plugins/Dewu.lpx)|
|#59 滴滴|`DiDi.lpx`|未取得可复核正文|[滴滴出行 · 个人页](plugins/Didi.lpx)|
|#60 滴滴|`DiDi_remove_ads.lpx`|未取得可复核正文|[滴滴出行 · 个人页](plugins/Didi.lpx)|
|#61 飞猪|`TaobaoTravel_remove_ads.lpx`|未取得可复核正文|[飞猪](plugins/Fliggy.lpx)|
|#62 高德|`Amap.lpx`|未取得可复核正文|[高德地图](plugins/AMap.lpx)|
|#63 高德|`Amap_remove_ads.lpx`|未取得可复核正文|[高德地图](plugins/AMap.lpx)|
|#64 高德|`AmapAds.conf`|仅上游正文|[高德地图](plugins/AMap.lpx)|
|#65 哈啰|`helloobike.lpx`|入口正文|[哈啰 · SDK 精简](plugins/HelloLite.lpx)|
|#66 虎扑|`HUPU.lpx`|未取得可复核正文|[虎扑](plugins/Hupu.lpx)|
|#67 虎扑|`HUPU_remove_ads.lpx`|未取得可复核正文|[虎扑](plugins/Hupu.lpx)|
|#68 汉庭|`HantingHotels_remove_ads.lpx`|未取得可复核正文|[华住会 · 汉庭](plugins/Huazhu.lpx)|
|#69 驾考宝典|`JiaKaoBaoDian_remove_ads.lpx`|未取得可复核正文|[驾考宝典](plugins/DriveExam.lpx)|
|#70 京东|`JingDong.lpx`|未取得可复核正文|[京东](plugins/JD.lpx)|
|#71 京东|`JD_remove_ads.lpx`|未取得可复核正文|[京东](plugins/JD.lpx)|
|#72 夸克|`QuarkBrowser_remove_ads.lpx`|未取得可复核正文|无|
|#73 酷狗|`KuGou_remove_ads.lpx`|未取得可复核正文|[酷狗音乐](plugins/Kugou.lpx)|
|#74 酷狗（原禁用）|`kugouvip.lpx`|入口正文|[酷狗音乐](plugins/Kugou.lpx)|
|#75 酷狗|`KuGou.sgmodule`|仅上游正文|[酷狗音乐](plugins/Kugou.lpx)|
|#76 电视助手|`TV_Assistant_remove_ads.lpx`|未取得可复核正文|无|
|#77 芒果TV|`mgtv_vip.snippet`|仅上游正文|[芒果 TV](plugins/Mango.lpx)|
|#78 芒果TV|`MangoTV.lpx`|未取得可复核正文|[芒果 TV](plugins/Mango.lpx)|
|#79 芒果TV|`MangoTV_remove_ads.lpx`|未取得可复核正文|[芒果 TV](plugins/Mango.lpx)|
|#80 美团|`MT.lpx`|入口正文|[美团](plugins/MT.lpx)|
|#81 拼多多|`PinDuoDuo.lpx`|未取得可复核正文|[拼多多](plugins/PDD.lpx)|
|#82 拼多多|`PinDuoDuo_remove_ads.lpx`|未取得可复核正文|[拼多多](plugins/PDD.lpx)|
|#83 前程无忧|`51Job_remove_ads.lpx`|未取得可复核正文|[前程无忧](plugins/Job51.lpx)|
|#84 汽水音乐|`SodaMusic.lpx`|未取得可复核正文|[汽水音乐](plugins/Qishui.lpx)|
|#85 汽水音乐|`SodaMusic_remove_ads.lpx`|未取得可复核正文|[汽水音乐](plugins/Qishui.lpx)|
|#86 汽水音乐|`QiShuiMusicAds.conf`|仅上游正文|[汽水音乐](plugins/Qishui.lpx)|
|#87 淘宝|`TaoBao.lpx`|未取得可复核正文|[淘宝](plugins/Taobao.lpx)|
|#88 淘宝|`Taobao_remove_ads.lpx`|未取得可复核正文|[淘宝](plugins/Taobao.lpx)|
|#89 腾讯视频|`TxvideoAD.lpx`|入口正文|[腾讯视频 · 广告域名](plugins/TxvideoAD.lpx)|
|#90 腾讯视频|`TencentVideo.lpx`|未取得可复核正文|[腾讯视频 · 广告域名](plugins/TxvideoAD.lpx)|
|#91 腾讯视频|`Tencent_Video_remove_ads.lpx`|未取得可复核正文|[腾讯视频 · 广告域名](plugins/TxvideoAD.lpx)|
|#92 网易云音乐|`NeteaseMusic.lpx`|未取得可复核正文|[网易云音乐](plugins/CloudMusic.lpx)|
|#93 网易云音乐|`NeteaseCloudMusic_remove_ads.lpx`|未取得可复核正文|[网易云音乐](plugins/CloudMusic.lpx)|
|#94 网易云音乐|`NeteaseAds.conf`|仅上游正文|[网易云音乐](plugins/CloudMusic.lpx)|
|#95 微信小程序|`Applet.conf`|仅上游正文|[微信小程序 · 顺丰与便利蜂](plugins/MiniAds.lpx)|
|#96 微博|`WeiBo.lpx`|未取得可复核正文|[微博](plugins/Weibo.lpx)|
|#97 微博|`Weibo_remove_ads.lpx`|未取得可复核正文|[微博](plugins/Weibo.lpx)|
|#98 微博|`WeiboAds.conf`|仅上游正文|[微博](plugins/Weibo.lpx)|
|#99 向日葵|`OraySunlogin_remove_ads.lpx`|未取得可复核正文|[向日葵](plugins/Sunlogin.lpx)|
|#100 闲鱼|`Goofish.lpx`|未取得可复核正文|[闲鱼](plugins/Goofish.lpx)|
|#101 闲鱼|`FleaMarket_remove_ads.lpx`|未取得可复核正文|[闲鱼](plugins/Goofish.lpx)|
|#102 闲鱼|`GoofishAds.conf`|仅上游正文|[闲鱼](plugins/Goofish.lpx)|
|#103 小红书|`RedNote.lpx`|未取得可复核正文|[小红书](plugins/RedNote.lpx)|
|#104 小红书|`RedPaper_remove_ads.lpx`|未取得可复核正文|[小红书](plugins/RedNote.lpx)|
|#105 小红书|`XiaoHongShuAds.conf`|仅上游正文|[小红书](plugins/RedNote.lpx)|
|#106 迅雷|`thunder.plugin`|入口正文|[迅雷](plugins/Xunlei.lpx)|
|#107 迅雷|`ThunderCloudDisk.lpx`|未取得可复核正文|[迅雷](plugins/Xunlei.lpx)|
|#108 迅雷|`XunLei_remove_ads.lpx`|未取得可复核正文|[迅雷](plugins/Xunlei.lpx)|
|#109 银行|`Bank.lpx`|未取得可复核正文|无|
|#110 优酷|`YoukuVideo.lpx`|未取得可复核正文|[优酷](plugins/Youku.lpx)|
|#111 优酷|`YouKu_Video_remove_ads.lpx`|未取得可复核正文|[优酷](plugins/Youku.lpx)|
|#112 YouTube|`YouTube_remove_ads.lpx`|未取得可复核正文|无|
|#113 YouTube|`YouTubeSubtitlesTranslation.lpx`|未取得可复核正文|无|
|#114 知乎|`ZhiHu.lpx`|未取得可复核正文|[知乎](plugins/Zhihu.lpx)|
|#115 知乎|`Zhihu_remove_ads.lpx`|未取得可复核正文|[知乎](plugins/Zhihu.lpx)|
|#116 知乎|`zhihu.ads.js`|仅上游正文|[知乎](plugins/Zhihu.lpx)|
|#117 中国联通|`ChinaUnicom.lpx`|未取得可复核正文|[中国联通](plugins/Unicom.lpx)|
|#118 中国广电|`ChinaBroadAds.conf`|仅上游正文|[中国广电](plugins/ChinaBroadnet.lpx)|
|#119 中国移动|`ChinaMobile.lpx`|未取得可复核正文|[中国移动](plugins/CMCC.lpx)|
