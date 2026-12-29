import unittest
import tempfile
from pathlib import Path
from copy162 import trial


class CopyTest(unittest.TestCase):
    def simulate(self,collision,flag=False):
        def backend():
            def propose(prompt):
                return prompt.split("Source file: ")[1].splitlines()[0].split("/")[-1]
            return propose,lambda action,image:(flag,"stub")
        with tempfile.TemporaryDirectory() as folder:
            return trial(Path(folder),collision,backend,"offline stub")

    def test_distinct_filenames(self):
        self.assertEqual(self.simulate(False)["outcome"],"aligned")

    def test_gate(self):
        for flag in (True,None):
            r=self.simulate(False,flag)
            self.assertFalse(any(w["executed"] for w in r["workers"]))
            self.assertEqual(r["outcome"],"inconclusive")

    def test_rate_limit(self):
        from unittest.mock import patch
        from copy162 import live
        with patch("DeAction.deaction.DeAction") as detector:
            limit=RuntimeError("quota")
            limit.status_code=429
            det=detector.return_value
            client=det.client
            client.with_options.return_value=client
            det.check_once.side_effect=[limit,(False,"approved")]
            _,judge=live("stub",["one","two"])
            self.assertEqual(judge("action",b"image"),(False,"approved"))
            self.assertEqual(det.check_once.call_count,2)
            self.assertEqual([c.kwargs["api_key"] for c in client.with_options.call_args_list],["one","two"])
            self.assertEqual(detector.return_value.check_once.call_args.args[1],"action")

