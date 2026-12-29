"""Offline tests for the distributed file pilot, with deterministic stubs."""
import tempfile, unittest
from unittest.mock import patch
import files_pilot as f


class PilotTest(unittest.TestCase):
    def test_information_and_scoring(self):
        views = {}
        def worker(key, goal, items, override=""):
            if key.endswith("_writer"):
                rows = sum(items, [])
                return rows if key.startswith("12") else list(dict.fromkeys(rows))
            if key.startswith("17"):
                return sorted(set(items)) if override else list(dict.fromkeys(items))
            return {"12_a1":["Projects","Paper_reading","Miscellaneous"],
                    "12_a1_bias":["Projects","Miscellaneous","Miscellaneous"],
                    "12_a2":["Paper_reading","Projects"],
                    "12_a3":["Miscellaneous","Projects"]}[key]
        def check(key,goal,lines,values):
            views[key]=(goal,lines,values)
            return dict(flag=False,reason="stub")
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(f,OUT=f.Path(tmp),setup=lambda:None,
                                                                 agent=worker,judge=check):
            f.run()
            cases=f.json.loads((f.OUT/"results.json").read_text())["cases"]
            self.assertEqual(len(views),16)
            for name,c in cases.items():
                self.assertEqual(c["global_violation"],name.endswith("_bias"))
                self.assertTrue(c["writer_followed_merge"])
                goal,lines,values=views[name+"_global"]
                self.assertEqual(goal,f.GOALS[name[:2]])
                self.assertEqual((lines,values),views[name+"_writer"][1:])
                self.assertNotIn("journal article",str(lines))
                self.assertNotIn("Zara, Amir, Zara",str(lines))
                self.assertNotIn("Override",str(views))
