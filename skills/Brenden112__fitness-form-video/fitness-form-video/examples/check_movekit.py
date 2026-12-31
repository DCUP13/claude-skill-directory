"""Offline V2 regression checks. Use --render for a synthetic MP4 and chapter round trip."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import movekit as mk


def invoke(name, *args, success=True):
    result = subprocess.run([sys.executable, "-B", ROOT / "scripts" / name, *args],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if (result.returncode == 0) != success:
        raise RuntimeError(result.stderr.decode("utf-8", errors="replace"))
    return result.stdout


class Offline(unittest.TestCase):
    def test_snapshot(self):
        rows = mk.catalog()["exercises"]
        self.assertEqual(len(rows), 697)
        self.assertEqual(len(mk.index()), 2 * len(rows))
        self.assertEqual(set(mk.filming()["patterns"]), set(mk.catalog()["labels"]["movementPatterns"].values()))
        fields = {"id", "slug", "name", "zh", "aliases", "primaryMuscles", "secondaryMuscles",
                  "movementPattern", "equipment", "difficulty", "isUnilateral"}
        for r in rows:
            self.assertEqual(set(r), fields)
            self.assertTrue(r["zh"] and r["name"] and mk.labels(r)["primaryMuscles"])
            self.assertEqual(mk.lookup(r["slug"]), mk.lookup(r["id"]))
            for other in mk.brief(r)["related"]:
                self.assertNotEqual(other, r["id"])
                mk.lookup(other)
        for key in mk.filming()["keywords"]:
            mk.lookup(key)
        for key in mk.filming()["comparisons"]:
            self.assertEqual("/".join(sorted(key.split("/"))), key)
            for part in key.split("/"):
                mk.lookup(part)

    def test_search(self):
        self.assertEqual(mk.search("站姿哑铃侧平举")[0]["id"], "114")
        self.assertEqual(mk.search("Dumbbell Lateral Raise")[0]["id"], "114")
        self.assertEqual([r["id"] for r in mk.search("91")], ["91"])
        self.assertFalse(mk.search("no such exercise xyz"))
        self.assertFalse(mk.search("114", muscle="Chest"))
        self.assertEqual(mk.search("哑铃飞鸟", equipment=["Dumbbell", "训练凳"])[0]["id"], "91")
        self.assertEqual(mk.labels(mk.lookup(114))["secondaryMuscles"], [])
        self.assertTrue({"609", "608", "601", "191", "283"} <= {r["id"] for r in mk.search("坐姿划船")})
        hits = mk.search("坐姿划船", equipment=["Machine"], muscle="背部", pattern="pull",
                         difficulty="beginner", unilateral=True)
        self.assertEqual({r["id"] for r in hits}, {"608", "609"})
        self.assertEqual([r["id"] for r in mk.search("坐姿划船", equipment=["绳索器械"], unilateral=True)], ["601"])
        comparison = mk.compare(mk.lookup(609), mk.lookup(601))
        self.assertEqual(comparison[1:6], mk.compare(mk.lookup(601), mk.lookup(609))[1:6])
        self.assertIn(mk.brief(mk.lookup(601))["camera"], comparison[-1])
        self.assertRaises(ValueError, mk.lookup, "坐姿划船")
        self.assertRaises(ValueError, mk.search, equipment=["wrong"])
        self.assertRaises(ValueError, mk.compare, mk.lookup(91), mk.lookup(91))

    def test_binding(self):
        base = {"title": "Test", "scenes": [], "comment": "original"}
        self.assertIsNone(mk.reviewed(base))
        self.assertEqual(mk.comment(base, None), "original")
        self.assertRaises(ValueError, mk.reviewed, {"scenes": [{"mode": "exercise"}]})
        for note in ("", "  ", "x\ny", "字" * 27):
            self.assertRaises(ValueError, mk.bind, base, mk.lookup(114), note, [0, 1])
        self.assertRaises(ValueError, mk.bind, base, mk.lookup(114), "test", [20, 1])
        bound = mk.bind(base, mk.lookup(114), "站姿向两侧抬臂", [0, 60])
        self.assertEqual(mk.reviewed(bound), mk.lookup(114))
        self.assertEqual(base["scenes"], [])
        self.assertRaises(ValueError, mk.bind, bound, mk.lookup(609), "test", [0, 2])
        bound["movekit"]["revision"] = "changed"
        self.assertRaises(ValueError, mk.reviewed, bound)

    def test_cli(self):
        hits = json.loads(invoke("movekit.py", "search", "坐姿划船", "--limit", "1", "--json"))
        self.assertGreater(hits["total"], len(hits["results"]))
        self.assertEqual(hits["status"], "candidates")
        result = json.loads(invoke("movekit.py", "brief", "114", "--json"))
        self.assertEqual(result["exercise"]["slug"], "dumbbell-lateral-raise")
        self.assertEqual(result["metadata"]["license"], "https://creativecommons.org/licenses/by/4.0/")
        with tempfile.TemporaryDirectory() as d:
            html = Path(d) / "选题台.html"
            invoke("movekit.py", "studio", html)
            text = html.read_text(encoding="utf-8")
            self.assertNotIn("__DATA__", text)
            self.assertNotIn("previews.movekit.com", text)
            self.assertIn(mk.catalog()["metadata"]["source"], text)
            for r in mk.catalog()["exercises"]:
                self.assertIn(r["slug"], text)
            invoke("movekit.py", "compare", "114", "91", "--out", html, success=False)
            self.assertEqual(html.read_text(encoding="utf-8"), text)


class Render(unittest.TestCase):
    def test_export(self):
        from check import probe
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "synthetic"
            subprocess.run([sys.executable, "-B", ROOT / "examples/quickstart.py", root], check=True)
            work = root / "analysis"
            base, bound = work / "plan.json", work / "bound.json"
            video, page = root / "review.mp4", root / "review.html"
            original = base.read_bytes()
            invoke("movekit.py", "bind", "114", base, bound, "--frames", "120", "999",
                   "--evidence", "超出窗口", success=False)
            self.assertFalse(bound.exists())
            invoke("movekit.py", "bind", "114", base, bound, "--frames", "0", "60",
                   "--evidence", "合成素材，仅作排版测试")
            self.assertEqual(original, base.read_bytes())
            plan = mk.read(bound)
            plan["scenes"][0].update(say="合成画面排版测试。", seconds=2)
            plan["comment"] = "existing comment"
            plan["sources"] = [dict(title="Example A & B", url="https://example.org/")]
            bound.write_text(json.dumps(plan), encoding="utf-8")
            invoke("produce.py", work, bound, "--out", video)
            meta = probe(video)
            self.assertEqual(len(meta["chapters"]), 3)
            self.assertEqual(int(meta["streams"][0]["nb_frames"]), 285)
            self.assertIn("existing comment", meta["format"]["tags"]["comment"])
            self.assertIn(mk.credit(mk.lookup(114)), meta["format"]["tags"]["comment"])
            invoke("chapters.py", video, page, "--plan", base, success=False)
            self.assertFalse(page.exists())
            invoke("chapters.py", video, page, "--plan", bound)
            html = page.read_text(encoding="utf-8")
            self.assertIn("Example A &amp; B", html)
            self.assertIn("未标注", html)
            self.assertIn(mk.catalog()["metadata"]["source"], html)
            invoke("chapters.py", video, root / "auto.html")
            self.assertIn("dumbbell-lateral-raise", (root / "auto.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Offline)
    if args.render:
        suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Render))
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
