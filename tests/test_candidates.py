import hashlib
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "candidates/plugins"
RULE = re.compile(r"^(request|response) if \$\{url\} ~= /(.+)/([i]?)(?: && \$\{response.status\} == 200)? then (.+)$")
PATHS = {
    "VGTime": [("http://app02.vgtime.com:8080/vgtime-app/api/v2/init/ad.json", "jq")],
    **json.loads((ROOT / "tests/routes.json").read_text("utf8")),
    "ChinaBroadnet": [
        ("https://app.10099.com.cn/contact-web/api/version/getFlashScreenPage", "reject(200)"),
        ("https://app.10099.com.cn/contact-web/api/content/qryPosterStand", "jq"),
        ("https://app.10099.com.cn/contact-web/api/content/qryNavigationMenuList", "jq"),
    ],
    "IDaily": [
        ("https://idaily-cdn.idailycdn.com/api/intro", "reject(200)"),
        ("https://idaily-cdn.idailycdn.com/app/idaily_portable/honored", "reject(200)"),
        ("https://icity-pres.2q10.com/api/v3/idly/common/launching", "reject(200)"),
        ("https://app-cdn.2q10.com/app/idays/popups", "reject(200)"),
        ("https://idays-cdn.2q10.com/app/idays/app_ad?x=1", "reject(200)"),
        ("https://app-cdn.2q10.com/app/idaily/honored", "jq"),
    ],
}


def rules(name):
    contents = (FOLDER / (name + ".lpx")).read_text("utf8").splitlines()
    for line in contents:
        if line.startswith(("request ", "response ")):
            match = RULE.fullmatch(line)
            if not match:
                raise ValueError("Malformed candidate rule")
            phase, pattern, flags, action = match.groups()
            if (" && ${response.status} == 200 then " in line) != (phase == "response"):
                raise ValueError("Only successful responses may be filtered")
            yield phase, re.compile(pattern, re.I if flags else 0), action


def jq_binary():
    if os.name == "nt":
        portable = ROOT / ".audit-cache/toolchain/jq.exe"
        if portable.exists():
            if hashlib.sha256(portable.read_bytes()).hexdigest() != "23cb60a1354eed6bcc8d9b9735e8c7b388cd1fdcb75726b93bc299ef22dd9334":
                raise ValueError("jq toolchain checksum mismatch")
            return str(portable)
    return shutil.which("jq") or "jq"


class Candidates(unittest.TestCase):
    def test_lock_and_grammar(self):
        lock = json.loads((ROOT / "candidates/plugins.lock.json").read_text("utf8"))
        self.assertEqual(set(lock), {p.stem for p in FOLDER.iterdir()})
        self.assertEqual(set(lock), set(PATHS))
        for name, entry in lock.items():
            data = (FOLDER / (name + ".lpx")).read_bytes().replace(b"\r\n", b"\n")
            self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
            active = [line for line in data.decode().splitlines() if line and not line.startswith("#")]
            self.assertEqual(entry["dependencies"], [])
            self.assertTrue(entry["domains"] or entry["blocked"])
            for h in entry["domains"] + entry["blocked"]:
                self.assertRegex(h, r"^[a-z0-9-]+(?:\.[a-z0-9-]+)+$")
            if entry["blocked"]:
                block = ["[Rule]"] + ["DOMAIN," + host + ",REJECT" for host in entry["blocked"]]
                self.assertEqual(active[:len(block)], block)
                active = active[len(block):]
            if not entry["domains"]:
                self.assertEqual(active, [])
                continue
            self.assertEqual([line for line in active if line.startswith("[")], ["[Rewrite]", "[MitM]"])
            self.assertEqual(active[-1], "hostname = " + ", ".join(entry["domains"]))
            for line in active[1:-2]:
                self.assertIsNotNone(RULE.fullmatch(line))
            for phase, pattern, action in rules(name):
                self.assertTrue(any(pattern.search(u) for u, _ in PATHS[name]), (name, pattern))
                if phase == "request":
                    self.assertIn(action, {"reject(200)", "reject(404)", "reject_dict(200)", "reject_img(200)"})
                else:
                    self.assertRegex(action, r"^response\.json\.jq\(\x60[^\x60]+\x60\)$")

    def test_routes_and_near_misses(self):
        lock = json.loads((ROOT / "candidates/plugins.lock.json").read_text("utf8"))
        blocked = [h for entry in lock.values() for h in entry["blocked"]]
        self.assertEqual(len(blocked), len(set(blocked)))
        patterns = [(n, p) for n in PATHS for _, p, _ in rules(n)]
        for name, paths in PATHS.items():
            self.assertEqual(set(lock[name]["domains"]), {urlsplit(u).hostname for u, _ in paths})
            self.assertTrue(set(lock[name]["domains"]).isdisjoint(blocked))
            for url, expected in paths:
                with self.subTest(name=name, url=url):
                    self.assertEqual([n for n, p in patterns if p.search(url)], [name])
                    hits = [action for _, pattern, action in rules(name) if pattern.search(url)]
                    self.assertEqual(len(hits), 1)
                    self.assertEqual("jq" if hits[0].startswith("response.json.jq") else hits[0], expected)
                    for other in (url.replace("://", "://unrelated.example/"),
                                  url.replace(urlsplit(url).hostname, urlsplit(url).hostname + ".invalid"),
                                  url.split("/", 3)[0] + "//example.com/pay",
                                  url.split("/", 3)[0] + "/" + url.split("/", 3)[-1].split("/")[0] + "Settings"):
                        self.assertFalse(any(p.search(other) for _, p, _ in rules(name)))
                    if not any("(?:[\\/?]|$)" in pattern.pattern and pattern.search(url)
                               for _, pattern, _ in rules(name)):
                        self.assertFalse(any(p.search(url.split("?")[0]+"Settings") for _, p, _ in rules(name)))
            if name == "JD":
                for query in ["functionId=startOrder", "otherfunctionId=start", "functionId=checkout"]:
                    self.assertFalse(any(p.search("https://api.m.jd.com/client.action?"+query) for _, p, _ in rules(name)))

    def apply_jq(self, name, suffix, data):
        url = next(u for u, action in PATHS[name] if action == "jq" and u.endswith(suffix))
        action, = [a for _, p, a in rules(name) if p.search(url)]
        jq = action.split(chr(96))[1]
        result = subprocess.run([jq_binary(), "-c", jq], input=json.dumps(data).encode(),
                                capture_output=True, check=True, timeout=5)
        return json.loads(result.stdout)

    def test_posters_and_schema_drift(self):
        data = {"data": [{"posterStandName": n, "id": i} for i, n in enumerate(["个人中心入口", "推广", "客服"])], "page": 2}
        self.assertEqual(self.apply_jq("ChinaBroadnet", "qryPosterStand", data),
                         {"data": [data["data"][0], data["data"][2]], "page": 2})
        for abnormal in [None, "error", {}, [], {"data": [None]}, {"data": [{}]}, {"data": {}},
                         {"data": [{"posterStandName": "新版入口"}]}]:
            self.assertEqual(self.apply_jq("ChinaBroadnet", "qryPosterStand", abnormal), abnormal)

    def test_navigation_and_schema_drift(self):
        data = {"data": [{"children": [{"catalogName": "视听"}, {"catalogName": "办理"}, None]}, {}, None]}
        self.assertEqual(self.apply_jq("ChinaBroadnet", "qryNavigationMenuList", data),
                         {"data": [{"children": [{"catalogName": "办理"}, None]}, {}, None]})
        for abnormal in [None, "error", {}, {"data": "unknown"}, {"data": [{"children": {}}]}]:
            self.assertEqual(self.apply_jq("ChinaBroadnet", "qryNavigationMenuList", abnormal), abnormal)

    def test_idaily_json_scope(self):
        data = dict(apps=1, grids=2, banner=3, badge=4, banner_popups=5, detail={"banner": 1})
        self.assertEqual(self.apply_jq("IDaily", "/honored", data), {"detail": {"banner": 1}})
        for abnormal in [None, [1], "message", {"article": "example"}, {"error": 1, "banner": "retry"}]:
            self.assertEqual(self.apply_jq("IDaily", "/honored", abnormal), abnormal)

    def test_native_response_filters(self):
        ordinary = [{"id": 7}, None, {"card_goto": "live", "ads_info": None}]
        def check(name, suffix, before, after):
            before = dict(before, trace=1)
            after = dict(after, trace=1)
            self.assertEqual(self.apply_jq(name, suffix, before), after, (name, suffix))
            self.assertEqual(self.apply_jq(name, suffix, after), after)

        for endpoint in ["group.myself.banner/1.0", "circle.myself.banner/1.0"]:
            check("Goofish", endpoint, {"data": {"bannerList": [1], "id": 3}},
                  {"data": {"bannerList": [], "id": 3}})
        check("RedNote", "splash_config", {"data": {"ads_groups": [1]}}, {"data": {"ads_groups": []}})
        check("RedNote", "homefeed", {"data": ordinary + [{"ads_info": {"id": 9}}]}, {"data": ordinary})
        check("Bili", "feed/index", {"data": {"items": ordinary + [{"ad_info": {}}]}},
              {"data": {"items": ordinary}})
        check("Bili", "index/story", {"data": {"items": ordinary + [{"card_goto": "vertical_ad_live"}]}},
              {"data": {"items": ordinary}})
        for endpoint, field in [("splash/list", "list"), ("splash/show", "show"), ("event/list2", "event_list")]:
            check("Bili", endpoint, {"data": {field: [1], "keep_ids": [4]}}, {"data": {field: [], "keep_ids": [4]}})
        check("Qishui", "luna/me", {"reward_ad_banner": {}, "profile": 7}, {"profile": 7})
        check("Didi", "usercenter/me", {"data": {"cards": [{"title": "天天领福利"}, {"title": "安全中心"}]}},
              {"data": {"cards": [{"title": "安全中心"}]}})
        check("Railway", "getAdList", {"code": "00", "materialsList": [{}]}, {"code": "00", "materialsList": []})
        error = {"code": "01", "materialsList": [{}]}
        check("Railway", "getAdList", error, error)
        check("MT", "usercenter/display", {"children": ordinary + [{"name": "mine_cross_recommend"}]},
              {"children": ordinary})
        check("MT", "defaultword", {"searchIntroduceResponse": {"HotWordInfos": [1], "defaultWordRes": {
              "defaultWordItems": [1], "query": "保留"}}}, {"searchIntroduceResponse": {"HotWordInfos": [],
              "defaultWordRes": {"defaultWordItems": [], "query": "保留"}}})
        for route, key in [("startupPicture", "startupPicArea"), ("shoppingCartEntry", "topBannerArea")]:
            check("MT", route, {"resourcesMap": {key: [1]}, "data": {"resource": {key: [1], "cart": 2}}},
                  {"resourcesMap": {key: []}, "data": {"resource": {key: [], "cart": 2}}})

    def test_each_jq_against_invalid_shapes(self):
        inputs = [None, 42, [], "bad", False, {"data": 1}, {"data": "error"}, {"data": [None, "keep"]},
                  {"data": {"items": {}, "ads_groups": 4}}, {"searchIntroduceResponse": "unknown"}]
        for name in PATHS:
            for phase, pattern, action in rules(name):
                if phase != "response":
                    continue
                with self.subTest(name=name, path=pattern.pattern):
                    result = subprocess.run([jq_binary(), "-c", action.split(chr(96))[1]],
                                            input=b"\n".join(json.dumps(x).encode() for x in inputs),
                                            capture_output=True, check=True, timeout=5)
                    self.assertEqual([json.loads(row) for row in result.stdout.splitlines()], inputs)

    def test_domain_only_and_shared_hosts(self):
        exact = {line.split(",")[1]: p.stem for p in FOLDER.glob("*.lpx")
                 for line in p.read_text("utf8").splitlines() if line.startswith("DOMAIN,")}
        for host, name in [("ad.tencentvideo.com", "TxvideoAD"), ("mobads.baidu.com", "AdHosts"),
                           ("ads.service.kugou.com", "Kugou"), ("adstrategy.biz.weibo.com", "Weibo")]:
            self.assertEqual(exact[host], name)
            self.assertNotIn("other." + host, exact)
        forbidden = {"api.hellobike.com", "i.video.qq.com", "mp.weixin.qq.com", "mobile.12306.cn",
                     "rdelivery.qq.com", "iacc.qq.com", "config.ab.qq.com", "login-service.mobile-bank.psbc.com"}
        self.assertFalse(forbidden.intersection(exact))
        for p in FOLDER.glob("*.lpx"):
            body = "\n".join(line for line in p.read_text("utf8").splitlines() if not line.startswith("#"))
            self.assertNotRegex(body, r"(?i)secretkey|teenager|script-path|\.jq_file\(|httpdns|skip-server-cert")
            for h in forbidden:
                self.assertNotIn(h, body)

    def test_vgtime_reviewed_js_and_native_equivalence(self):
        error = {"error": 1, "data": {"ad": {}}}
        self.assertEqual(self.apply_jq("VGTime", "/ad.json", error), error)
        cases = [None, {}, {"data": {}}, *[{"data": {"ad": v, "article": 8}} for v in
                 (None, False, 0, "", [], {}, {"url": "fixture"}, [5], "ad")]]
        js = "const f=require('./reviewed/vgtime/filter.cjs');process.stdout.write(JSON.stringify(JSON.parse(require('node:fs').readFileSync(0)).map(f)))"
        proc = subprocess.run(["node", "-e", js], cwd=ROOT, input=json.dumps(cases).encode(),
                              capture_output=True, check=True, timeout=5)
        for case, expected in zip(cases, json.loads(proc.stdout), strict=True):
            self.assertEqual(self.apply_jq("VGTime", "/ad.json", case), expected)
