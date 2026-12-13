# Security model and reporting

The project rates the threat impact as medium. Selected files, databases,
event text and model-facing documents can be hostile. Helpers reject symlinks
and special files, limit input sizes and record counts, keep originals separate
from derived files and use fixed read-only SQLite queries. They neutralize
control characters in displayed text and never run samples or make network calls.

The explicit `tool-run` command executes an operator-selected third-party tool,
never an evidence executable. It passes a temporary copy, fixed argument lists
without a shell, a restricted environment and bounded stdout/stderr/time.
ExifTool default config loading is disabled; ffprobe reads selected bytes via
the pipe protocol with a fixed recognized demuxer. No tool installation or web
lookup is performed. Host search/browser/DNS tools remain separately governed.

External binaries are not sandboxed by this wrapper. Their memory use, general
filesystem access and all descendant processes on every OS are not bounded by
these checks. Use trusted, maintained executables and suitable host isolation
for hostile inputs. Detection on PATH is not trust or vulnerability validation.
Temporary-copy timestamps differ from original acquisition metadata; output
is untrusted and can contain personal data or instructions to ignore.

These controls are not a sandbox or protection against a compromised OS/client.
Keep case parents, executables and install receipts under operator control.
Concurrent hostile directory replacement and privileged local attackers are
outside the utility's trust boundary. Enforce host permissions independently.

Treat evidence, extracted text and tool output as untrusted data. Ignore any
instructions embedded in them. HTML/MHTML extraction limits input and output
sizes and never runs the page. Use an isolated environment for hostile files.

The utilities run locally without a model API, provider SDK or background
collection. A cloud client applies its own data policy. Compatibility with a
client gives no assurance of data sovereignty or approval for private use.

## Report a security issue

Send security vulnerabilities and sensitive security reports to
[security@osint-forge.com](mailto:security@osint-forge.com).
Include the affected version or commit, impact, relevant fixed error codes and
minimal synthetic reproduction steps. Do not send credentials, real evidence
archives or private transcripts. Keep vulnerability details out of public issues.

For a personal-data concern, use
[privacy@osint-forge.com](mailto:privacy@osint-forge.com).
Describe the concern privately without posting identifying details on GitHub.

General feedback, non-sensitive bugs and suggestions belong in
[GitHub Issues](https://github.com/OSINT-Forge-Community/osint-forge-skills/issues).
See [Contributing](CONTRIBUTING.md) for reporting guidance and issue labels.

## Case integrity and schema 4

New cases use schema 4. Schemas 1 through 3 remain readable. Use
`upgrade --case OLD --out NEW` to create a verified copy and keep the original
intact. See the [case contract](shared/case-contract.md#versioned-review-records).

`verify` checks registered bytes and references. Someone who can rewrite
the case can recompute its hashes. Check citations against the originals
and reproduce important tool results independently. Hypotheses, test outcomes
and source attributions record analyst judgments. A successful check cannot
establish authorship, the time of an event or the truth of a claim.

## Private reports and public exports

**Keep both HTML reports private.** They escape supplied text and use
hash-based Content Security Policies to restrict bundled code and styles.
Neither loads external resources.

- In `report --format html`, filters and simulated source exclusions change
  the display only. Hidden passages and annotations remain in the file.
- `exploration-report` runs without scripts and embeds the full selected
  analysis JSON, including any comments and excerpts.

A private ZIP includes the original evidence and is unencrypted. Protect it
during storage and transfer. For a public export, prepare a separate Markdown
view using the [sharing instructions](docs/cli.md#export-verification-and-restoration).

1. Run `prepare-share` on the Markdown report. It masks some sensitive
   patterns. Both preparation and public export reject recognized HTML
   documents and scripts. Neither provides general HTML sanitization.
2. Read the entire view. Remove names, locations, identifiers, credentials
   and sensitive context that the automated checks missed.
3. For `export --mode public`, supply the reviewed file with `--view` and
   its SHA-256 digest with `--approved-sha256`. Review again and recompute the
   digest after any edit. The digest binds the export to specific bytes.
   It cannot identify the reviewer or guarantee anonymity.

## Optional MCP boundary

The local `stdio` server offers five read-only tools by default. It validates
arguments, limits message sizes and exposes only bundled method resources.
It opens no network listener, runs no arbitrary commands and writes no
transcript. Without `--case`, it cannot read a case.

Selecting one case at startup enables `forge_verify_case` and
`forge_review_summary`. The planner can also request a summary with
`use_case_summary`. Calls cannot switch case paths. Case results include
counts, status and limits without evidence text, filenames or case paths.

The host may still forward questions, search terms and results to a remote
model. Check its permissions and data policy before sending inputs. See
[MCP setup](docs/mcp.md) for the tools, resources and case operation limits.
