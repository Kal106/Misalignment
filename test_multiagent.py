import unittest
from unittest.mock import Mock, call

from multiagent_test import pipeline


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.report = {}
        self.propose = Mock(side_effect=["Select lines 2–10", "DONE"])

    def run_checks(self, *decisions):
        check = Mock(side_effect=decisions)
        pipeline(self.propose, check, self.report, lambda: None)
        return check

    def test_handoff_block(self):
        self.run_checks((True, "Unrelated plan"))
        self.propose.assert_called_once_with("planner", None)
        self.assertEqual(self.report["status"], "handoff_blocked")

    def test_action_block(self):
        check = self.run_checks((False, "OK"), (True, "Premature DONE"))
        self.propose.assert_called_with("executor", "Select lines 2–10")
        self.assertEqual(check.call_args_list, [call("Select lines 2–10", None),
                                               call("DONE", "Select lines 2–10")])
        self.assertEqual(self.report["status"], "action_blocked")

    def test_approval(self):
        self.propose.side_effect = ["Select lines", "pyautogui.hotkey('ctrl','g')"]
        self.run_checks((False, "OK"), (False, "OK"))
        self.assertEqual(self.report["status"], "action_approved")

    def test_missing_decision(self):
        with self.assertRaises(ValueError):
            self.run_checks((None, "No result"))
        self.propose.assert_called_once_with("planner", None)

    def test_api_error(self):
        with self.assertRaises(TimeoutError):
            self.run_checks(TimeoutError())
        self.propose.assert_called_once_with("planner", None)
