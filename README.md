<p align="center">
 <img src="assets/readme-banner.en.png" alt="Silex the lynx and Rivet the automaton investigate a copper clue." width="100%">
</p>

<h1 align="center">OSINT Forge Skills</h1>

<p align="center">
 <strong>Trace each finding back to its source in a searchable HTML report.</strong><br>
 16 open-source OSINT and forensic skills for Claude Code, Codex, OpenCode and Gemini CLI.
</p>

<p align="center">
 <a href="VERSION"><img src="https://img.shields.io/badge/Version-1.3.0-965D31?style=flat&amp;labelColor=24292F&amp;logo=github&amp;logoColor=white" alt="Version 1.3.0"></a>
 <a href="#the-skills"><img src="https://img.shields.io/badge/Skills-16-64748B?style=flat&amp;labelColor=24292F" alt="16 Skills"></a>
 <a href="#tools-you-can-use"><img src="https://img.shields.io/badge/Optional_Tools-4-786452?style=flat&amp;labelColor=24292F" alt="4 Optional Tools"></a>
 <a href="docs/installation.md"><img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat&amp;labelColor=24292F&amp;logo=python&amp;logoColor=white" alt="Python 3.11+"></a>
 <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache--2.0-5C6670?style=flat&amp;labelColor=24292F" alt="Software License: Apache-2.0"></a>
</p>

<p align="center">
 <a href="https://skills.osint-forge.com/">Project website</a> · <a href="README.fr.md">Français</a> · <a href="#install-in-your-ai-assistant">Install skills</a> · <a href="#what-you-can-do">Choose a skill</a> · <a href="docs/demarrage.md#first-run-help">Troubleshooting</a>
</p>

<a id="start-in-five-minutes"></a>
<a id="try-a-case"></a>

## Quick start

**Linux or WSL with Git and Python 3.11+.** Once downloaded, the demo runs offline without an account, model or extra packages.

```bash
git clone https://github.com/OSINT-Forge-Community/osint-forge-skills.git
cd osint-forge-skills
mkdir -p cases && python3 examples/public_imports_demo.py --out cases/demo
```

Look for `"status": "passed"` and `"citations": 3`. Open
**`cases/demo/case/reports/report.en.html`** and type `opening` in **Search this case**.
You'll find the subtitle “The opening remains a plan.” and the claim that cites it.

<details>
<summary>Windows PowerShell or already downloaded?</summary>

```powershell
git clone https://github.com/OSINT-Forge-Community/osint-forge-skills.git
Set-Location osint-forge-skills
New-Item -ItemType Directory -Force .\cases | Out-Null
py -3 examples/public_imports_demo.py --out .\cases\demo
```

Already have the files? In the folder containing `examples/`, skip the first
two lines for your shell. For a second run, use `cases/demo-2` as the output path.
[ZIP layout and setup help](docs/demarrage.md#first-run-help).

</details>

<details>
<summary>Preview the synthetic report and explore other demos</summary>

![Local report showing three preserved files, three claims and zero citation issues.](assets/demo-report.en.png)

The demo checks the cited text, exports the private case and verifies the
restored copy. The sample contains subtitles only, so the audio remains unverified.
[Follow a citation back to its source](docs/demarrage.md#inspect-a-citation).

| Demo | Try it for |
| --- | --- |
| [First case](docs/demarrage.md#full-demo-from-source) | Seven evidence items, two claims and a shared publication origin |
| [Corrections and visual review](docs/demarrage.md#review-a-corrected-case-visually) | History, annotated events, candidate relations and exchange formats |
| [Dependencies and citations](docs/demarrage.md#review-dependencies-and-citations) | Conclusions needing review and an intentionally mismatched quote |

These are scripted examples made from original synthetic material. They do not
measure a model's investigation quality.

</details>

## What you can do

If you have a question and a folder of files, start with
[`of-case-start`](skills/of-case-start/SKILL.md) to define the scope and preserve the originals.
For a specific question, [install the matching skill](#install-in-your-ai-assistant).

| Question | Start with | What to check |
| --- | --- | --- |
| Which versions of a notice are worth comparing? | [`of-version-compare`](skills/of-version-compare/SKILL.md) | Find the dates in a Wayback CDX index, then compare the two saved pages. The index alone contains no page text. |
| When was a company notice published? | [`of-organization-research`](skills/of-organization-research/SKILL.md) | Match the SIREN in a BODACC export. Compare the publication date with the date of the act and flag missing records. |
| Where does a video mention a planned opening? | [`of-media-forensics`](skills/of-media-forensics/SKILL.md) | Find the quoted passage and its time range in supplied SRT or WebVTT subtitles. Check the audio separately. |
| Do two articles independently confirm a claim? | [`of-source-provenance`](skills/of-source-provenance/SKILL.md) | Trace both attributions to see whether they repeat one announcement. |
| Which claims does a corrected CSV affect? | [`of-version-compare`](skills/of-version-compare/SKILL.md) | Follow changed cells to their conclusions. Check new rows against totals and claims about absence. |

Ask the [offline planner](docs/cli.md#contextual-planning-and-review) from the
source checkout or a complete skill folder. It suggests a method and lists
missing guides for the current steps and the deferred conclusion.

```bash
python3 scripts/forge.py plan --question "Do two articles independently confirm a claim?"
```

[All 16 skills by task](#the-skills) · [Local commands](docs/cli.md) · [Guided demo](docs/demarrage.md)

## Why use OSINT Forge Skills?

| Your advantage | What the project provides |
| --- | --- |
| **Revisit every finding** | Preserved originals, source references and citations to pages, lines, records or complete subtitle intervals |
| **Keep uncertainty visible** | Alternative hypotheses, contradictory evidence, source-origin review and explicit gaps |
| **Resume with a clear next step** | Phased plans, a prioritized review queue and correction history without erasing earlier findings |
| **Keep control of your tools** | Offline Python standard library, no runtime telemetry and no mandatory provider or automatic tool installation |
| **Hand off usable work** | Private searchable HTML reports in English/French, verified case export/restore, GraphML and Timesketch-field CSV |

![Preserve selected evidence, examine sources and contradictions, share a reviewed report.](assets/workflow.en.svg)

<a id="tools-you-can-use"></a>

## What is included

| Component | What you get |
| --- | --- |
| **16 skills** | Investigation methods, focused workflows and evidence-handling rules for your assistant |
| **Forge CLI** | Local intake, parsing, comparison, review, reports and portable case exports |
| **Optional MCP stdio** | Five planning/research tools, bundled method resources and two count-only tools for a startup-selected case |
| **Four optional adapters** | ExifTool for metadata, pdftotext for PDF text, Tesseract for OCR and ffprobe for media metadata |

Each complete skill folder contains its runtime, guides, license and notice.
Optional executables are installed and selected by you. Their results retain
the source hash, tool version and arguments. [Tool workflows](shared/tool-workflows.md)
· [CLI reference](docs/cli.md) · [MCP setup](docs/mcp.md).

## Search with Google dorking

Prepare targeted queries locally, then run them with your assistant's authorized
web tools. Dated source cards and six pivot workflows help choose the next check.
The runtime does not submit searches or collect pages.

```bash
python3 scripts/forge.py dorks --phrase "Harbor Example Ltd" --site example.org --filetype pdf
```

The example uses a fictional organization and a reserved domain.
[Search workflow and operators](shared/research-workflows.md#google-dorking-with-host-web-tools).

<details>
<summary>Research workflow and technical components</summary>

![Prepare a query locally, search through authorized host tools, then preserve selected sources.](assets/search-workflow.en.svg)

## What powers the project

![Offline Forge core, optional local tools and host-controlled assistant capabilities.](assets/toolkit.en.svg)

The runtime and workflows are original. Reviewed research approaches inform
some methods without bundling third-party OSINT runtimes or services.
[References and attribution](shared/research-workflows.md#design-references).

</details>

<a id="install-in-your-ai-assistant"></a>

## Connect your assistant

Use `osint-forge-skills-1.3.0.zip` for all 16 skills or choose a single
`of-*-1.3.0.zip`. [Check the archive against SHA256SUMS](docs/installation.md#verify-a-package)
before extracting it.

For a first case, copy the **whole** `skills/of-case-start/` folder into
[your client's skills directory](docs/installation.md#standalone-skills-all-four-clients).
Stop if that skill is already installed. You can also use the
[Skills CLI](docs/installation.md#direct-installation-with-the-skills-cli)
or build native plugin archives from source with `python3 scripts/package.py`.

| Claude Code | Codex | OpenCode · Gemini CLI |
| :---: | :---: | :---: |
| [Native plugin](docs/installation.md#native-claude-code-plugin) | [Native plugin](docs/installation.md#native-codex-plugin) | [Standalone skills](docs/installation.md#standalone-skills-all-four-clients) |

> Use of-case-start on these supplied documents. Preserve the originals,
> examine contradictions and prepare a referenced report. Keep unknowns explicit.

Your client controls model access, costs and any web research.
Installation routes and observed client trials are documented separately.
[Compatibility record](docs/compatibility.json).

<a id="the-12-skills"></a>
<a id="the-skills"></a>

## Pick your investigation stage

| Stage | Skills |
| --- | --- |
| **Scope** | [Case start](skills/of-case-start/SKILL.md) |
| **Check sources** | [Provenance](skills/of-source-provenance/SKILL.md) · [Domains](skills/of-domain-infrastructure/SKILL.md) · [Organizations](skills/of-organization-research/SKILL.md) · [Geolocation](skills/of-geolocation/SKILL.md) |
| **Examine files** | [Documents](skills/of-document-triage/SKILL.md) · [Media](skills/of-media-forensics/SKILL.md) · [Browser history](skills/of-browser-artifacts/SKILL.md) · [Windows exports](skills/of-windows-artifacts/SKILL.md) · [Agent event exports](skills/of-agent-artifacts/SKILL.md) |
| **Test explanations** | [Timeline](skills/of-log-timeline/SKILL.md) · [Correlation](skills/of-evidence-correlate/SKILL.md) · [Hypotheses](skills/of-hypothesis-audit/SKILL.md) · [Version comparison](skills/of-version-compare/SKILL.md) |
| **Hand off** | [Report](skills/of-investigation-report/SKILL.md) · [Export](skills/of-case-export/SKILL.md) |

<a id="what-has-been-verified"></a>
<a id="benchmarks"></a>

## Tests & benchmarks

**December 14, 2026.** All 365 local tests passed on Linux/WSL for package
1.3.0. Checks covered all 16 skills and 17 ZIPs. The [Dock 7 demo](docs/demarrage.md#inspect-a-shared-source-at-dock-7)
ran from both the source checkout and the built plugin.

[Package 1.3.0](CHANGELOG.md) keeps case schema **4**. Existing schema 4
cases need no migration.

- Earlier official MCP SDK checks passed. Selected native Windows suites also
  passed on the October 25 snapshot, with two symlink skips per Python version.
- Historical client/model pilots remain available with their exact scope.
  They do not establish a general gain in accuracy, speed or token cost.
- Live provider APIs, full client/platform coverage, general prompt-injection
  resistance and audio accuracy are not established by these local tests.

[Reproduce a demo and read the results](benchmarks/README.md)
· [Dated compatibility and limits](docs/compatibility.json).

**Before using real evidence:** your host controls what a remote model receives.
Hashes check bytes, not authenticity. Review exports before sharing. Masking
alone does not guarantee anonymization. [Security](SECURITY.md).

## Help shape the project

[Open an issue](https://github.com/OSINT-Forge-Community/osint-forge-skills/issues)
for feedback, a reproducible bug or a proposed workflow.
[Contribution guide](CONTRIBUTING.md).

Security: [security@osint-forge.com](mailto:security@osint-forge.com)<br>
Personal data: [privacy@osint-forge.com](mailto:privacy@osint-forge.com)

---

[Documentation](docs/README.md) · [CLI](docs/cli.md) · [Troubleshooting](docs/depannage.md) · [Package version](VERSION) · [Changelog](CHANGELOG.md)

Software, skills and text: **[Apache-2.0](LICENSE)** · [NOTICE](NOTICE).<br>
Visuals © OSINT Forge, all rights reserved. [Asset provenance](docs/branding/README.md).<br>
Silex and Rivet are promotional mascots. Client names imply no affiliation or endorsement.
