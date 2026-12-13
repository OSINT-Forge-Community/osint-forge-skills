from __future__ import annotations

import difflib
import re

from .analysis import triage
from .assurance import dependency_status
from .casefiles import load_case
from .exchange import compare_text
from .public_imports import strict_json, transcript_excerpt
from .review import records
from .safeio import MAX_JSON, checkpoint, digest, json_bytes, read_bytes, relative_path, require
from .snapshot import read_operation


def selector(value):
    require(isinstance(value, str), "INVALID_ANALYSIS_SELECTOR")
    name, _, checksum = value.rpartition("=")
    require(name.startswith("analysis/") and name.count("/") == 1
            and re.fullmatch("[a-f0-9]{64}", checksum), "INVALID_ANALYSIS_SELECTOR")
    relative_path(name)
    return name, checksum


def selected_json(root, value):
    name, checksum = selector(value)
    data = read_bytes(root / name, MAX_JSON)
    require(digest(data) == checksum, "ANALYSIS_DIGEST_MISMATCH")
    return strict_json(data)


def marker(info, evidence, claims, ledger):
    return {"baseline_version": 1, "case": digest(json_bytes(info)),
            **{name: {"count": len(rows), "sha256": digest(json_bytes(rows))}
               for name, rows in (("evidence", evidence), ("claims", claims), ("review", ledger))}}


@read_operation
def review_baseline(case):
    root, info, evidence, claims = load_case(case)
    return marker(info, evidence, claims, records(root, info))


def changes_since(root, info, evidence, claims, ledger, selected, statuses):
    baseline = selected_json(root, selected)
    require(isinstance(baseline, dict) and type(baseline.get("baseline_version")) is int,
            "INVALID_REVIEW_BASELINE")
    previous, additions = [], []
    for key, rows in (("evidence", evidence), ("claims", claims), ("review", ledger)):
        point = baseline.get(key)
        require(isinstance(point, dict) and type(point.get("count")) is int
                and 0 <= point["count"] <= len(rows), "INVALID_REVIEW_BASELINE")
        previous.append(rows[:point["count"]])
        additions.append(rows[point["count"]:])
    require(baseline == marker(info, *previous), "REVIEW_BASELINE_MISMATCH")
    old = dependency_status(previous[1], previous[2])
    return {"added": [r["id"] for rows in additions for r in rows if not r.get("supersedes")],
            "revised": [(r["supersedes"], r["id"], r.get("retired", False))
                        for rows in additions for r in rows if r.get("supersedes")],
            "affected": [i for i in old if statuses[i]["status"] == "needs_review"
                         and statuses[i]["reasons"] != old[i]["reasons"]]}


def region_notes(root, evidence, selected, transcripts):
    notes = selected_json(root, selected)
    require(isinstance(notes, list) and 1 <= len(notes) <= 64, "INVALID_REGION")
    by_id = {row["id"]: row for row in evidence}
    dimensions = {}
    required = {"evidence_id", "sha256", "width", "height", "xywh", "note"}
    interval = {"transcript", "start_ms", "end_ms"}
    for row in notes:
        checkpoint()
        require(isinstance(row, dict) and set(row) in (required, required | interval)
                and isinstance(row["evidence_id"], str) and row["evidence_id"] in by_id
                and row["sha256"] == by_id[row["evidence_id"]]["sha256"]
                and isinstance(row["note"], str) and 0 < len(row["note"]) <= 1000
                and isinstance(row["xywh"], list) and len(row["xywh"]) == 4
                and all(type(n) is int and 0 <= n <= 1000000
                        for n in [row["width"], row["height"], *row["xywh"]]), "INVALID_REGION")
        identifier = row["evidence_id"]
        if identifier not in dimensions:
            dimensions[identifier] = triage(root, identifier).get("dimensions")
        x, y, w, h = row["xywh"]
        require(dimensions[identifier] == {"width": row["width"], "height": row["height"]}
                and w and h and x + w <= row["width"] and y + h <= row["height"], "INVALID_REGION")
        if "transcript" in row:
            key = selector(row["transcript"])
            start, end = row["start_ms"], row["end_ms"]
            require(key in transcripts and type(start) is int and type(end) is int
                    and 0 <= start < end <= 10**12, "INVALID_REGION_INTERVAL")
            row["excerpt"] = transcript_excerpt(transcripts[key], start, end)
            require(len(row["excerpt"]) <= 2000, "REGION_EXCERPT_TOO_LONG")
    return notes


def compare_selected(case, pair):
    require(len(pair) == 2, "INVALID_COMPARISON_SELECTOR")
    options = {}
    for side, value in zip(("left", "right"), pair):
        if value.startswith("analysis/"):
            options[side + "_analysis"], options[side + "_sha256"] = selector(value)
        else:
            require(re.fullmatch("E[0-9]{6}", value), "INVALID_COMPARISON_SELECTOR")
            options[side] = value
    return compare_text(case, **options)


def highlighted_changes(value, escape):
    budget = 1000000
    for change in value["changes"]:
        checkpoint()
        a, b = ("\n".join(change[k]) for k in ("removed", "added"))
        cost = len(a) * len(b)
        if a and b and max(len(a), len(b)) <= 1000 and cost <= budget:
            budget -= cost
            left, right = [], []
            tokens = [re.findall(r"\w+|\s+|[^\w\s]", s) for s in (a, b)]
            for op, i, j, k, m in difflib.SequenceMatcher(None, *tokens, autojunk=False).get_opcodes():
                first, second = escape("".join(tokens[0][i:j])), escape("".join(tokens[1][k:m]))
                left.append(f"<del>{first}</del>" if first and op != "equal" else first)
                right.append(f"<ins>{second}</ins>" if second and op != "equal" else second)
            yield change, "".join(left), "".join(right)
        else:
            yield change, (f"<del>{escape(a, MAX_JSON)}</del>" if change["removed"] else ""), (
                f"<ins>{escape(b, MAX_JSON)}</ins>" if change["added"] else "")
