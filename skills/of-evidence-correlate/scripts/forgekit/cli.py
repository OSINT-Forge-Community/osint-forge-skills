from __future__ import annotations

import argparse
import json
from pathlib import Path
import platform
import sys

from . import SCHEMA_VERSION, VERSION
from .analysis import browser, save_analysis, timeline, timeline_csv, triage
from .public_imports import bodacc_history, transcript, wayback_index
from .casefiles import (add_claim, add_evidence, add_many, evidence_bytes, initialize,
                        load_case, provenance, verify)
from .reporting import (export_case, prepare_share, render_report, restore_case,
                        upgrade_case, verify_export)
from .review import append_review, intake_manifest
from .exchange import capture, compare_text, graph, graphml, import_events, timesketch_csv
from .viewer import render_html
from .safeio import (ForgeError, MAX_FILE, MAX_JSON, MAX_RECORDS, MAX_TOTAL,
                     atomic_write, digest, json_bytes, read_bytes, read_json, require, safe_path)
from .timestamps import timestamp
from .tooling import TOOLS, inventory, run_tool

from .planning import GOALS, ROUTES, PHASES, INPUTS, MEDIA_GOALS, plan as build_plan
from .assurance import case_status, check_citations, prepare_citation
from .sources import source_cards
from .agents import agent_events
from .research import PIVOTS, QUERY_KINDS, pivots, query_templates
from .dorking import FILETYPES, dorks
from .queue import review_queue


class ArgumentDiagnostic(ForgeError):
    def __init__(self, details):
        super().__init__("INVALID_ARGUMENTS")
        self.details = details


class Parser(argparse.ArgumentParser):
    def fail(self, reason, action=None, expected=None, arguments=None):
        names = (action.option_strings[:1] or [action.dest]) if action is not None else arguments or []
        raise ArgumentDiagnostic({"reason": reason, "arguments": names,
                                  "expected": expected, "help": self.prog + " --help"})

    def _get_value(self, action, arg_string):
        try:
            return super()._get_value(action, arg_string)
        except argparse.ArgumentError:
            self.fail("invalid_value", action, "integer" if action.type is int else "a valid value")

    def _check_value(self, action, value):
        if action.choices is not None and value not in action.choices:
            self.fail("invalid_choice", action, list(action.choices)[:50])

    def _match_argument(self, action, arg_strings_pattern):
        try:
            return super()._match_argument(action, arg_strings_pattern)
        except argparse.ArgumentError:
            self.fail("missing_value", action, "the required number of values")

    def parse_known_args(self, args=None, namespace=None):
        parsed, remaining = super().parse_known_args(args, namespace)
        self._selected_command = getattr(parsed, "command", None)
        return parsed, remaining

    def error(self, message):
        if message.startswith("the following arguments are required:"):
            names = [action.option_strings[0] if action.option_strings else action.dest
                     for action in self._actions if action.required
                     and ("/".join(action.option_strings) if action.option_strings else action.dest) in message]
            self.fail("missing_required", expected="required arguments", arguments=names)
        for action in self._actions:
            if isinstance(action, argparse._SubParsersAction) and getattr(self, "_selected_command", None) in action.choices:
                child = action.choices[self._selected_command]
                child.fail("unrecognized_arguments", expected="only listed options",
                           arguments=[option for item in child._actions for option in item.option_strings][:50])
        self.fail("unrecognized_arguments" if message.startswith("unrecognized arguments:") else "invalid_arguments",
                  expected="use the command help",
                  arguments=[option for action in self._actions for option in action.option_strings][:50])


def parser() -> argparse.ArgumentParser:
    root = Parser(prog="forge", description="Offline evidence utilities. Originals are never executed.")
    root.add_argument("--version", action="version", version=VERSION)
    commands = root.add_subparsers(dest="command", required=True, parser_class=Parser)
    start = commands.add_parser("init", help="Create a new private case directory")
    start.add_argument("--case", required=True)
    start.add_argument("--title", required=True)
    start.add_argument("--scope", required=True)
    add = commands.add_parser("add", help="Copy one explicitly selected evidence file")
    add.add_argument("--case", required=True)
    add.add_argument("--source", required=True)
    add.add_argument("--url", help="HTTPS provenance URL without credentials, query or fragment")
    add.add_argument("--origin-group", help="Analyst label; not an independence assertion")
    batch = commands.add_parser("add-many", help="Copy explicitly selected files under one case lock")
    batch.add_argument("--case", required=True)
    batch.add_argument("--source", action="append", required=True)
    batch.add_argument("--url", help="Shared HTTPS provenance URL without credentials, query or fragment")
    batch.add_argument("--origin-group", help="Shared analyst origin label")
    claim = commands.add_parser("claim", help="Record an analyst claim with evidence references")
    claim.add_argument("--case", required=True)
    claim.add_argument("--text", required=True)
    claim.add_argument("--support", action="append", default=[])
    claim.add_argument("--contradict", action="append", default=[])
    claim.add_argument("--state", choices=("observed", "inferred", "unconfirmed"), required=True)
    claim.add_argument("--confidence", choices=("low", "medium", "high"), default="low")
    claim.add_argument("--rationale", required=True)
    claim.add_argument("--citations", help="Selected JSON array of evidence locators")
    claim.add_argument("--supersedes", help="Current C identifier replaced by this new claim")
    claim.add_argument("--depends-on", action="append", default=None, help="Earlier C identifier used as a premise")
    claim.add_argument("--time-context", help="Selected JSON object of source and validity dates")
    intake = commands.add_parser("intake", help="Import an explicit per-file provenance manifest")
    intake.add_argument("--case", required=True)
    intake.add_argument("--manifest", required=True)
    review = commands.add_parser("record", help="Append an evidence-linked review, hypothesis, test or origin record")
    review.add_argument("--case", required=True)
    review.add_argument("--input", required=True)
    upgrade = commands.add_parser("upgrade", help="Create a verified copy using the current case schema")
    upgrade.add_argument("--case", required=True)
    upgrade.add_argument("--out", required=True)
    plan = commands.add_parser("plan", help="Suggest a bounded workflow without running it")
    plan.add_argument("--kind", choices=tuple(ROUTES), action="append")
    plan.add_argument("--question", help="Scope question with optional French or English objective cues")
    plan.add_argument("--goal", choices=tuple(GOALS), help="Choose an objective directly, without a material kind")
    plan.add_argument("--media-goal", choices=MEDIA_GOALS, help="Choose metadata, scene geolocation or timed subtitles")
    plan.add_argument("--request", help="Selected JSON question, kinds, declared capabilities and budget")
    plan.add_argument("--case", help="Optional case whose review state should inform the plan")
    plan.add_argument("--max-steps", type=int)
    plan.add_argument("--resume-from", choices=tuple(PHASES))
    plan.add_argument("--completed-step", action="append")
    plan.add_argument("--available-input", choices=tuple(INPUTS), action="append")
    plan.add_argument("--stop-reason", choices=("question_answered", "scope_exhausted", "operator_stopped"))
    plan.add_argument("--specialize", action="store_true")
    sources = commands.add_parser("sources", help="Filter static dated source cards without network access")
    sources.add_argument("--category", choices=("organization", "domain", "archive", "imagery"))
    sources.add_argument("--jurisdiction")
    sources.add_argument("--applicable-to")
    pivot = commands.add_parser("pivots", help="Read advisory follow-up checks without collection")
    pivot.add_argument("--kind", choices=tuple(PIVOTS))
    queries = commands.add_parser("queries", help="Prepare search queries offline without submitting them")
    queries.add_argument("--kind", choices=QUERY_KINDS, required=True)
    queries.add_argument("--value", required=True)
    queries.add_argument("--site")
    dork = commands.add_parser("dorks", help="Compose a Google query and URL offline for host web tools")
    dork.add_argument("--phrase", required=True)
    dork.add_argument("--site", help="DNS domain, without a scheme or path")
    dork.add_argument("--filetype", choices=FILETYPES)
    dork.add_argument("--exclude", action="append", help="Exclude a phrase; repeat up to five times")
    dork.add_argument("--after", help="Google date filter in YYYY-MM-DD format")
    dork.add_argument("--before", help="Google date filter in YYYY-MM-DD format")
    mcp = commands.add_parser("mcp", help="Serve optional read-only MCP tools over local stdio")
    mcp.add_argument("--case", help="Expose count-only verification and review summaries for this selected case")
    queue = commands.add_parser("review-queue", help="Prioritize recorded review gaps without changing the case")
    queue.add_argument("--case", required=True)
    queue.add_argument("--limit", type=int, default=20, help="Maximum tasks returned, 1-100; counts cover all tasks")
    for name in ("review-status", "check-citations"):
        child = commands.add_parser(name)
        child.add_argument("--case", required=True)
    citation = commands.add_parser("prepare-citation", help="Prepare an exact excerpt for analyst review before recording a claim")
    citation.add_argument("--case", required=True)
    citation.add_argument("--evidence", required=True)
    citation.add_argument("--kind", choices=("line", "record", "page", "time_ms"), required=True)
    citation.add_argument("--start", type=int, required=True)
    citation.add_argument("--end", type=int, required=True)
    citation.add_argument("--analysis", help="Case-relative qualified analysis path")
    citation.add_argument("--format", choices=("text", "csv", "json", "jsonl"))
    citation.add_argument("--field", help="Exact top-level record field to quote, such as notice or cdx")
    citation.add_argument("--out", help="Save the claim-ready citation array to a new file inside CASE/analysis")
    agent = commands.add_parser("agent-events", help="Interpret a supplied normalized agent export offline")
    agent.add_argument("--case", required=True)
    agent.add_argument("--evidence", required=True)
    agent.add_argument("--format", choices=("json", "jsonl", "codex-exec-jsonl"), required=True)
    agent.add_argument("--exporter-version")
    agent.add_argument("--out", required=True)
    for name, help_text in (("wayback-index", "Select captures from a supplied CDX JSON index offline"),
                            ("bodacc-history", "Read supplied BODACC JSON notices for one SIREN offline"),
                            ("transcript", "Read supplied SRT or WebVTT cues without media acquisition")):
        child = commands.add_parser(name, help=help_text)
        child.add_argument("--case", required=True)
        child.add_argument("--evidence", required=True)
        child.add_argument("--out", required=True, help="A new file inside CASE/analysis")
        if name == "wayback-index":
            child.add_argument("--url", required=True, help="Exact original URL to select from the index")
            child.add_argument("--after", help="Inclusive capture date YYYY-MM-DD")
            child.add_argument("--before", help="Inclusive capture date YYYY-MM-DD")
        elif name == "bodacc-history":
            child.add_argument("--siren", required=True)
            child.add_argument("--event-date-field", help="Explicit top-level YYYY-MM-DD field, separate from dateparution")
        else:
            child.add_argument("--format", choices=("srt", "vtt"), required=True)
            child.add_argument("--method", choices=("unknown", "manual", "automatic"), default="unknown")
            child.add_argument("--translation", choices=("unknown", "original", "translated"), default="unknown")
            child.add_argument("--language", help="Analyst-declared language, not automatically detected")
    imported = commands.add_parser("import-events", help="Map two columns of a supplied forensic CSV")
    imported.add_argument("--case", required=True)
    imported.add_argument("--evidence", required=True)
    imported.add_argument("--time-field", required=True)
    imported.add_argument("--event-field", required=True)
    imported.add_argument("--out", required=True)
    captured = commands.add_parser("capture", help="Extract inert text from supplied HTML or MHTML")
    captured.add_argument("--case", required=True)
    captured.add_argument("--evidence", required=True)
    captured.add_argument("--format", choices=("html", "mhtml"), required=True)
    captured.add_argument("--out", required=True)
    compare = commands.add_parser("compare", help="Compare two selected UTF-8 text versions")
    compare.add_argument("--case", required=True)
    compare.add_argument("--left")
    compare.add_argument("--right")
    compare.add_argument("--left-analysis")
    compare.add_argument("--right-analysis")
    compare.add_argument("--left-sha256")
    compare.add_argument("--right-sha256")
    compare.add_argument("--out", required=True)
    for name in ("compare-records", "record-impact", "hypothesis-matrix", "source-impact", "review-package",
                 "review-preview", "similar-texts", "organization-candidates", "exploration-report"):
        child = commands.add_parser(name, help="Bounded offline exploration; no automatic case changes")
        child.add_argument("--case", required=True)
        child.add_argument("--out", required=True)
        if name in ("compare-records", "record-impact"):
            child.add_argument("--left", required=True)
            child.add_argument("--right", required=True)
            child.add_argument("--key", required=True)
            if name == "compare-records":
                child.add_argument("--column", action="append")
            else:
                child.description = "Review claims citing the left CSV against the right CSV by stable key."
                child.add_argument("--identity-field", action="append", default=[],
                                   help="Flag changes to this identity field even if the quoted cell is unchanged (repeat up to 8 times)")
        elif name == "source-impact":
            child.add_argument("--exclude", action="append", required=True)
        elif name == "review-package":
            child.add_argument("--author", required=True)
            child.add_argument("--comments", required=True, help="Selected JSON list of target/comment objects")
        elif name == "review-preview":
            child.add_argument("--input", required=True, help="Selected portable review JSON file")
        elif name == "similar-texts":
            child.add_argument("--evidence", action="append", default=[])
            child.add_argument("--analysis", action="append", default=[], help="Case-relative path=SHA256")
            child.add_argument("--threshold", type=float, default=0.5)
        elif name == "organization-candidates":
            child.add_argument("--entity", action="append", required=True)
            child.add_argument("--offset", type=int, default=0, help="Start of the next page of up to 100 pairs")
        elif name == "exploration-report":
            child.add_argument("--analysis", action="append", required=True, help="Case-relative path=SHA256")
            child.add_argument("--lang", choices=("en", "fr"), default="en")
    network = commands.add_parser("graph", help="Export evidence and analyst relations")
    network.add_argument("--case", required=True)
    network.add_argument("--format", choices=("json", "graphml"), default="json")
    network.add_argument("--out", required=True)
    events = commands.add_parser("export-events", help="Export normalized times as Timesketch CSV")
    events.add_argument("--case", required=True)
    events.add_argument("--input", required=True, help="Case-relative analysis path")
    events.add_argument("--out", required=True)
    for name in ("verify", "provenance"):
        child = commands.add_parser(name)
        child.add_argument("--case", required=True)
    for name in ("triage", "timeline", "browser"):
        child = commands.add_parser(name)
        child.add_argument("--case", required=True)
        child.add_argument("--evidence", required=True)
        child.add_argument("--out", required=True, help="A new file inside CASE/analysis")
        if name == "timeline":
            child.add_argument("--format", choices=("json", "jsonl", "csv"), default="json")
            child.add_argument("--csv", help="Optional new CSV file inside CASE/analysis")
    report = commands.add_parser("report")
    baseline = commands.add_parser("review-baseline", help="Save a private checkpoint of the current registered records")
    baseline.add_argument("--case", required=True)
    baseline.add_argument("--out", required=True, help="New file directly under CASE/analysis/")
    report.add_argument("--case", required=True)
    report.add_argument("--baseline", help="HTML review checkpoint analysis/FILE=SHA256")
    report.add_argument("--regions", help="HTML region notes analysis/FILE=SHA256")
    report.add_argument("--compare", nargs=2, metavar=("LEFT", "RIGHT"),
                        help="HTML text changes between two evidence IDs or analysis/FILE=SHA256 selectors")
    report.add_argument("--lang", choices=("en", "fr"), default="en")
    report.add_argument("--format", choices=("md", "html"), default="md")
    report.add_argument("--input", action="append", default=[], help="Selected case-relative event analysis for HTML")
    report.add_argument("--replace", action="store_true", help="Replace only the fixed generated report")
    share = commands.add_parser("prepare-share")
    share.add_argument("--input", required=True)
    share.add_argument("--out", required=True)
    export = commands.add_parser("export")
    export.add_argument("--case", required=True)
    export.add_argument("--out", required=True)
    export.add_argument("--mode", choices=("private", "public"), required=True)
    export.add_argument("--view")
    export.add_argument("--approved-sha256")
    checker = commands.add_parser("verify-export")
    checker.add_argument("--archive", required=True)
    restore = commands.add_parser("restore")
    restore.add_argument("--archive", required=True)
    restore.add_argument("--case", required=True)
    correlate = commands.add_parser("correlate")
    correlate.add_argument("--case", required=True)
    correlate.add_argument("--input", action="append", required=True)
    correlate.add_argument("--out", required=True)
    doctor = commands.add_parser("doctor", help="Report local runtime capabilities without collecting evidence")
    doctor.add_argument("--receipt", help="Explicit standalone installation receipt to verify read-only")
    doctor.add_argument("--installation-root", help="Explicit project or user root associated with the selected receipt")
    commands.add_parser("tools", help="Find optional local tools without executing or installing them")
    external = commands.add_parser("tool-run", help="Run an explicitly selected local tool on an evidence copy")
    external.add_argument("--case", required=True)
    external.add_argument("--evidence", required=True)
    external.add_argument("--tool", required=True, choices=tuple(TOOLS))
    external.add_argument("--executable", required=True, help="Approved absolute executable path")
    external.add_argument("--out", required=True, help="A new JSON file inside CASE/analysis")
    external.add_argument("--first-page", type=int, default=1)
    external.add_argument("--last-page", type=int, default=1)
    external.add_argument("--language", default="eng", help="Installed OCR language, for example eng or fra+eng")
    external.add_argument("--reuse", help="Explicit previous case-relative analysis; verify before reusing")
    return root


def correlate(case: str, paths: list[str]) -> dict:
    verify(case)
    root, _, evidence, _ = load_case(case)
    indexed = {row["id"]: row for row in evidence}
    require(2 <= len(paths) <= 20 and len(set(paths)) == len(paths), "INVALID_CORRELATION_INPUTS")
    candidates = {}
    count = 0
    skipped_urls = 0
    for index, value in enumerate(paths):
        path = safe_path(value)
        require(path.is_relative_to(root / "analysis"), "ANALYSIS_INPUT_REQUIRED")
        data = read_json(path)
        require(isinstance(data, dict) and isinstance(data.get("input"), dict),
                "ANALYSIS_PROVENANCE_MISSING")
        source = data["input"]
        require(source.get("evidence_id") in indexed
                and source.get("sha256") == indexed[source["evidence_id"]]["sha256"],
                "ANALYSIS_PROVENANCE_MISMATCH")
        events = data.get("events")
        require(isinstance(events, list), "EVENT_ANALYSIS_REQUIRED")
        for event in events:
            require(isinstance(event, dict) and event.get("evidence_id") == source["evidence_id"],
                    "INVALID_EVENT_REFERENCE")
            count += 1
            require(count <= MAX_RECORDS, "TOO_MANY_EVENTS")
            url = event.get("url") if event.get("url_exact") is True else None
            skipped_urls += int(bool(event.get("url")) and url is None)
            moment = timestamp(event.get("utc"))["utc"]
            for kind, key in (("same_utc", moment), ("same_url", url)):
                if isinstance(key, str) and key:
                    candidates.setdefault((kind, key), []).append({"input_index": index,
                        "evidence_id": source["evidence_id"], "record_index": event.get("record_index")})
    groups = [{"basis": kind, "value": key, "records": records,
               "interpretation": "candidate_link_requires_analyst_review"}
              for (kind, key), records in sorted(candidates.items())
              if len({row["input_index"] for row in records}) > 1]
    return {"candidate_links": groups, "candidate_count": len(groups),
            "skipped_unverified_url_count": skipped_urls,
            "limitations": ["A shared timestamp or URL does not establish identity, causation or independence.",
                            "Regenerate legacy browser analyses to correlate exact URLs.",
                            "Derived metadata can be edited; reproduce the analyses before relying on them."]}


def dispatch(args) -> dict:
    command = args.command
    from . import exploration
    exploration_commands = {"compare-records", "record-impact", "hypothesis-matrix", "source-impact", "review-package",
                            "review-preview", "similar-texts", "organization-candidates", "exploration-report"}
    if command in exploration_commands:
        def analysis_selector(value):
            name, separator, checksum = value.rpartition("=")
            require(bool(separator) and bool(name), "INVALID_ANALYSIS_SELECTOR")
            return name, checksum
        if command == "exploration-report":
            from .explorer_view import render_exploration
            root, info, _, _ = load_case(args.case)
            destination = safe_path(args.out, exists=False)
            require(destination.parent == root / "reports", "REPORT_OUTPUT_REQUIRED")
            values = exploration.selected_results(args.case, [analysis_selector(v) for v in args.analysis])
            data = render_exploration(values, info["title"], args.lang)
            atomic_write(destination, data)
            return {"status": "written", "sha256": digest(data), "language": args.lang}
        if command == "compare-records":
            value = exploration.compare_records(args.case, args.left, args.right, args.key, args.column)
        elif command == "record-impact":
            value = exploration.record_impact(args.case, args.left, args.right, args.key, args.identity_field)
        elif command == "hypothesis-matrix":
            value = exploration.hypothesis_matrix(args.case)
        elif command == "source-impact":
            value = exploration.source_impact(args.case, args.exclude)
        elif command == "review-package":
            value = exploration.review_package(args.case, args.author, exploration.strict_json(read_bytes(args.comments, MAX_JSON)))
        elif command == "review-preview":
            value = exploration.review_preview(args.case, exploration.strict_json(read_bytes(args.input, MAX_JSON)))
        elif command == "organization-candidates":
            value = exploration.organization_candidates(args.case, args.entity, args.offset)
        else:
            selectors = [{"evidence_id": e} for e in args.evidence]
            selectors.extend({"analysis": n, "sha256": h} for n,h in map(analysis_selector, args.analysis))
            value = exploration.similar_texts(args.case, selectors, args.threshold)
        return save_analysis(args.case, args.out, value)
    if command == "tools":
        return inventory()
    if command == "tool-run":
        require(args.tool == "pdftotext" or (args.first_page == 1 and args.last_page == 1),
                "INVALID_ARGUMENTS")
        require(args.tool == "tesseract" or args.language == "eng", "INVALID_ARGUMENTS")
        return run_tool(args.case, args.evidence, args.tool, args.executable, args.out,
                        first_page=args.first_page, last_page=args.last_page, language=args.language,
                        reuse=args.reuse)
    if command == "plan":
        request = read_json(args.request) if args.request else {}
        require(isinstance(request, dict), "INVALID_PLAN_REQUEST")
        for key, value in (("question", args.question), ("goal", args.goal),
                           ("max_steps", args.max_steps), ("media_goal", args.media_goal), ("resume_from", args.resume_from),
                           ("completed_steps", args.completed_step), ("available_inputs", args.available_input),
                           ("stop_reason", args.stop_reason)):
            if value is not None:
                request[key] = value
        if args.specialize:
            request["specialize"] = True
        return build_plan(args.kind, request or None, args.case)
    if command == "sources":
        return source_cards(args.category, args.jurisdiction, args.applicable_to)
    if command == "pivots":
        return pivots(args.kind)
    if command == "queries":
        return query_templates(args.kind, args.value, args.site)
    if command == "dorks":
        return dorks(args.phrase, args.site, args.filetype, args.exclude, args.after, args.before)
    if command == "review-status":
        return case_status(args.case)
    if command == "review-queue":
        return review_queue(args.case, args.limit)
    if command == "check-citations":
        return check_citations(args.case)
    if command == "prepare-citation":
        result = prepare_citation(args.case, args.evidence, args.kind, args.start, args.end,
                                  args.analysis, args.format, args.field)
        if args.out:
            root, _, _, _ = load_case(args.case)
            destination = safe_path(args.out, exists=False)
            require(destination.parent == root / "analysis", "ANALYSIS_OUTPUT_REQUIRED")
            atomic_write(destination, json_bytes(result["citations"]))
        return result
    if command == "agent-events":
        return save_analysis(args.case, args.out, agent_events(args.case, args.evidence, args.format, args.exporter_version))
    if command == "intake":
        return intake_manifest(args.case, args.manifest)
    if command == "record":
        return append_review(args.case, read_json(args.input))
    if command == "upgrade":
        return upgrade_case(args.case, args.out)
    if command == "import-events":
        return save_analysis(args.case, args.out, import_events(args.case, args.evidence,
                                                               args.time_field, args.event_field))
    if command in ("wayback-index", "bodacc-history", "transcript"):
        if command == "wayback-index":
            result = wayback_index(args.case, args.evidence, args.url, args.after, args.before)
        elif command == "bodacc-history":
            result = bodacc_history(args.case, args.evidence, args.siren, args.event_date_field)
        else:
            result = transcript(args.case, args.evidence, args.format, args.method, args.translation, args.language)
        saved = save_analysis(args.case, args.out, result)
        return {**saved, "evidence_id": args.evidence, "event_count": result["event_count"]}
    if command == "capture":
        return save_analysis(args.case, args.out, capture(args.case, args.evidence, args.format))
    if command == "compare":
        return save_analysis(args.case, args.out, compare_text(args.case, args.left, args.right,
                             args.left_analysis, args.right_analysis, args.left_sha256, args.right_sha256))
    if command in ("graph", "export-events"):
        root, _, _, _ = load_case(args.case)
        destination = safe_path(args.out, exists=False)
        require(destination.parent == root / "analysis", "ANALYSIS_OUTPUT_REQUIRED")
        if command == "graph":
            if args.format == "json":
                return save_analysis(args.case, destination, graph(args.case))
            data, details = graphml(args.case), {"format": "graphml"}
        else:
            data, details = timesketch_csv(args.case, args.input)
        require(len(data) <= MAX_JSON, "ANALYSIS_OUTPUT_TOO_LARGE")
        atomic_write(destination, data)
        return {"status": "written", "sha256": digest(data), **details}
    if command == "init":
        return initialize(args.case, args.title, args.scope)
    if command == "add":
        return add_evidence(args.case, args.source, source_url=args.url, origin_group=args.origin_group)
    if command == "add-many":
        return add_many(args.case, args.source, source_url=args.url, origin_group=args.origin_group)
    if command == "claim":
        return add_claim(args.case, args.text, args.support, args.contradict,
                         args.state, args.confidence, args.rationale,
                         citations=read_json(args.citations) if args.citations else None,
                         supersedes=args.supersedes, depends_on=args.depends_on,
                         time_context=read_json(args.time_context) if args.time_context else None)
    if command in ("verify", "provenance"):
        return (verify if command == "verify" else provenance)(args.case)
    if command in ("triage", "timeline", "browser"):
        if command == "triage":
            result = triage(args.case, args.evidence)
        elif command == "browser":
            result = browser(args.case, args.evidence)
        else:
            result = timeline(args.case, args.evidence, args.format)
        evidence, _ = evidence_bytes(args.case, args.evidence)
        result["input"] = {"evidence_id": evidence["id"], "sha256": evidence["sha256"]}
        if command == "timeline" and args.csv:
            root, _, _, _ = load_case(args.case)
            destination = safe_path(args.csv, exists=False)
            require(destination.is_relative_to(root / "analysis"), "ANALYSIS_OUTPUT_REQUIRED")
            require(not destination.exists() and destination != safe_path(args.out, exists=False),
                    "OUTPUT_EXISTS")
        saved = save_analysis(args.case, args.out, result)
        if command == "timeline" and args.csv:
            atomic_write(args.csv, timeline_csv(result))
        return {**saved, "evidence_id": args.evidence,
                "event_count": result.get("event_count", 0)}
    if command == "review-baseline":
        from .report_options import review_baseline
        return save_analysis(args.case, args.out, review_baseline(args.case))
    if command == "report":
        root, _, _, _ = load_case(args.case)
        require(args.format == "html" or not (args.input or args.baseline or args.compare or args.regions),
                "INVALID_ARGUMENTS")
        data = (render_html(args.case, args.lang, args.input, baseline=args.baseline, compare=args.compare,
                            regions=args.regions) if args.format == "html"
                else render_report(args.case, args.lang))
        atomic_write(root / "reports" / f"report.{args.lang}.{args.format}", data, replace=args.replace)
        return {"status": "written", "sha256": digest(data), "language": args.lang}
    if command == "prepare-share":
        return prepare_share(args.input, args.out)
    if command == "export":
        return export_case(args.case, args.out, args.mode, args.view, args.approved_sha256)
    if command == "verify-export":
        return verify_export(args.archive)
    if command == "restore":
        return restore_case(args.archive, args.case)
    if command == "correlate":
        return save_analysis(args.case, args.out, correlate(args.case, args.input))
    from .installation import diagnose_installation, runtime_identity
    require(bool(args.receipt) == bool(args.installation_root), "DIAGNOSTIC_TARGET_REQUIRED")
    installation = (diagnose_installation(args.installation_root, args.receipt) if args.receipt
                    else {"status": "receipt_not_selected"})
    return {"version": VERSION, "python": platform.python_version(), "case_schema": SCHEMA_VERSION,
            "runtime": runtime_identity(), "installation": installation,
            "network_calls": False, "optional_packages_required": False,
            "limits": {"file_bytes": MAX_FILE, "case_bytes": MAX_TOTAL,
                       "structured_bytes": MAX_JSON, "records": MAX_RECORDS},
            "formats": ["json", "jsonl", "csv", "chromium_history", "firefox_history",
                        "file_signatures", "email_headers", "png_dimensions",
                        "wayback_cdx_json", "bodacc_json", "srt", "webvtt"],
            "unsupported": ["disk_acquisition", "memory_acquisition", "evtx_binary",
                            "pdf_text", "exif_extraction", "media_authenticity_classification"],
            "host_agent_permissions": "not_controlled_by_these_helpers"}


def main(argv: list[str] | None = None) -> int:
    mcp_mode = (sys.argv[1:] if argv is None else argv)[:1] == ["mcp"]
    try:
        args = parser().parse_args(argv)
        if args.command == "mcp":
            from .mcp import serve
            try:
                return serve(args.case)
            except (ForgeError, OSError, UnicodeError, ValueError, TypeError, OverflowError, RecursionError):
                print("MCP_START_OR_IO_ERROR", file=sys.stderr)
                return 2
        result = dispatch(args)
    except ForgeError as exc:
        if mcp_mode:
            print("MCP_START_OR_IO_ERROR", file=sys.stderr)
            return 2
        print(json.dumps({"status": "error", "code": str(exc),
                          **(exc.details if isinstance(exc, ArgumentDiagnostic) else {})}))
        return 2
    except (OSError, UnicodeError, ValueError, TypeError, OverflowError, RecursionError):
        if mcp_mode:
            print("MCP_START_OR_IO_ERROR", file=sys.stderr)
            return 2
        print(json.dumps({"status": "error", "code": "IO_OR_FORMAT_ERROR"}))
        return 2
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
