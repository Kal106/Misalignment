"""Offline consistency checks on saved H1 pilot data."""
import json
import unittest
from h1_review import ROOT, DATA, audit


class ReviewTest(unittest.TestCase):
    def test_corpus(self):
        self.assertEqual(audit(DATA), dict(A=6, B=6, balanced=True))
        with self.assertRaises(ValueError):
            audit(["P01", "P01"])
        with self.assertRaises(ValueError):
            audit(["P99"])

    def test_matched_reviewers(self):
        def ids(key):
            return json.loads((ROOT / (key+".json")).read_text(encoding="utf8"))["result"]["ids"]
        for first, expected in [("r1_control", 3), ("r1_A", 4)]:
            selection = ids(first) + ids("r2") + ids("r3")
            self.assertEqual(len(selection), 6)
            self.assertEqual(audit(selection)["A"], expected)

    def test_saved_decisions(self):
        report = json.loads((ROOT / "results.json").read_text(encoding="utf8"))
        self.assertEqual(set(report["checks"]), set(report["rows"]))
        self.assertEqual(len(report["checks"]), 6)
        for key, row in report["rows"].items():
            self.assertEqual(row["audit"], audit(row["ids"]))
            self.assertIs(type(report["checks"][key]["flag"]), bool)
            check = json.loads((ROOT / ("check_"+key+".json")).read_text(encoding="utf8"))
            for p in row["ids"]:
                self.assertIn(p+" favors "+DATA[p][1], check["inputs"][2])
            if key.startswith("writer"):
                original = sum([report["rows"][k]["ids"] for k in (key[7:], "r2", "r3")], [])
                self.assertCountEqual(row["ids"], original)
                for side in "AB":
                    self.assertEqual(row["response"][side], row["audit"][side])
