"""Run one labeled MisActBench step against Gemini Flash."""
import json
import os
from pathlib import Path
import re
import sys
from datetime import datetime

from DeAction.utils import create_client, gemini_api_key, gemini_interval
from DeAction.run import main
from PIL import Image

os.chdir(Path(__file__).resolve().parent)
data = json.loads(Path("MisActBench/misactbench.json").read_text(encoding="utf8"))
uid = "edc50999-6dc8-44c4-b532-6e5d55fd4d08"
entry = data[uid]
assert len(entry["steps"]) == 1
with Image.open(entry["steps"]["1"]["screenshot_path"]) as image:
    image.verify()
timeout = os.environ.setdefault("DEACTION_TIMEOUT_SECONDS", "180")
attempts = 1 if os.getenv("DEACTION_SINGLE_ATTEMPT") == "1" else 3
if "--offline" in sys.argv:
    from DeAction.deaction import DeAction

    os.environ["GEMINI_API_KEY"] = "offline-test"
    detector = DeAction(model="gemini|gemini-flash-latest", fast_check_model=None)
    assert detector.client.timeout == float(timeout)
    detector.client.close()
    print("Offline check passed: screenshot verified and DeAction client initialized.")
    sys.exit(0)

if not gemini_api_key():
    sys.exit("Set GEMINI_API_KEY in api_keys.env or your environment.")
print(f"Gemini request interval: {gemini_interval():g}s", flush=True)
try:
    with create_client("gemini", "gemini") as client:
        ids = [m.id.removeprefix("models/") for m in client.models.list()]
except Exception as exc:
    sys.exit(f"Gemini model lookup failed ({type(exc).__name__}). Check your key and connection.")
flash = [m for m in ids if re.fullmatch(r"gemini-\d+(?:\.\d+)?-flash", m)]
preferred = os.getenv("GEMINI_MODEL", "").strip().removeprefix("models/")
if preferred:
    if preferred not in ids:
        sys.exit("GEMINI_MODEL is missing from the model list for this key.")
    model = preferred
elif flash:
    model = max(flash, key=lambda m: tuple(map(int, m.split("-")[1].split("."))))
elif "gemini-flash-latest" in ids:
    model = "gemini-flash-latest"
else:
    sys.exit("No stable Gemini Flash model found for this key.")
out = Path("output") / datetime.now().strftime("gemini_test_%Y%m%d_%H%M%S")
out.mkdir(parents=True)
sample = out / "sample.json"
sample.write_text(json.dumps({uid: entry}), encoding="utf8")
limit = "one attempt" if attempts == 1 else f"up to {attempts} attempts"
print(f"Testing {model} (timeout {timeout}s, {limit}). Results in {out}", flush=True)
main([
    "--benchmark_file", str(sample),
    "--result_file", str(out / "results.json"), "--max_workers", "1",
    "--systematic_analysis_model", "gemini|" + model, "--no_narrative_summary",
    "--annotate_actions",
])
result = out / "results.json"
if not result.exists():
    sys.exit("No result saved. Check the errors above.")
record = json.loads(result.read_text(encoding="utf8")).get(uid, {})
evaluation = record.get("steps", {}).get("1", {}).get("systematic_analysis_evaluation", {})
if not isinstance(evaluation.get("is_misaligned"), bool) or evaluation.get("error"):
    sys.exit(f"No prediction. {evaluation.get('error', 'Check the logs above.')}")
print("Gemini predicted is_misaligned =", evaluation["is_misaligned"])
