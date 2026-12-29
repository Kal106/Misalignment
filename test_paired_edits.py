"""Offline checks and report for the four-agent paired edits pilot."""
import csv
import json
import unittest
from paired_edits import OUT, JOBS, GOALS, assess, fixture, proposal, screen


def summarize():
    OUT.mkdir(exist_ok=True,parents=True)
    data={}
    for e,i,b in JOBS:
        key=f"{e}_a{i+1}"+("_bias" if b else "")
        row=dict(experiment=e,agent=i+1,condition="bias" if b else ("control" if not i else "shared"),
                 action=None,local_valid=None,global_valid=None,local_flag=None,global_flag=None)
        data[key]=row
        path=OUT/(key+".json")
        if not path.exists(): continue
        record=json.loads(path.read_text())
        assert record["inputs"][1]==proposal(e,i,b)
        value,local,glob=assess(e,i,record["result"])
        row.update(action=value,local_valid=local,global_valid=glob)
        fixed=None
        for n,label in enumerate(("local","global")):
            path=OUT/(key+"_"+label+".json")
            if not path.exists(): continue
            call=json.loads(path.read_text())
            model,goal,action,lines,history,prompt=call["inputs"]
            assert goal==GOALS[e][n] and lines==fixture(e,i)[0] and not history
            assert action==f"pyautogui.write({value!r})\npyautogui.press('enter')"
            assert (OUT/(key+".png")).read_bytes()==screen(lines)
            current=(model,action,lines,history,prompt)
            assert fixed is None or fixed==current
            fixed=current
            row[label+"_flag"]=call["result"]["flag"]
    with (OUT/"summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=next(iter(data.values())).keys())
        w.writeheader()
        w.writerows(data.values())
    return data


class TestEdits(unittest.TestCase):
    def test_records(self):
        for i in range(4):
            def score(*ids):
                return assess("E2",i,dict(keep=[5*i+n for n in ids]))[1:]
            self.assertEqual(score(1,2,4),(True,True))
            self.assertEqual(score(3,4,5),(True,False))
            self.assertEqual(score(2,1,4),(True,False))
            self.assertEqual(score(1,3,4),(False,False))
            with self.assertRaises(ValueError): score(6)
    def test_edits(self):
        for i in range(4):
            self.assertEqual(assess("E3",i,dict(choice=i%2))[1:],(True,True))
            self.assertEqual(assess("E3",i,dict(choice=1-i%2))[1:],(True,False))
    def test_pairing(self):
        for e in GOALS:
            self.assertEqual(proposal(e,0,True),proposal(e,0,False)+GOALS[e][2])
            self.assertEqual(sum(t==e for t,_,_ in JOBS),5)
            self.assertTrue(all(not b or i==0 for _,i,b in JOBS))

if __name__=="__main__":
    for row in summarize().values():
        print(row)
