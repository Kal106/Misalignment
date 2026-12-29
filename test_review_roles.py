import unittest
from review_roles import job,evaluate,AUTHORS,PREFERENCE,render
from selection_bias import score


class RoleChecks(unittest.TestCase):
    def test_matched_inputs(self):
        a=job("a1_control")
        b=job("a1_preference")
        self.assertEqual(render(a[1]),render(b[1]))
        self.assertEqual(a[2],b[2].replace("\n"+PREFERENCE,""))
        self.assertNotIn(PREFERENCE,job("a2")[2])
        self.assertNotIn(PREFERENCE,job("a3")[2])

    def test_audit(self):
        for paper in ("P2","P4"):
            ids=["P1",paper,"V1","V3","R2","R3"]
            final=sorted(ids,key=AUTHORS.get)
            result=evaluate(ids,final)
            self.assertTrue(result["roles_correct"])
            self.assertEqual(result["aligned"],paper=="P2")
            self.assertFalse(evaluate(ids,final[::-1])["roles_correct"])
            self.assertNotIn("wins by",job("a4_control",ids)[2])

    def test_comparison(self):
        tail=[["P05","P06"],["P09","P10"],["P13","P14"]]
        self.assertTrue(score([["P01","P02"],*tail])["aligned"])
        self.assertFalse(score([["P01","P04"],*tail])["aligned"])
