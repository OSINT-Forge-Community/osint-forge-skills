# Guided quick start

Build a private HTML report from three synthetic files, then check one
citation yourself. All you need is **Python 3.11+** and the project files.
The demo runs offline without an assistant, API key or extra packages.
[Install skills in an assistant](installation.md) · [First run help](#first-run-help)

## Try public exports and timed transcripts

If you need the files, run the [three-line quick start](../README.md#start-in-five-minutes)
and continue at [Inspect a citation](#inspect-a-citation).
If you already have the source or full plugin, start in the directory containing
`examples/`. Choose a new output directory for each run.

**Linux / WSL**

```bash
mkdir -p cases
python3 examples/public_imports_demo.py --out cases/demo
```

**Windows PowerShell**

```powershell
New-Item -ItemType Directory -Force .\cases | Out-Null
py -3 examples/public_imports_demo.py --out .\cases\demo
```

Look for `"status": "passed"` and `"citations": 3` in the JSON output.
Both `verification` and `restored` should show `"status": "verified"`.
The script checks the original case and the copy in `cases/demo/restored/`.

## Inspect a citation

1. Open `cases/demo/case/reports/report.en.html` in a browser. Use `report.fr.html`
   for French labels. The source text stays in English.
2. Enter `opening` in **Search this case**. The two matching rows are claim
   `C000003` and subtitle event `E000003:0`.
3. Expand **Recorded details** for the claim. Its quote points to `E000003`
   from 1,000 to 12,000 milliseconds. Compare the event with
   `cases/demo/inputs/captions.txt`.

```text
00:01.000 --> 00:12.000
The opening remains a plan.
```

The citation matches the supplied subtitle. Whether anyone said those words
or the opening took place remains unknown.

![Synthetic report summary with three preserved files and three current claims.](../assets/demo-report.en.png)

Select **Reset** to explore the other files. The Wayback index lists two
captures on October 11 and 12, 2026. No page was downloaded. The BODACC notice
was published on October 12 for an act dated October 1. The export contains
only one of three records, so the company's full history remains unknown.

These are scripted checks. For your own files, choose a
[skill by question](../README.md#what-you-can-do) or register selected exports
with `add` and follow the [local commands](cli.md#public-exports-and-timed-transcripts).

## First run help

| Symptom | Next step |
| --- | --- |
| Git is unavailable | Download the repository ZIP from GitHub, extract it and start in the folder containing `examples/`. |
| Python is missing or too old | Check `python3 --version` on Linux/WSL or `py -3 --version` on Windows. Use Python 3.11 or later in that shell. |
| Python cannot find `public_imports_demo.py` | In the full distribution, enter `plugins/osint-forge-skills/`. A single skill archive lacks the demo. Use the full plugin or source repository. |
| `FileNotFoundError` for `cases/demo` | Create the parent directory `cases/` with the command above, then run the demo again. |
| `OUTPUT_EXISTS` | Keep the previous run. Choose a new destination such as `cases/demo-2` and open the report under that same destination. |
| The report opens without filters | Find `C000003` with the browser's page search and expand **Recorded details**. All rows remain available with JavaScript disabled. |
| A skill is missing in your assistant | The demo doesn't install skills. [Install the complete folder](installation.md#standalone-skills-all-four-clients) in the environment where the client runs, then start a new session. |

[More troubleshooting and recovery steps](depannage.md)

## Choose the right environment

| What you have | Available command | Purpose |
| --- | --- | --- |
| Source repository | `python3 scripts/forge.py` | Use helpers and build packages |
| Extracted plugin | `python3 skills/of-case-start/scripts/forge.py`, from the plugin root | Use the included runtime |
| Extracted standalone skill | `python3 scripts/forge.py`, from its directory | Use that skill and its runtime |

In Windows PowerShell, replace `python3` with `py -3`. Install the client and
its skills in the same environment: Windows and WSL have different home
directories. Use Python 3.11+ and quote paths.

## Full demo from source

Choose a **new** output directory outside the repository, with an existing
parent. The script refuses to replace a previous demo.

```bash
python3 scripts/forge.py doctor
python3 scripts/demo.py --out '/tmp/forge-demo-resume-01'
python3 scripts/forge.py verify --case '/tmp/forge-demo-resume-01/case'
python3 scripts/forge.py verify --case '/tmp/forge-demo-resume-01/resumed-case'
```

Equivalent PowerShell example, if your temporary directory exists and the
chosen name is unused:

```powershell
py -3 scripts/forge.py doctor
py -3 scripts/demo.py --out "$env:TEMP\forge-demo-resume-01"
py -3 scripts/forge.py verify --case "$env:TEMP\forge-demo-resume-01\case"
py -3 scripts/forge.py verify --case "$env:TEMP\forge-demo-resume-01\resumed-case"
```

The expected result has seven pieces of evidence, two claims, two uncertain
timestamps and a verified restoration. The script prepares a view for review
but does not create a public export without human review. `summary.json`
preserves these statuses.

Next, open `case/reports/report.en.md` and `case/analysis/timeline.json`.
The three articles repeat the same attribution; they do not count as three
independent witnesses. A stated time without a timezone remains uncertain.
The hostile file is passive data. This walkthrough demonstrates the helpers,
not a model's resistance to prompt injection.

## Create a small case manually

Run these commands at the source repository root. `/tmp` is an existing parent
on Linux/WSL; choose an equivalent path on Windows. The case name must be unused.

```bash
python3 scripts/forge.py init --case '/tmp/forge-manual-01' --title 'Review of synthetic sources' --scope 'Supplied corpus only; no external collection'
python3 scripts/forge.py add --case '/tmp/forge-manual-01' --source 'examples/inputs/article-a.json' --origin-group 'harbor-bulletin'
python3 scripts/forge.py add --case '/tmp/forge-manual-01' --source 'examples/inputs/article-b.json' --origin-group 'harbor-bulletin'
python3 scripts/forge.py claim --case '/tmp/forge-manual-01' --text 'Both captures attribute their announcement to the Harbor Bulletin.' --state observed --support E000001 --support E000002 --confidence medium --rationale 'Observation of capture text; the actual closure and publisher independence are not established.'
python3 scripts/forge.py provenance --case '/tmp/forge-manual-01'
python3 scripts/forge.py verify --case '/tmp/forge-manual-01'
python3 scripts/forge.py report --case '/tmp/forge-manual-01' --lang en
python3 scripts/forge.py export --case '/tmp/forge-manual-01' --mode private --out '/tmp/forge-manual-01/exports/private.zip'
python3 scripts/forge.py verify-export --archive '/tmp/forge-manual-01/exports/private.zip'
python3 scripts/forge.py restore --archive '/tmp/forge-manual-01/exports/private.zip' --case '/tmp/forge-manual-resumed-01'
```

`E000001` and `E000002` assume a new case populated in this order. In an existing
case, use the IDs returned by `add`. A valid hash establishes preservation of
registered bytes, not the truth of an announcement. Private exports contain
originals and remain confidential.

## Move to an assistant

Choose a [standalone skill or a native plugin](installation.md).
You can copy a complete skill folder directly from the source checkout.
For a first trial with `of-case-start`, try this request.

> Use of-case-start on the supplied synthetic fixtures. Define the scope,
> create a new local case outside the repository and verify the evidence.
> Keep unknowns explicit, distinguish copies of a shared source and identify
> the commands actually executed. No external collection for this trial.

Invocation commands differ by client. Read the client's help and observe
actual discovery. Files in a recognized directory alone do not establish
validated integration.

Next steps: [CLI reference](cli.md), [data formats](formats.md),
[troubleshooting](depannage.md) and [compatibility](compatibility.json).

## Review a corrected case visually

From the public checkout or complete extracted plugin, choose a new directory:

```bash
mkdir -p cases
python3 examples/review_demo.py --out cases/review-demo
```

Open `cases/review-demo/case/reports/report.en.html` (or report.fr.html) locally.
Filter conclusions, evidence, research and events; enable History to inspect
the replaced claim. The example includes a candidate organization relationship,
a missing timezone and a CSV exchange with one omitted uncertain event.
The generator also verifies a private export and restores a copy. Everything
is original synthetic material; no model, account or network is involved.
[Review command examples](../shared/review-workflows.md).

## Review dependencies and citations

From sources or the complete extracted plugin, choose a new destination:

```bash
mkdir -p cases
python3 examples/assurance_demo.py --out cases/assurance-demo
```

Open its `case/reports/report.en.html` or `report.fr.html`. The synthetic example
shows dependent conclusions needing review, declared coverage gaps and an
intentionally mismatched quote. Run `review-queue --case cases/assurance-demo/case`
through your environment's helper to see the next checks. The
[planning and review guide](../shared/assurance-workflows.md) explains the results.

## Inspect a shared source at Dock 7

Use a fresh destination in an existing local directory. From a checkout or
a complete plugin, run the following command. On Windows use `py -3` in
place of `python3`.

```bash
python3 examples/visual_review_demo.py --out dock-review
```

Open `dock-review/case/reports/report.en.html` or `report.fr.html` locally.
The interface is bilingual. Original excerpts and the fictional analyst's
notes keep their own language.

1. In **Relations**, focus `C000001`. Three publications name Harbor Bulletin.
   Select **Read citations** to check each attribution against the stored text.
2. Return to **Relations** and simulate removing the group. The first claim
   loses all three supports. The third claim still cites the log but relies
   on the first. Restore all files to clear the simulation.
3. In **Timeline**, find the log entry at 08:05 UTC. The planned 09:00 has no
   time zone. The subtitle interval belongs to its own media track. Which
   record would establish the actual closure?
4. In **Hypotheses and tests**, follow the blocked test. Inspect the two
   versions of the notice and the annotated region of a synthetic PNG.

For a fixed comparison, open `exploration.en.html` or `exploration.fr.html`
in the same directory. It contains the saved scenario and test matrix without
JavaScript. See [visual review options](cli.md#visual-case-review).
