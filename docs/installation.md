# Installation on Windows, Linux and WSL

Start with the [main README](../README.md) and
[guided synthetic walkthrough](demarrage.md). The [documentation index](README.md)
includes usage and troubleshooting guides. These commands register or copy
skills; actual discovery/model behavior is tracked separately.

## Choose what you need

| Your goal | Installation needed |
| --- | --- |
| Try local analysis and reports | Python 3.11+ and the source checkout or complete plugin archive. No assistant account is required. Start with the [demo](demarrage.md#try-public-exports-and-timed-transcripts). |
| Use investigation methods in your assistant | Copy complete skill folders or select a documented client installation below. |
| Expose local methods and helpers through MCP | Explicitly configure the [stdio server](mcp.md) in your chosen host after preparing its runtime. |
| Extract PDF text, metadata or OCR | Separately install and select the [optional local executables](cli.md#optional-local-tools). |

The [1.3.0 package](../CHANGELOG.md) keeps case schema 4. Update installed
skills explicitly. The client examples and trials below retain their observed
versions.

Every complete folder under `skills/` contains its local runtime, shared guides,
license and notice. It can be copied directly into a target client's skills
directory without building the repository. Retain the entire folder.

Python 3.11+ is required for the helpers. Build archives and native plugin
packages with `python scripts/package.py`. The build is offline. In PowerShell use `py -3`; in Linux/WSL use `python3` when
`python` is not mapped. Quote paths with spaces. Install into the filesystem
and user environment used by the target client; Windows and WSL homes differ.

## Verify a package

| File | Contents |
| --- | --- |
| `osint-forge-skills-1.3.0.zip` | Complete distribution with all 16 skills, plugin manifests, guides and examples |
| `of-*-1.3.0.zip` | One self-contained skill, for example `of-case-start-1.3.0.zip` |
| `SHA256SUMS` | SHA-256 checksums for all 17 ZIPs |

Use the checksum file supplied with the archives. From the directory containing
`SHA256SUMS`, run `sha256sum --check --ignore-missing SHA256SUMS` on Linux or WSL.
Check that each ZIP you selected appears with `OK`. In PowerShell, compare
`(Get-FileHash .\osint-forge-skills-1.3.0.zip -Algorithm SHA256).Hash` with
the entry for that filename. A matching digest checks file integrity. It
cannot establish who published the file.

GitHub's automatic source archives contain the repository at the tag.
The `release-v1.3.0` tag predates the package version update and still
declares `0.3.0`. Use a checkout whose `VERSION` reads `1.3.0` to rebuild
the named packages.

## Build packages from source

At the repository root on Linux/WSL:

```bash
python3 scripts/package.py
python3 scripts/package.py --check
```

On Windows/PowerShell, use `py -3` in place of `python3`. The build writes
the complete ZIP and `SHA256SUMS` to `dist/` and the individual ZIPs to
`dist/skills/`. Run `sha256sum --check SHA256SUMS` from `dist/` to verify all
17 files in that layout. If `dist/` contains a previous version, move it
aside before rebuilding.
The build also synchronizes the generated resources in `skills/` from `shared/`.
Distribution ZIPs use Deflate with fixed member order and timestamps. Exact
byte-for-byte rebuild checks apply to the same Python/compression toolchain.
Private case exports retain their separate uncompressed archive contract.
The second command verifies both the checked-in skill resources and `dist/`
without changing files. Maintain shared resources in `shared/`, then regenerate;
do not edit the generated copies inside skills by hand.

To synchronize or check only the skill folders, without building archives:

```bash
python3 scripts/package.py --sync-skills
python3 scripts/package.py --sync-skills --check
```

An extracted full distribution is already built. Follow the client sections
below from its root; it does not contain the source build script.

## Direct installation with the Skills CLI

The third-party [Skills CLI](https://github.com/vercel-labs/skills) can install
these complete folders. Node/npm is needed only if you choose this installer;
the Python helpers remain standard-library-only and offline.

Run from your target workspace, using the absolute path to your local checkout:

```bash
DISABLE_TELEMETRY=1 npx skills@1.7.2 add "/absolute/path/to/osint-forge-skills" --skill of-case-start --agent codex --copy
```

Choose project scope and a single installation route. `--copy` retains all
runtime files inside the skill; replace `codex` with your intended agent.
For PowerShell, set `$env:DISABLE_TELEMETRY = "1"` before invoking `npx`.
Downloading the CLI through npm uses the network. Its telemetry is independently
controlled by the installer; the examples disable it. No provider is installed.

Once the complete folders are committed and pushed, the same source argument
can be replaced with `OSINT-Forge-Community/osint-forge-skills`. That GitHub
installation requires network access. Local CLI installation is recorded
separately from remote installation, directory indexing and actual model use in
[the compatibility ledger](compatibility.json).

You can also copy one complete folder from `skills/` into the destination below
without Node/npm. Stop if a same-name skill already exists. Skills CLI and manual
copies do not create receipts for this repository's installer; use the selected
installer's own removal procedure.

Use [`doctor`](cli.md#identify-the-runtime-and-an-installation) to identify the
running runtime. With an explicit receipt and installation root, it can compare
the existing installer hashes and count changed or missing files without
installing, updating or removing anything. A manual copy without a receipt is
reported explicitly; byte fingerprints never establish publisher authenticity.

## Native Claude Code plugin

From the built repository or an extracted full distribution:

```text
claude plugin marketplace add .
claude plugin install osint-forge-skills@osint-forge --scope local
claude plugin validate dist/plugins/osint-forge-skills
```

For an extracted full distribution the plugin path is `plugins/osint-forge-skills`.
Restart the session if needed and use `/osint-forge-skills:of-case-start`.
The local scope targets the current project; choose user scope deliberately if
you want all projects. The catalogue resolves paths from its repository root.

## Native Codex plugin

```text
codex plugin marketplace add .
codex plugin add osint-forge-skills@osint-forge
```

Codex CLI 0.162.1 exposes these commands locally. Plugin capabilities and UI
can differ on other versions; use `codex plugin --help` and consult its official
documentation. No config file is edited by our scripts. Registration/installation
changes client settings and is an operator action. Keep a versioned local copy.

## Standalone skills: all four clients

From the source repository, use an existing explicit target. Default scope is project:

```text
python scripts/install.py install --client opencode --target /path/to/workspace --dry-run
python scripts/install.py install --client opencode --target /path/to/workspace
```

| Client | Project-relative destination | User-relative destination |
| --- | --- | --- |
| Claude | `.claude/skills` | `.claude/skills` |
| Codex | `.agents/skills` | `.agents/skills` |
| OpenCode | `.opencode/skills` | `.config/opencode/skills` |
| Gemini | `.gemini/skills` | `.gemini/skills` |

**From an extracted archive:** the source installer is not included. Copy the
selected complete skill folder from `plugins/osint-forge-skills/skills/` (or
from a standalone ZIP) into the project-relative destination in the table.
Create the destination parent if needed and stop if a same-name skill already
exists; never merge or overwrite an existing installation. Retain all files
inside the skill folder. Gemini's native command below is another option.
Manual copies do not create installer receipts; the receipt-based uninstall
command applies only to installations made with `scripts/install.py`.

For `--scope user`, `--target` must explicitly name your actual user home.
The installer never changes environment variables, auth, network permissions
or global model settings. Native plugins and standalone copies are alternatives;
do not install both for the same client/scope.

Select individual skills by repeating `--skill NAME`. Every installed skill
contains its own runtime and case contract. The tool validates all collisions
before copying and records exact installed-file hashes in a local receipt.

The source installer selects only the requested skill files. It does not build
ZIP archives. Repeating `install` can add another skill to an existing receipt
and leaves unchanged installed selections intact. Use explicit `update` to
replace a previously installed selection with the current package:

```bash
python3 scripts/install.py install --client codex --target /path/to/workspace --skill of-case-start
python3 scripts/install.py install --client codex --target /path/to/workspace --skill of-geolocation
python3 scripts/install.py update --client codex --target /path/to/workspace --skill of-case-start --dry-run
python3 scripts/install.py update --client codex --target /path/to/workspace --skill of-case-start
```

Updates and removals check the exact hashes in the versioned receipt and retain
the refusal to overwrite modified or unowned files. Old receipt versions remain
supported even when a file was removed from the current source distribution.

Gemini also supports its own native installation:

```text
gemini skills install /absolute/path/dist/plugins/osint-forge-skills/skills/of-case-start --scope workspace
gemini skills list
```

Do not bypass client trust prompts. In OpenCode, discover through its native
skill tool. Compatibility is demonstrated only by the checks actually recorded
in `compatibility.json`; packaging support alone is not a real model trial.

## Remove a standalone installation

```text
python scripts/install.py uninstall --client opencode --target /path/to/workspace --dry-run
python scripts/install.py uninstall --client opencode --target /path/to/workspace
```

All recorded files must be unchanged. A modification blocks the entire removal
so the operator can preserve it. Unrecorded additional files are left intact.
The receipt assumes an operator-controlled target; it is not an authenticated
ownership record against a malicious local user.

Repeat `--skill NAME` to remove only selected installed skills. Other receipt
entries and unrelated user files remain present. A process lock prevents two
installer operations from modifying one client/scope simultaneously.

Interrupted transactions remain visible. Preserve the target and preview
recovery before continuing:

```bash
python3 scripts/install.py recover --client codex --target /path/to/workspace --dry-run
python3 scripts/install.py recover --client codex --target /path/to/workspace
```

Recovery checks its journal and owned bytes before rollback or cleanup. It
refuses conflicting or unknown staging content and does not remove operator files.

For native installations use the client's own uninstall command. This project
does not alter existing plugin registrations during build or testing.

## Official references, checked 2026-10-13

- [Claude plugins](https://code.claude.com/docs/en/plugins)
- [Claude marketplaces](https://code.claude.com/docs/en/plugin-marketplaces)
- [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins)
- [Codex local skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenCode skills](https://opencode.ai/docs/skills/)
- [Gemini skills](https://geminicli.com/docs/cli/skills/)
- [Agent Skills format](https://agentskills.io/specification)

## Optional MCP interface

After installing a complete skill, you can explicitly configure a compatible
host to launch its helper with `mcp`. See [local MCP setup](mcp.md) for paths,
available tools and data boundaries. Skill installation does not enable it.
