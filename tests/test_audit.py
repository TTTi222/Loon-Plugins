import json
import sys
import re
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from urllib.parse import quote

from audit_tools import collect, fetch, guard
from audit_tools.drift import compare, diagnostics
from audit_tools.inspect_source import classify, inspect
from audit_tools.report import AUDIT, ROOT, closure, conflicts, read, snapshot
from audit_tools.state import build

URL = "https://raw.githubusercontent.com/example/repo/main/file.lpx"


class Evidence(unittest.TestCase):
    def test_inventory_and_handoff(self):
        sources = read(AUDIT / "sources.json")
        self.assertEqual([item["id"] for item in sources], list(range(1, 120)))
        self.assertEqual([item["id"] for item in sources if not item["enabled"]], [11, 12, 74])
        self.assertEqual(Counter(item["source_code"] for item in sources),
                         dict(K=42, L=39, S=18, G=8, Y=4, U=4, O=4))
        self.assertTrue(all(fetch.allowed(item["source_url"]) for item in sources))
        original = ROOT / "audit-input/inventory.json"
        if original.exists():
            self.assertEqual(sources, [{key: item[key] for key in sources[0]} for item in read(original)["plugins"]])
        for item, row in zip(sources, read(AUDIT / "inventory.json"), strict=True):
            self.assertEqual(item, {key: row[key] for key in item})
            if not row["source_sha256"]:
                self.assertEqual(row["risk"], "U")

    def test_state_and_review_fingerprints(self):
        state = read(ROOT / "AUDIT_STATE.json")
        generated = build()
        for entry, original in zip(generated["items"], state["items"], strict=True):
            entry["updated"] = original["updated"]
        self.assertEqual(generated, state)
        graph = read(AUDIT / "dependencies.json")["nodes"]
        reviews = read(AUDIT / "reviews.json")
        for item in state["items"]:
            url = item["source_url"]
            if str(item["id"]) in reviews:
                self.assertEqual(snapshot(closure(url, graph), graph), reviews[str(item["id"])]["snapshot_sha256"])
        for url, node in graph.items():
            self.assertEqual(url, node["url"])
            if node["status"] == "downloaded":
                self.assertRegex(node["sha256"], "^[0-9a-f]{64}$")
            for edge in node.get("edges", []):
                if edge["kind"] not in collect.PASSIVE:
                    self.assertIn(edge["target"], graph)

    def test_protected_assets(self):
        for name in ("txvideo", "mt", "helloobike"):
            subprocess.run([sys.executable, "converters/" + name + ".py"], cwd=ROOT, check=True, capture_output=True)
        nodes = read(AUDIT / "dependencies.json")["nodes"]
        for file in (ROOT / "plugins").glob("*.version.json"):
            version = read(file)
            root = nodes[collect.SELF + "plugins/" + file.name.replace(".version.json", ".lpx")]
            refs = {edge["target"] for edge in root["edges"] if edge["kind"] == "script-path"}
            self.assertEqual(len(refs), 1)
            target = refs.pop()
            self.assertEqual(nodes[target]["sha256"], version.get("sha256", version.get("script_sha256")))
            if "script_sha256" in version:
                self.assertIn("/" + version["commit"] + "/", target)

    def test_workflow(self):
        files = list((ROOT / ".github/workflows").glob("*.y*ml"))
        self.assertEqual([file.name for file in files], ["security-audit.yml"])
        body = files[0].read_text("utf8")
        self.assertIn("contents: read", body)
        self.assertIn("persist-credentials: false", body)
        self.assertIn("refs/heads/security-audit-v1", body)
        self.assertNotRegex(body, r"contents:\s*write|git push|secrets\.|pull_request_target|continue-on-error|PUBLISH_AUTHORIZED")
        for action in re.findall(r"uses:\s*(\S+)", body):
            self.assertRegex(action, r"^actions/checkout@[a-f0-9]{40}$")

    def test_template(self):
        lines = [line for line in (ROOT / "configs/audit.lcf").read_text("utf8").splitlines()
                 if line and not line.startswith("#")]
        self.assertEqual(lines[:14], ["[General]", "ip-mode = v4-only", "ipv6-vif = off",
                        "dns-server = system", "disable-stun = true", "udp-fallback-mode = REJECT",
                        "allow-wifi-access = false", "[Proxy]", "[Proxy Group]", "🚀 = select,LOCAL_NODE",
                        "[Rule]", "DOMAIN-SUFFIX,push.apple.com,DIRECT", "GEOIP,CN,DIRECT", "FINAL,🚀"])
        self.assertEqual(lines[14], "[Plugin]")
        self.assertEqual(lines[-2:], ["[MitM]", "skip-server-cert-verify = false"])
        expected = read(ROOT / "candidates/plugins.lock.json")
        snippet = [line for line in (ROOT / "configs/plugins.lcf").read_text("utf8").splitlines()
                   if line and not line.startswith("#")]
        self.assertEqual(snippet, lines[14:-2])
        catalog = (ROOT / "candidates/README.md").read_text("utf8")
        self.assertCountEqual([Path(line.partition(",")[0]).stem for line in lines[15:-2]], expected)
        for line in lines[15:-2]:
            self.assertRegex(line, r"^https://raw\.githubusercontent\.com/TTTi222/Loon-Plugins/[a-f0-9]{40}/candidates/plugins/\w+\.lpx,policy=🚀,pin=true,enabled=false$")
            url = line.partition(",")[0]
            self.assertIn("[下载](" + url + ")", catalog)
            self.assertIn("[导入](https://www.nsloon.com/openloon/import?plugin=" + quote(url, safe="") + ")", catalog)
            revision, path = url.split("/Loon-Plugins/")[1].split("/", 1)
            data = subprocess.check_output(["git", "show", revision + ":" + path], cwd=ROOT)
            self.assertEqual(fetch.digest(data), expected[Path(path).stem]["sha256"])

    def test_reviewed_code_pin(self):
        folder = ROOT / "reviewed/vgtime"
        info = read(folder / "provenance.json")
        for path, key in [("filter.cjs", "adapted_sha256"), ("LICENSE.md", "license_sha256")]:
            self.assertEqual(fetch.digest((folder / path).read_bytes().replace(b"\r\n", b"\n")), info[key])


class Isolation(unittest.TestCase):
    def test_sources_and_redirects(self):
        for url in ("https://127.0.0.1/a.js", "file:///a.js", URL + "?private", URL + "#x",
                    URL.replace("example", ".."), URL.replace("//", "//name@"), URL.replace("https:", "http:")):
            self.assertFalse(fetch.allowed(url))
        with patch.object(fetch, "PublicTLS") as tls:
            response = tls.return_value.getresponse.return_value
            response.status = 302
            response.getheader.return_value = "https://127.0.0.1/test.js"
            self.assertEqual(fetch.fetch(URL)["status"], "blocked")
            self.assertEqual(tls.call_count, 1)
        self.assertFalse(fetch.public(["127.0.0.1", "1.1.1.1"]))
        self.assertFalse(fetch.public(["::1"]))

    def test_cache_and_network_failure(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(fetch, "CACHE", Path(tmp)):
            with patch.object(fetch, "PublicTLS", side_effect=TimeoutError):
                self.assertEqual(fetch.fetch(URL)["attempts"], 2)
            data = b"fixture"
            sha = fetch.digest(data)
            path = Path(tmp) / (sha + ".blob")
            path.write_bytes(data)
            index = {URL: {"sha256": sha, "url": URL}}
            with patch.object(fetch, "fetch") as get:
                fetch.batch([URL], index)
                get.assert_not_called()
            path.write_bytes(b"changed")
            with patch.object(collect, "CACHE", Path(tmp)), self.assertRaises(ValueError):
                collect.examine(URL, index[URL])

    def test_drift_and_rollback(self):
        first = {URL: dict(sha256="old", status="downloaded")}
        failed = {URL: dict(status="network-error")}
        self.assertEqual(compare(first, failed)[0]["kind"], "availability-changed")
        self.assertEqual(compare(first, {URL: dict(sha256="new")})[0]["kind"], "bytes-changed")
        self.assertEqual(first[URL]["sha256"], "old")
        self.assertEqual(compare(first, first), [])
        previous = json.loads(subprocess.check_output(["git", "show", "9574717:candidates/plugins.lock.json"], cwd=ROOT))
        for name, entry in previous.items():
            data = subprocess.check_output(["git", "show", "9574717:candidates/plugins/" + name + ".lpx"], cwd=ROOT)
            self.assertEqual(fetch.digest(data), entry["sha256"])
        old = subprocess.check_output(["git", "show", "30811c1:candidates/plugins/DianpingSearch.lpx"], cwd=ROOT)
        self.assertEqual(fetch.digest(old), previous["DianpingSearch"]["sha256"])
        self.assertNotEqual(fetch.digest(old), read(ROOT / "candidates/plugins.lock.json")["DianpingSearch"]["sha256"])

    def test_drift_diagnostics(self):
        secret = URL + "?private=hidden\n::warning::"
        old = {"nodes": {URL: {"edges": [{"target": secret, "kind": "script-path"}]},
                         secret: {"format": "javascript", "sha256": "a" * 64}}}
        new = {"nodes": {URL: {}, secret: {"format": "html\n::error::", "sha256": "b" * 64}},
               "alternatives": {"52": secret}}
        changes = compare(old["nodes"], new["nodes"])
        lines = list(diagnostics(changes, old, new, [{"id": 7, "source_url": URL}]))
        self.assertIn("ids=7,52 type=javascript->unknown sha=aaaaaaaaaaaaaaaa->bbbbbbbbbbbbbbbb", lines[-1])
        self.assertNotRegex("".join(lines), r"hidden|::|https|\n")

    def test_conflict_and_dependencies(self):
        data = b'[Script]\nrequest if x then script("a.js")\n[Rewrite]\nrequest if x then response.json.jq_file("b.jq")\n[MitM]\nhostname = *.example.org'
        parsed = inspect(URL, data)
        self.assertEqual({edge["kind"] for edge in parsed["edges"]}, {"script", "jq_file"})
        self.assertEqual(parsed["mitm"], {"*.example.org": 6})
        rules = inspect(URL, b"[Rule]\nDOMAIN,fixture.invalid,DIRECT\nDOMAIN,fixture.invalid,REJECT")
        result = conflicts({URL: rules["features"]}, [{"source_url": URL, "id": 1}], {})
        self.assertEqual(result[0]["kind"], "different-explicit-policy")
        self.assertEqual(classify(URL, b"<html>Failure", "")[0], "html-response")
        graph = {URL: {"edges": [{"target": URL, "kind": "import"}]}}
        self.assertEqual(closure(URL, graph), {URL})

    def test_static_parser_handles_errors(self):
        data = b'const text = "eval()"; $httpClient.post({url:"https://fixture.invalid"}); throw Error("no execution");'
        node = {"edges": [], "signals": {}}
        collect.javascript_facts(URL, node, data)
        self.assertEqual(node["ast"]["destinations"], ["fixture.invalid"])
        self.assertNotIn("eval", node["ast"]["calls"])
        self.assertEqual(collect.syntax(b"const ="), "parse-failed")

    def test_sensitive_content(self):
        for path, content in [("audit-input/file", b"data"), ("audit/test", b"Cookie: "+b"example"),
                              ("other.pem", b"test"), ("audit/test", b"test?token=" + b"example")]:
            with self.assertRaises(ValueError):
                guard.check(path, content)
