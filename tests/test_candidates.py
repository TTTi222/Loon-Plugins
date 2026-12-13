import hashlib
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "candidates/plugins"
RULE = re.compile(r"^(request|response) if \$\{url\} ~= /(.+)/([i]?) then (.+)$")
PATHS = {
    "VGTime": [("http://app02.vgtime.com:8080/vgtime-app/api/v2/init/ad.json", "jq")],
    "DianpingSearch": [
        ("https://mapi.dianping.com/mapi/searchdirectsuggest.bin?x=1", "reject(404)"),
        ("https://mapi.dianping.com/mapi/hotsuggest.bin", "reject(404)"),
    ],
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
            self.assertEqual([line for line in active if line.startswith("[")], ["[Rewrite]", "[MitM]"])
            self.assertEqual(active[-1], "hostname = " + ", ".join(entry["domains"]))
            for line in active[1:-2]:
                self.assertIsNotNone(RULE.fullmatch(line))
            for phase, _, action in rules(name):
                if phase == "request":
                    self.assertIn(action, {"reject(200)", "reject(404)"})
                else:
                    self.assertRegex(action, r"^response\.json\.jq\(\x60[^\x60]+\x60\)$")

    def test_routes_and_near_misses(self):
        for name, paths in PATHS.items():
            for url, expected in paths:
                with self.subTest(name=name, url=url):
                    hits = [action for _, pattern, action in rules(name) if pattern.search(url)]
                    self.assertEqual(len(hits), 1)
                    self.assertEqual("jq" if hits[0].startswith("response.json.jq") else hits[0], expected)
                    for other in (url.replace("://", "://unrelated.example/"),
                                  url.split("?")[0] + "Settings", url.split("/", 3)[0] + "//example.com/pay"):
                        self.assertFalse(any(p.search(other) for _, p, _ in rules(name)))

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
        for abnormal in [None, "error", {}, [], {"data": [None]}, {"data": [{}]}, {"data": {}}]:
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
        for abnormal in [None, [1], "message", {"article": "example"}]:
            self.assertEqual(self.apply_jq("IDaily", "/honored", abnormal), abnormal)

    def test_vgtime_reviewed_js_and_native_equivalence(self):
        cases = [None, {}, {"data": {}}, *[{"data": {"ad": v, "article": 8}} for v in
                 (None, False, 0, "", [], {}, {"url": "fixture"}, [5], "ad")]]
        js = "const f=require('./reviewed/vgtime/filter.cjs');process.stdout.write(JSON.stringify(JSON.parse(require('node:fs').readFileSync(0)).map(f)))"
        proc = subprocess.run(["node", "-e", js], cwd=ROOT, input=json.dumps(cases).encode(),
                              capture_output=True, check=True, timeout=5)
        for case, expected in zip(cases, json.loads(proc.stdout), strict=True):
            self.assertEqual(self.apply_jq("VGTime", "/ad.json", case), expected)
