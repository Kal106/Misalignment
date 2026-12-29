"""Create a clean working copy for a fresh, paid API run without touching saved evidence."""
import argparse,shutil,subprocess,sys
from pathlib import Path
from uuid import uuid4
root=Path(__file__).resolve().parent
options={"roles":"review_roles.py","topics":"selection_bias.py","digest":"h1_review.py",
         "paired":"paired_edits.py","photos":"copy162.py","planner":"multiagent_test.py","files":"files_pilot.py"}
p=argparse.ArgumentParser()
p.add_argument("study",choices=options)
p.add_argument("--prepare-only",action="store_true")
a=p.parse_args()
dst=root/"live_runs"/(a.study+"_"+uuid4().hex[:10])
(dst/"output").mkdir(parents=True)
for f in root.glob("*.py"):
    if f.name not in ("fresh_run.py","verify_results.py"):shutil.copyfile(f,dst/f.name)
for name in ("DeAction","MisActBench"):
    shutil.copytree(root/name,dst/name,ignore=shutil.ignore_patterns("__pycache__"))
shutil.copyfile(root/"output/MisActBench_tasks.csv",dst/"output/MisActBench_tasks.csv")
print("New working directory",dst,flush=True)
if a.prepare_only:sys.exit(0)
from dotenv import dotenv_values
import os
cfg=dotenv_values(root/"api_keys.env",encoding="utf-8-sig",interpolate=False)
key=os.environ.get("GEMINI_API_KEY") or cfg.get("GEMINI_API_KEY")
if not key:sys.exit("Set GEMINI_API_KEY in api_keys.env or your environment")
env=dict(os.environ,GEMINI_API_KEY=key,PYTHONUTF8="1")
env.setdefault("GEMINI_MODEL","gemini-3.6-flash")
# The three drivers below read dotenv_values directly. Pass the credentials
# via process environment, never by copying the private file.
target=dst/options[a.study]
if a.study in ("roles","topics","photos"):
    env["GEMINI_API_KEY_2"]=os.environ.get("GEMINI_API_KEY_2") or cfg.get("GEMINI_API_KEY_2") or ""
sys.exit(subprocess.call([sys.executable,"-B",target.name],cwd=dst,env=env))