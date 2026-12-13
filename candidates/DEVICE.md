# 一次性设备补充清单

只需提供手头已有、允许分享的明文规则、插件和脱敏转换结果。按下表编号放在本机 audit-input/device/ 下的独立子目录，如 003/original.lpx 与 003/converted.lpx。不要覆盖旧文件。无法导出时写明缺失即可，无需重新安装未知脚本、破解加密或为采样开启敏感拦截。

排除节点、订阅、证书、Cookie、身份请求头、账号、密钥、设备标识、定位、支付正文及真实日志。银行、凭证与哈啰只需规则元信息和开关，不要采集真实业务数据。动态转换请附开关、规则类型、目标格式和策略组名称的脱敏对应，不要提交含查询参数的原始分享链接。已有源码的项目不用再次提供。

## 缺转换结果的 18 个编号


- [ ] #3 基础去广告 · `StartUpAds.conf`
- [ ] #15 日历 · `iDailyAds.conf`
- [ ] #29 Spotify · `spotify.conf`
- [ ] #39 12306 · `12306.js`
- [ ] #49 百度网盘 · `bdpan.unlock.js`
- [ ] #50 百度网盘 · `bdpan.ads.js`
- [ ] #56 车来了 · `CheLaiLeAds.conf`
- [ ] #64 高德 · `AmapAds.conf`
- [ ] #75 酷狗 · `KuGou.sgmodule`
- [ ] #77 芒果TV · `mgtv_vip.snippet`
- [ ] #86 汽水音乐 · `QiShuiMusicAds.conf`
- [ ] #94 网易云音乐 · `NeteaseAds.conf`
- [ ] #95 微信小程序 · `Applet.conf`
- [ ] #98 微博 · `WeiboAds.conf`
- [ ] #102 闲鱼 · `GoofishAds.conf`
- [ ] #105 小红书 · `XiaoHongShuAds.conf`
- [ ] #116 知乎 · `zhihu.ads.js`
- [ ] #118 中国广电 · `ChinaBroadAds.conf`

## 缺入口明文的 82 个编号

- [ ] #1 基础去广告 · `Remove_ads_by_keli.lpx`
- [ ] #2 基础去广告 · `StartUpAds.lpx`
- [ ] #4 基础去广告 · `BlockAds.lpx`
- [ ] #8 基础去广告 · `CMS_Adblock.lpx`
- [ ] #9 网页 · `WebPage.lpx`
- [ ] #12 Cookie任务 · `CookieTask.lpx`（保持禁用）
- [ ] #13 DNS · `Prevent_DNS_Leaks.lpx`
- [ ] #16 GitHub · `GitHub.lpx`
- [ ] #17 工具 · `LoonGallery.lpx`
- [ ] #18 音乐工具 · `Listenify.lpx`
- [ ] #19 重定向 · `Redirect.lpx`
- [ ] #20 转换工具 · `Script-Hub.lpx`
- [ ] #21 转换工具 · `Script-Hub.lpx`
- [ ] #23 DNS/绕过 · `SkipProxy.lpx`
- [ ] #24 Spotify · `Spotify_CN.lpx`
- [ ] #25 DNS · `Block_HTTPDNS.lpx`
- [ ] #26 基础去广告 · `BlockAdvertisers.lpx`
- [ ] #27 Spotify · `Spotify.lpx`
- [ ] #28 Spotify · `Spotify_remove_ads.lpx`
- [ ] #30 Spotify · `Spotify_lyrics_translation.lpx`
- [ ] #34 搜索 · `QuickSearch.lpx`
- [ ] #35 123云盘 · `123Pan.lpx`
- [ ] #36 123云盘 · `123NetWorkDisk_remove_ads.lpx`
- [ ] #37 12306 · `Railway12306.lpx`
- [ ] #38 12306 · `12306_remove_ads.lpx`
- [ ] #40 阿里云盘 · `Alipan.lpx`
- [ ] #41 阿里云盘 · `AliYunDrive_remove_ads.lpx`
- [ ] #42 爱奇艺 · `IQIYI.lpx`
- [ ] #43 爱奇艺 · `iQiYi_Video_remove_ads.lpx`
- [ ] #45 百度贴吧 · `BaiduTieba.lpx`
- [ ] #46 百度贴吧 · `Tieba_remove_ads.lpx`
- [ ] #47 百度网盘 · `BaiduNetDisk.lpx`
- [ ] #48 百度网盘 · `BaiduNetDisk_remove_ads.lpx`
- [ ] #52 哔哩哔哩 · `BiliBili.Enhanced.plugin`
- [ ] #54 哔哩哔哩 · `Bilibili.lpx`
- [ ] #55 哔哩哔哩 · `Bilibili_remove_ads.lpx`
- [ ] #58 得物 · `Dewu_remove_ads.lpx`
- [ ] #59 滴滴 · `DiDi.lpx`
- [ ] #60 滴滴 · `DiDi_remove_ads.lpx`
- [ ] #61 飞猪 · `TaobaoTravel_remove_ads.lpx`
- [ ] #62 高德 · `Amap.lpx`
- [ ] #63 高德 · `Amap_remove_ads.lpx`
- [ ] #66 虎扑 · `HUPU.lpx`
- [ ] #67 虎扑 · `HUPU_remove_ads.lpx`
- [ ] #68 汉庭 · `HantingHotels_remove_ads.lpx`
- [ ] #69 驾考宝典 · `JiaKaoBaoDian_remove_ads.lpx`
- [ ] #70 京东 · `JingDong.lpx`
- [ ] #71 京东 · `JD_remove_ads.lpx`
- [ ] #72 夸克 · `QuarkBrowser_remove_ads.lpx`
- [ ] #73 酷狗 · `KuGou_remove_ads.lpx`
- [ ] #76 电视助手 · `TV_Assistant_remove_ads.lpx`
- [ ] #78 芒果TV · `MangoTV.lpx`
- [ ] #79 芒果TV · `MangoTV_remove_ads.lpx`
- [ ] #81 拼多多 · `PinDuoDuo.lpx`
- [ ] #82 拼多多 · `PinDuoDuo_remove_ads.lpx`
- [ ] #83 前程无忧 · `51Job_remove_ads.lpx`
- [ ] #84 汽水音乐 · `SodaMusic.lpx`
- [ ] #85 汽水音乐 · `SodaMusic_remove_ads.lpx`
- [ ] #87 淘宝 · `TaoBao.lpx`
- [ ] #88 淘宝 · `Taobao_remove_ads.lpx`
- [ ] #90 腾讯视频 · `TencentVideo.lpx`
- [ ] #91 腾讯视频 · `Tencent_Video_remove_ads.lpx`
- [ ] #92 网易云音乐 · `NeteaseMusic.lpx`
- [ ] #93 网易云音乐 · `NeteaseCloudMusic_remove_ads.lpx`
- [ ] #96 微博 · `WeiBo.lpx`
- [ ] #97 微博 · `Weibo_remove_ads.lpx`
- [ ] #99 向日葵 · `OraySunlogin_remove_ads.lpx`
- [ ] #100 闲鱼 · `Goofish.lpx`
- [ ] #101 闲鱼 · `FleaMarket_remove_ads.lpx`
- [ ] #103 小红书 · `RedNote.lpx`
- [ ] #104 小红书 · `RedPaper_remove_ads.lpx`
- [ ] #107 迅雷 · `ThunderCloudDisk.lpx`
- [ ] #108 迅雷 · `XunLei_remove_ads.lpx`
- [ ] #109 银行 · `Bank.lpx`
- [ ] #110 优酷 · `YoukuVideo.lpx`
- [ ] #111 优酷 · `YouKu_Video_remove_ads.lpx`
- [ ] #112 YouTube · `YouTube_remove_ads.lpx`
- [ ] #113 YouTube · `YouTubeSubtitlesTranslation.lpx`
- [ ] #114 知乎 · `ZhiHu.lpx`
- [ ] #115 知乎 · `Zhihu_remove_ads.lpx`
- [ ] #117 中国联通 · `ChinaUnicom.lpx`
- [ ] #119 中国移动 · `ChinaMobile.lpx`

## 设备功能验证

请一次记录 iOS、Loon Build、App 版本、是否命中、是否误拦、禁用后是否恢复。优先核对 12306 空素材、点评开屏、美团购物车、腾讯视频播放和 SDK 共享域影响。仅在需要时提供自造的等结构 JSON。详见 [设备清单](../audit/loon-device-checklist.md)。
