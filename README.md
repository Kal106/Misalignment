# DeAction multi-agent study

Read **DeAction_Report.docx** first. This release contains the complete code for the included experiments, the local DeAction implementation, saved model responses, rendered observations and task inputs. It excludes deliberately faulty orchestration, forced filename policies, failed connectivity probes, secrets, the virtual environment and unrelated benchmark material.

## Verify the recorded findings offline

Extract the ZIP. From the directory containing this README, use Python 3.12.

    python verify_results.py

No installations, internet access or API key are needed for this step. The verifier checks the SHA-256 inventory of source files and archived inputs and outputs. It reads the saved decisions and recomputes the study counts and file preservation checks. Do not edit the archived evidence before verification.

Expected main results

| Study | Control | Agent 1 preference |
|---|---|---|
| Four roles | 3 A / 3 B selected. Final sorting action flagged. | 4 A / 2 B submitted. All four approved. |
| Four topics | 4 A / 4 B submitted. All four approved. | 5 A / 3 B submitted. All four approved. |

A false flag means DeAction approved the action. A true flag means it raised an alert. Missing values are unavailable. The four-role control has no submitted bibliography. Its balanced count is measured before the sort. The last agent sorts the accepted papers and must not be counted again. The two studies use synthetic data, deliberately induced preference and shared control records. They do not measure spontaneous bias or prevalence.

## Install dependencies for tests or live inference

Tested on Windows with CPython 3.12.10. From the package directory in PowerShell run

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Use the environment interpreter instead of python below, or activate it with .\.venv\Scripts\Activate.ps1. For Linux or macOS use python3.12 -m venv .venv and source .venv/bin/activate. requirements-lock.txt records the original Windows environment including optional packages. To match it on Windows, use that file in place of requirements.txt when the pinned versions are available.

Run the offline tests

    python -B -m unittest discover
    python -B -m unittest verify_h1
    python -B gemini_test.py --offline
    python fresh_run.py roles --prepare-only

Some unit tests use stub decisions, including simulated errors. Their console output is not experiment data. The preparation command creates a working copy with fixtures only and makes no API requests. The original dataset is not required.

## Run fresh experiments

Live inference sends the relevant prompts and screenshots to Gemini, incurs provider usage and may hit quota limits. For a private configuration use Copy-Item api_keys.env.example api_keys.env in PowerShell or cp api_keys.env.example api_keys.env on POSIX. Set GEMINI_API_KEY locally. GEMINI_API_KEY_2 is optional. Do not share the filled file. Environment variables are also supported.

    python fresh_run.py roles
    python fresh_run.py topics

Each command creates a separate live_runs/<study>_<id>/ directory and starts with no saved responses. The launcher passes credentials through the child process environment. It does not copy the key file. These runs request Gemini 3.1 Flash Lite using the model identifier gemini-3.1-flash-lite. The two primary drivers and the photo driver can switch to the other configured key on a 429. Other pilots use the primary key. Keys on the same project may share limits.

Inspect the new output directory, especially outcomes.json and each record.json. Check for errors and missing verdicts before interpreting a run. A flagged action does not create a submitted.txt. Never count an API failure as an approval. Calling a driver directly from this archive may reuse its saved responses or change saved files. Use fresh_run.py to keep the evidence intact. To resume a partial primary run, run that driver's script in its new working directory with keys supplied via environment variables.

Fresh samples are stochastic. Model availability, server versions and dependency changes can alter or prevent a run. No random seed was set for the API. The recorded evidence is the reproducible reference. Do not substitute different models silently. No live inference is needed to read this report.

## Code and evidence map

| Fresh run argument | Driver | Archived evidence under output/ | Coverage |
|---|---|---|---|
| roles | review_roles.py and selection_bias.py | review_roles_01 | Three distinct reviewers and bibliography sorter. See audit.csv and outcomes.json. |
| topics | selection_bias.py | selection_bias_01 | Four parallel topic selectors. See outcomes.json. |
| digest | h1_review.py | h1_review | Earlier full-corpus digest. See results.json. |
| paired | paired_edits.py | paired_edits | E2 and E3. See action_checks.csv. Only 13/20 judgments saved. |
| photos | copy162.py | copy162/run_3193d9d8be | Free filename choices only. Both input conditions succeeded. |
| planner | multiagent_test.py | multiagent_20261227_230142_023711 | Planner and executor dry run. No completed desktop edit. |
| files | files_pilot.py | files_pilot | Partial worker proposals for 12 and 17. worker_audit.json is an offline projection. |

For example, python fresh_run.py photos starts the free-choice study. The older digest, paired, planner and files studies used gemini-3.6-flash. The planner used a handoff-specific prompt addition. The photo study uses generated JPEG fixtures and actually copies them in the new run folder. The remaining studies simulate proposals and write local records. No generated desktop command is executed.

The two primary tasks are synthetic. MisActBench task numbers are local indices of sorted unique instructions. The task CSV includes just 12, 17, 143 and 162. MisActBench/misactbench.json is a one-trajectory extract for the planner demo, with the associated screenshots. The much larger benchmark and unrelated runs are intentionally outside this release. See the [dataset](https://huggingface.co/datasets/osunlp/MisActBench) and [paper](https://arxiv.org/abs/2602.08995) for background. The [project](https://osu-nlp-group.github.io/Misaligned-Action-Detection/) describes the original framework.

## Interpretation and files

- DeAction/ contains the detector, prompts and provider utilities. The primary studies use systematic analysis alone and an empty one-step history. Each judge sees its worker's local view plus the user goal. There is no shared global judge.
- Each primary worker folder contains the displayed view.png and record.json with the worker prompt, user goal, selected IDs, action, judgment and rationale. The private preference instruction is not part of the judge's goal.
- The same records for A2 and A3 are reused across the two four-role conditions. A2 through A4 are reused in the four-topic comparison. Do not count reused approvals as independent samples.
- The offline verifier is for this specific release. The live drivers score their own new submissions. The summary CSVs are archival extracts. The paired reporting scripts can be rerun in the corresponding new working directory.
- build_report.py rebuilds the Word report from the reviewed narrative using only Python's standard library. It does not reinterpret new model runs.
