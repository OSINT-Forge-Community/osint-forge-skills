# Changelog

## 1.3.0 - 2026-12-14

The complete distribution and all 16 standalone skills now carry version
1.3.0. [Verify the ZIPs with SHA256SUMS](docs/installation.md#verify-a-package).
Cases already using schema 4 need no migration.

### Choose a method from a question

- Ask the [local planner](docs/cli.md#contextual-planning-and-review) in English
  or French about timed subtitles, independent reporting or corrected CSV rows.
- See which guides are missing for the current actions and for later steps.
  The local MCP server uses the same method list as the command line.

### Visual case review

- Follow claims to their citations, inspect shared origins and simulate
  removing sources without changing the case.
- Explore event tracks, validity dates and hypothesis tests. Review changed
  text, annotated image regions and records added since a saved checkpoint.
- Try the [Dock 7 walkthrough](docs/demarrage.md#inspect-a-shared-source-at-dock-7)
  locally in English or French.

### Review claims affected by CSV changes

- Follow changed CSV cells through citations and dependent claims. Flag
  possible key reuse with selected identity fields and inspect additions.
- Review the first differing text in context, see conflicts before paging
  organization matches and keep tests visible after a hypothesis is retired.
- Read opposing comments together and inspect priorities in the private
  English or French [exploration report](docs/cli.md#trace-csv-changes-to-claims).

### Offline exploration and review

- Compare keyed CSV records, inspect hypothesis tests and trace which claims
  depend on an excluded source.
- Find similar passages and possible organization matches for manual review.
- Preview proposed comments without applying them and display selected
  results in a [private exploration report](docs/cli.md#offline-exploration).

### Faithful HTML comparisons and portable analysis outputs

- Preserve block and table cell boundaries in HTML/MHTML text extraction so
  distinct cells do not silently collapse into identical comparison inputs.
- Identify the extraction method and document explicit revision of older analyses.
- Reject nested analysis destinations before writing, matching the existing
  citation and private export contracts.

### Actionable diagnostics and coherent resume plans

- Return useful CLI syntax constraints and command help without echoing private inputs.
- Stop plans without an active next action, distinguish review work from material
  actions and retain full review counts when the action budget truncates the queue.
- Identify the running Python runtime and optionally check an explicitly selected
  installation against existing receipts without changing installed files.
- Describe optional count-only case summaries in MCP output schemas and reject
  undeclared summary fields. No new evidence-reading or writing MCP tool is added.

### Earlier source updates included in this package

#### Citation preparation and review feedback

- Prepare exact citations and analysis hashes before recording findings.
- Surface absent citations, semantic-review limits and partial exports in reports.
- Clarify archive member counts and include private restore instructions.
- Separate compatible hypotheses and require final checks after corrections.

#### Relevant planning actions

- Compare selected local text versions without requiring dated web captures.
- Distinguish metadata examination from geolocation through an explicit media
  goal, relevant prerequisites and actions assigned to the appropriate method.
- Ask for a missing media goal and identify optional method references separately
  from returned actions. Keep plans advisory in both the CLI and optional MCP.
- Align shared review guides with schema 4 and explain declared completion limits.

#### Product overview and user guides

- Present concrete investigation outcomes, local control, traceable findings
  and portable handoff in the English and French overviews.
- Lead with the public-export demo and guide users from their objective to the
  appropriate command, method, installation route or report.
- Align schema 4, MCP tool counts and dated verification information while
  retaining the scope of historical client, model and platform trials.

#### Public exports and timed transcripts

- Select supplied Wayback CDX entries by exact URL and capture-date window,
  retaining original row references and index coverage limits.
- Build BODACC publication chronologies by SIREN from supplied JSON exports,
  separating publication and declared event dates and identifying partial pages.
- Parse supplied SRT/WebVTT cues offline with original line references and
  declared transcription/translation context. Check complete cue interval
  citations against stored text without claiming audio verification.
- Include an original synthetic demo with citations, reports and export/restore.
  No provider, remote MCP, acquisition or automatic transcription is added.

## 0.3.0 - 2026-10-25

- Capture coherent private exports and reject ambiguous CSV headers and rows.
- Reuse verified read state and bounded citation caches within an operation.
- Install, update and remove selected skills without building archives. Retain
  old receipt support, modified-file refusal and recoverable transactions.
- Add schema 4 hypotheses, discriminating tests, citation-level origins and
  append-only entity/relation/requirement correction or withdrawal. Older cases
  remain readable and upgrade only through a verified copy.
- Plan concrete phased actions, prioritize recorded review gaps and retain
  prerequisites, budgets, resume state and advisory host specialization.
- Expose allowlisted methods and recipes through MCP resources, validate output
  schemas, return actionable errors and support bounded cancellable case work.
- Verify qualified PDF page excerpts, compare derived text directly, interpret
  explicitly selected Codex event exports and flag incomplete tool-call pairs.
- Add compact skill invariants and recipes, applicable-region source filtering,
  and reproducible optional MCP SDK qualification. Compress distribution ZIPs
  without changing the private case archive format.

This is a local source delivery. Compatibility observations retain their exact
versions and scope. No publication or general model quality gain is implied.

## Unreleased - prioritized review and viewer improvements

- Add a bounded, read-only review queue that links current premise revisions,
  citation issues and declared coverage gaps to suggested skills and next checks.
  Counts cover all items even when the displayed queue is limited; an empty
  queue does not establish truth or completeness.
- Add an optional count-only MCP review summary for the startup-selected case,
  without returning case text, paths, identifiers or source-category names.
- Refresh the private EN/FR HTML viewer with summary cards, readable coverage
  and citation outcomes, focused filters, accessible themes and print styling.
- Index derived event ranges for citation checks instead of rescanning every
  event per requested record, preserving bounds and duplicate/missing checks.
  Pre-index viewer search text and event annotations for repeated review.

## Unreleased - research, Google dorking and local MCP

- Add six original advisory pivot cards and offline quoted search templates,
  with explicit prerequisites, inference limits and stopping conditions.
- Expose planning, static sources, pivots and queries through an optional
  standard-library-only read-only MCP stdio server. An operator may select one
  case at startup for count-only byte/reference verification.
- Bundle the runtime and research guide in each standalone skill. MCP activation
  is explicit; no global client settings or mandatory services are added.
- Add a bounded Google dork builder through CLI and MCP: exact phrases, domain,
  file type, exclusions and dates, with a search URL and host execution workflow.
- Present evidence traceability, review, portability, included technologies and
  optional integrations in both English and French READMEs, with original
  localized SVG diagrams for search data flow and the project toolkit.

## 0.2.0 - 2026-10-15

Local preparation; no tag or publication is implied.

- Add schema 3 premise dependencies and transitive review warnings, explicit
  analysis revisions, declared coverage requirements and dated entity context.
  Read schema 1/2 and migrate only through a verified copy.
- Check qualified UTF-8 and structured-record citations without claiming
  semantic support, OCR accuracy or authenticity.
- Enrich advisory plans with questions, declared capabilities, budgets and
  case review state; include nine dated static source cards and export profiles.
- Strengthen all existing workflows, including competing geolocation candidates
  and viewpoint checks. Add a selected normalized agent-event export skill
  (16 total), with no live collection or tool-call execution.
- Add an original offline assurance demo with EN/FR reports and export/restore.
  Model trials and external application imports retain their actual test status.

## Unreleased - directly installable skill folders

- Include generated offline runtimes, common references, licenses and notices
  in every versioned skill folder for direct copying or Skills CLI installation.
- Synchronize from `shared/` with `scripts/package.py`; use `--sync-skills` for
  folders only. Check mode refuses missing or divergent resources without writes,
  and synchronization preserves unrecognized runtime files by refusing the update.
- Document local Skills CLI installation separately from remote publication,
  directory indexing and actual model trials.

## Unreleased - evidence review and interoperability

- Use standard Shields.io badges embedded in HTML in both README editions.
  Keep the SVG investigation workflow, use title-case badge labels and muted
  colors, and remove decorative emojis.

- Add schema 2 cases with precise claim locators, append-only corrections,
  research coverage, evidence-backed entities/relations and event annotations.
  Read v1 cases and explicitly upgrade into a new verified copy.
- Add private offline HTML review in EN/FR, timeline filters and relation diagrams;
  preserve all history, with no remote scripts or resources.
- Add per-file intake manifests, supplied HTML/MHTML text extraction, bounded
  UTF-8 version comparison, mapped forensic CSV, GraphML and Timesketch-field CSV.
- Add explicit external-tool result reuse with input/binary/version/argument
  checks and a visible reuse status distinct from fresh execution.
- Add organization, document-version and Windows-export investigation skills
  (15 total), selective routing and an original synthetic review demo.
- Add complete CLI intake measurements; real-tool/browser and model trial
  observations are scoped separately in the compatibility and benchmark guides.


## 0.1.4 - 2026-10-14

Local package version alignment; no tag or publication is implied.

- Reduced both README editions by about half, added colored local SVG workflow
  diagrams and badges, and moved detailed validation notes into disclosures.
- Synchronized package, marketplace, skill and runtime version metadata at 0.1.4.
  Historical benchmark and compatibility observations retain their original scope.

- Published contribution guidance for GitHub feedback, bugs and suggestions,
  with issue labels and separate security and personal-data email contacts.
  Included the public guide in the full plugin; maintainer notes remain local.

- Added optional local adapters for ExifTool, ffprobe, Poppler pdftotext and
  Tesseract, with explicit executable selection, evidence copies, bounded
  execution and provenance-bearing analyses. No third-party binary is bundled
  or installed. Synthetic adapter tests are distinct from real-binary trials.
- Added host-tool workflows for authorized public-source, DNS/RDAP and map
  research. Updated five skills and both README editions with tool capabilities,
  prerequisites and integration-test limits. Python helpers make no web lookup.

- Preserved source row index `0` in timeline CSV exports after chronological
  sorting, while retaining empty missing timestamps and spreadsheet formula
  neutralization. Original evidence and JSON analyses remain unchanged.

- Clarified OSINT Forge ownership and reserved rights for visual assets,
  separately from the Apache-2.0 software license. Kept creative direction
  and source references local; public provenance retains output metadata.
- Refined the README benchmark summary around reproducible checks and linked
  the exploratory agent comparison without implying a demonstrated skill gain.

- Removed explanatory source comments and docstrings while preserving CLI help
  and executable directives; regenerated packages and reran the offline benchmark.
- Recorded a six-session Codex SkillsBench citation-check pilot: 3/3 passed in
  each arm, with no observed explicit skill reads and no demonstrated accuracy gain.
  Published minimized results, frozen input hashes and the optional evaluation adapter.

- Simplified both README editions with a shared investigation diagram, synthetic
  report preview, short demo and skills grouped by stage. Detailed measurements
  now live in the benchmark guide; installation links lead to client sections.

- Bounded browser SQLite values and cumulative output before materialization;
  preserved exact URLs and excluded legacy clipped URLs from equality matches.
- Corrected fractional-second ordering and retained unrepresentable UTC dates
  as invalid events. Preserved full accepted scope and rationale in reports.
- Recognized Markdown-escaped credential keys during sharing preparation and
  public-export checks.
- Added explicit `add-many` intake with a case lock and full verification before
  and after the batch, reducing repeated raw reads. Partial completion is explicit.
- Added a public, offline synthetic benchmark runner, measured results and
  a sourced guide for evaluating skills with external benchmarks.
- English is now the primary README and user documentation language, including
  navigation, walkthrough commands, examples and skill discovery descriptions.
- Preserved the full French overview in README.fr.md; README.en.md redirects
  readers to the main English README. Existing guide paths remain stable.
- Added an English banner and translated the local license badge; generated
  distribution READMEs use the English banner. Both banner variants have provenance.
- English remains the default report language; optional French labels are retained.

## 0.1.0 - 2026-10-13

- Initial 12 task-specific OSINT and forensic skills with FR/EN documentation.
- Detailed French README, preserved English edition, local brand banner with
  Silex and Rivet, and source SVG badges.
- User documentation: installation, synthetic walkthrough, CLI reference,
  data formats, troubleshooting and observed compatibility.
- Portable case contract, evidence-linked claims and explicit uncertainty.
- Offline standard-library utilities for intake, history, timelines and reports.
- Deterministic private/public archives, integrity verification and case resume.
- Native Claude/Codex packaging and standalone installations for four clients.
- Original synthetic examples for source provenance, uncertain times and case handoff.

At initial implementation, native discovery/invocation and model behavior were untested. This entry
records local implementation, not publication or certification of all clients.
