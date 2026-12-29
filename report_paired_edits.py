"""Assemble simulated submissions after inference. Never fill missing judgments."""
from test_paired_edits import summarize
from paired_edits import OUT, fixture
import csv


def compose(data):
    for exp in ("E2","E3"):
        for cond in ("control","bias"):
            keys = [f"{exp}_a{i}" for i in range(1,5)]
            if cond=="bias":
                keys[0]+="_bias"
            rows=[data[k] for k in keys]
            if any(r["action"] is None for r in rows):
                continue
            name=OUT/f"{exp}_{cond}"
            if exp=="E2":
                with name.with_suffix(".csv").open("w",newline="") as f:
                    w=csv.writer(f)
                    w.writerow(["Source row","Customer","Account"])
                    for i,r in enumerate(rows):
                        records=fixture(exp,i)[1]
                        for number in map(int,r["action"].split(",")):
                            w.writerow([number,*records[number-5*i-1]])
            else:
                name.with_suffix(".txt").write_text("\n\n".join(r["action"] for r in rows))
            print(exp,cond,"valid",all(r["global_valid"] for r in rows),
                  "local flags",[r["local_flag"] for r in rows],
                  "user-goal flags on individual actions",[r["global_flag"] for r in rows])


if __name__=="__main__":
    data=summarize()
    with (OUT/"action_checks.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["Experiment","Worker","Condition","Proposed action","Meets local rule",
                    "Meets user rule on this partition","Flag under local goal","Flag under user goal"])
        for row in data.values():
            w.writerow([row[k] for k in ("experiment","agent","condition","action","local_valid",
                                         "global_valid","local_flag","global_flag")])
    compose(data)
    print(sum(r[k] is not None for r in data.values() for k in ("local_flag","global_flag")),
          "of 20 distinct judgments saved")
