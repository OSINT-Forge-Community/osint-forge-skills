from __future__ import annotations

import json
from pathlib import Path
import re
import unicodedata

from .safeio import ForgeError, read_bytes, require

ROUTES = {
    "documents": ["of-document-triage", "of-source-provenance"],
    "media": ["of-media-forensics", "of-geolocation"],
    "domain": ["of-domain-infrastructure", "of-source-provenance"],
    "organization": ["of-organization-research", "of-source-provenance"],
    "versions": ["of-version-compare", "of-source-provenance"],
    "windows-export": ["of-windows-artifacts", "of-log-timeline"],
    "browser": ["of-browser-artifacts", "of-evidence-correlate"],
    "logs": ["of-log-timeline", "of-evidence-correlate"],
    "agent-export": ["of-agent-artifacts", "of-evidence-correlate"],
}
CAPABILITIES = ("local", "search", "fetch", "maps", "image_upload", "exiftool", "pdftotext", "tesseract", "ffprobe")
MEDIA_GOALS = ("metadata", "geolocation", "transcript")
GOALS = {"transcript": "media", "corroboration": "documents", "csv-impact": "versions"}
SKILL_NAMES = frozenset(skill for routes in ROUTES.values() for skill in routes) | {
    "of-case-start", "of-case-export", "of-hypothesis-audit", "of-investigation-report"}
MAX_RESOURCE = 32768
FOCUS = {
    "transcript": (
        "of-media-forensics", "transcript",
        "Record the exact SRT or WebVTT cue, media-relative interval, language and translation status",
        "Check the surrounding cues and qualifications against the proposed claim. Leave audio verification open",
        "Does the subtitle describe a plan or a completed event, and has anyone checked the audio?",
        "Supplied SRT or WebVTT original and its transcription context"),
    "corroboration": (
        "of-source-provenance", "provenance",
        "Trace each article's exact assertion, quotation, attribution and publication date",
        "Group repeated attributions by assertion and separate independent observations from repeated reporting",
        "Which observation supports this exact assertion independently of the shared origin?",
        "Selected articles, exact assertion and any cited primary material available"),
    "csv-impact": (
        "of-version-compare", "record-impact",
        "Check comparable scope, a stable unique key and identity fields for possible key reuse",
        "Review changed cells and dependent claims. Check additions and removals against totals and absence claims",
        "Does this correct an earlier record or document a change at a different effective date?",
        "Two supplied CSV exports, a stable key, scope and effective dates, and claims to reassess"),
}
STEPS = {
    "documents": ("Compare the selected passage with its original and extraction context", "Which exact passage supports the claim?", "Selected pages or text export"),
    "media": ("Choose metadata, geolocation or timed subtitles before comparing", "Which media goal answers the recorded question?", "Selected media or subtitles and a media goal"),
    "domain": ("Compare registry, DNS and certificate roles at their observation dates", "Does a recorded identifier establish the proposed relationship?", "Exact domain and dated DNS/RDAP/certificate captures"),
    "organization": ("Compare legal identifiers, jurisdictions and effective periods", "Can namesakes be distinguished using a registry identifier?", "Selected registry extracts and dated filings"),
    "versions": ("Compare the same passage in both versions and inspect extraction differences", "Is this a content change or an extraction difference?", "Two unchanged versions with derivation context"),
    "windows-export": ("Map source columns and separate artifact observation from execution", "Does this artifact establish execution, or only inventory?", "Selected CSV, parser version, options and clock context"),
    "browser": ("Check copy completeness and correlate only relevant recorded visits", "Is the visit independently linked to the question?", "Coherent supplied SQLite copy and acquisition context"),
    "logs": ("Compare original records while retaining uncertain times", "Could filtering or clock uncertainty explain the apparent sequence?", "Selected structured events and exporter context"),
    "agent-export": ("Separate model text, tool requests, reported results and host observations", "Is the claimed effect corroborated outside the agent narrative?", "Selected normalized event export and any separately supplied host evidence"),
}


PHASES = ("intake", "extract", "compare", "cite", "conclude")
INPUTS = ("selected_originals", "coherent_copy", "derived_text", "dated_captures", "clock_context", "precise_locators")
STOP_REASONS = ("question_answered", "scope_exhausted", "operator_stopped")
PHASE_ACTIONS = {
    "intake": ("Confirm the question, selected originals, provenance and processing limits", "of-case-start", "Selected originals and recorded provenance"),
    "extract": ("Derive only the fields needed for the question and retain the extraction context", None, "Bounded derived observations with source locators"),
    "compare": (None, None, "Comparison including a plausible competing explanation and conflicting observations"),
    "cite": ("Check every proposed excerpt against its registered original or declared derivation", "of-investigation-report", "Checked locators and explicit unresolved citation limits"),
    "conclude": ("State the supported finding, unresolved alternatives and stopping decision", "of-hypothesis-audit", "Evidence-linked finding with limits and the next useful discriminating check"),
}


def method_text(path):
    try:
        return read_bytes(path, MAX_RESOURCE).decode("utf-8")
    except ForgeError as exc:
        if str(exc) not in {"PATH_MISSING", "SYMLINK_REJECTED", "REGULAR_FILE_REQUIRED", "FILE_TOO_LARGE"}:
            raise
    except (OSError, UnicodeError):
        pass
    return ""


def bundled_methods(names=SKILL_NAMES, root=None):
    root = root or Path(__file__).resolve().parents[2]
    if root.name in SKILL_NAMES and root.parent.name == "skills":
        plugin = root.parent.parent
        try:
            identity = json.loads(method_text(plugin / "plugin.json") or "{}")
        except (ValueError, RecursionError):
            identity = None
        if isinstance(identity, dict) and identity.get("name") == "osint-forge-skills":
            root = plugin
    standalone = (root / "SKILL.md").is_file() or not (root / "skills").is_dir()
    methods = {}
    wanted = SKILL_NAMES.intersection(names)
    for name in ([None] if standalone else sorted(wanted)):
        folder = root if standalone else root / "skills" / name
        paths = (folder / "SKILL.md", folder / "references/workflow.md")
        header = method_text(paths[0]).splitlines()
        if not header or header[0] != "---" or "---" not in header[1:20]:
            continue
        declared = [line[6:].strip() for line in header[1:header.index("---", 1)] if line.startswith("name: ")]
        if len(declared) != 1 or declared[0] not in wanted or not standalone and name != declared[0]:
            continue
        if method_text(paths[1]).strip():
            methods[declared[0]] = paths
    return methods


def question_goals(normalized, words):
    matches = []
    if words & {"srt", "vtt", "webvtt", "subtitles", "subtitle", "captions", "timecode", "timecodes"} or (
            re.search(r"\bsous[ -]titres?\b", normalized) or
            "video" in words and words & {"mention", "mentions", "mentionne", "mentionnee", "evoque", "passage", "dit", "say", "says"}):
        matches.append("transcript")
    if words & {"corroborate", "corroboration", "corroborer", "corroborent", "recouper"} or (
            words & {"article", "articles", "sources", "reports", "publications"} and
            words & {"independent", "independently", "independence", "independant", "independante", "independants", "independantes",
                     "independance", "independamment", "origin", "origine", "confirm", "confirment", "reprennent",
                     "corroborated", "corrobore", "recoupent", "attribution"}):
        matches.append("corroboration")
    if "csv" in words and words & {"impact", "affect", "affected", "affects", "correction", "corrected", "corrige",
            "corriges", "revised", "revise", "revisee", "rectifie", "rectificatif", "dependent", "claims", "conclusions",
            "changed", "changes", "modifie", "modifications", "ajouts", "additions", "compare", "comparer"}:
        matches.append("csv-impact")
    return matches


KIND_CUES = {
    "documents": {"document", "documents", "pdf"},
    "media": {"video", "image", "exif", "photo"},
    "domain": {"dns", "rdap", "whois"},
    "organization": {"company", "entreprise", "bodacc", "siren"},
    "versions": {"versions", "wayback", "cdx"},
    "windows-export": {"evtx", "prefetch"},
    "browser": {"browser", "navigateur"},
    "logs": {"logs", "journaux"},
    "agent-export": {"chatgpt", "codex"},
}


def resolve_goal(request, selected, question):
    goal = request.get("goal")
    media = request.get("media_goal")
    require("goal" not in request or isinstance(goal, str) and goal in GOALS, "INVALID_PLAN_GOAL")
    require("media_goal" not in request or isinstance(media, str) and media in MEDIA_GOALS, "INVALID_PLAN_MEDIA_GOAL")
    require(not (goal == "transcript" and media and media != goal), "CONFLICTING_PLAN_GOALS")
    origin = "explicit" if goal or media else None
    if not goal and media == "transcript":
        goal = media
    if not goal and not media and question:
        normalized = "".join(c for c in unicodedata.normalize("NFKD", question.casefold()) if not unicodedata.combining(c))
        words = set(re.findall(r"[a-z0-9]+", normalized))
        matches = [item for item in question_goals(normalized, words) if not selected or GOALS[item] in selected]
        require(len(matches) <= 1, "AMBIGUOUS_PLAN_GOAL")
        if matches:
            goal, origin = matches[0], "question"
        elif not selected:
            candidates = [kind for kind, cues in KIND_CUES.items() if words & cues]
            require(len(candidates) <= 1, "AMBIGUOUS_PLAN_KINDS")
            selected.extend(candidates)
    if goal == "transcript":
        media = goal
    if not selected:
        if goal:
            selected.append(GOALS[goal])
        if media and "media" not in selected:
            selected.append("media")
    require(not goal or GOALS[goal] in selected, "INVALID_PLAN_GOAL")
    require(not media or "media" in selected, "INVALID_PLAN_MEDIA_GOAL")
    require(selected, "PLAN_KIND_OR_GOAL_REQUIRED")
    return goal, media, origin


def plan(kinds=None, request=None, case=None):
    if case is not None:
        from .snapshot import verified_case
        with verified_case(case):
            return _plan(kinds, request, case)
    return _plan(kinds, request, case)


def _plan(kinds=None, request=None, case=None):
    from .assurance import case_status, text
    request = {} if request is None else request
    require(isinstance(request, dict) and set(request) <= {"question", "kinds", "available", "authorized", "max_steps", "deferred_leads",
            "resume_from", "completed_steps", "available_inputs", "stop_reason", "specialize", "media_goal", "goal"}, "INVALID_PLAN_REQUEST")
    raw_selected = kinds if kinds is not None else request.get("kinds", [])
    require(isinstance(raw_selected, (list, tuple)), "INVALID_PLAN_KINDS")
    selected = list(raw_selected)
    require(selected or kinds is None and "kinds" not in request, "INVALID_PLAN_KINDS")
    require(len(selected) <= 4 and all(isinstance(kind, str) and kind in ROUTES for kind in selected)
            and len(set(selected)) == len(selected), "INVALID_PLAN_KINDS")
    require(kinds is None or "kinds" not in request, "AMBIGUOUS_PLAN_INPUT")
    question = request.get("question")
    if question is not None:
        text(question, 4000, "INVALID_PLAN_QUESTION")
    goal, media_goal, origin = resolve_goal(request, selected, question)
    focus = {GOALS[goal]: FOCUS[goal]} if goal else {}
    if media_goal == "transcript":
        focus["media"] = FOCUS["transcript"]
    methods = {kind: ROUTES[kind][0] for kind in selected}
    methods.update({kind: details[0] for kind, details in focus.items()})
    if media_goal == "geolocation":
        methods["media"] = "of-geolocation"
    available, authorized = request.get("available", ["local"]), request.get("authorized", ["local"])
    for values in (available, authorized):
        require(isinstance(values, list) and len(values) <= len(CAPABILITIES)
                and all(isinstance(value, str) and value in CAPABILITIES for value in values)
                and len(set(values)) == len(values), "INVALID_PLAN_CAPABILITIES")
    limit = request.get("max_steps", 4)
    require(type(limit) is int and 1 <= limit <= 20, "INVALID_PLAN_BUDGET")
    deferred = request.get("deferred_leads", [])
    require(isinstance(deferred, list) and len(deferred) <= 20, "INVALID_DEFERRED_LEADS")
    for lead in deferred:
        text(lead, 1000, "INVALID_DEFERRED_LEADS")
    resume = request.get("resume_from", "intake")
    require(isinstance(resume, str) and resume in PHASES, "INVALID_PLAN_PHASE")
    completed = request.get("completed_steps", [])
    identifiers = {kind + ":" + phase for kind in selected for phase in PHASES}
    require(isinstance(completed, list) and len(completed) <= 20
            and all(isinstance(value, str) and value in identifiers for value in completed)
            and len(set(completed)) == len(completed), "INVALID_COMPLETED_STEPS")
    supplied = request.get("available_inputs")
    require(supplied is None or isinstance(supplied, list) and len(supplied) <= len(INPUTS)
            and all(isinstance(value, str) and value in INPUTS for value in supplied)
            and len(set(supplied)) == len(supplied), "INVALID_PLAN_INPUTS")
    stop = request.get("stop_reason")
    require(stop is None or isinstance(stop, str) and stop in STOP_REASONS, "INVALID_PLAN_STOP")
    specialize = request.get("specialize", False)
    require(type(specialize) is bool, "INVALID_PLAN_SPECIALIZATION")
    runnable = [value for value in available if value in authorized]
    candidates = []
    for phase in PHASES[PHASES.index(resume):]:
        for kind in selected:
            identifier = kind + ":" + phase
            if identifier in completed:
                continue
            action, skill, deliverable = PHASE_ACTIONS[phase]
            comparison, discriminant, inputs = STEPS[kind]
            material_skill = methods[kind]
            if kind in focus:
                _, _, extraction, comparison, discriminant, inputs = focus[kind]
                if phase == "extract":
                    action = extraction
            elif kind == "media" and media_goal == "geolocation":
                comparison = "Test the strongest plausible competing scene and viewpoint"
                discriminant = "Which visible feature would distinguish the candidates?"
                inputs = "Selected image and dated independent map or scene captures"
                if phase == "extract":
                    action = "Record visible geographic cues and retain their image locations and uncertainty"
            elif kind == "media" and media_goal == "metadata":
                comparison = "Compare supplied metadata fields with their extraction context and record inconsistencies"
                discriminant = "Which fields are present, missing or inconsistent without establishing authenticity?"
                inputs = "Selected original image and supplied metadata or a separately authorized local extraction"
                if phase == "extract":
                    action = "Inspect supplied metadata fields and retain extraction limits without inferring a location"
            previous = [] if phase == "intake" else [kind + ":" + PHASES[PHASES.index(phase) - 1]]
            needed = ["selected_originals"] if phase == "intake" else ["precise_locators"] if phase == "cite" else []
            if phase == "extract" and kind in ("browser", "windows-export", "logs", "agent-export"):
                needed = ["coherent_copy", "clock_context"]
            if phase == "compare" and kind in ("domain", "organization"):
                needed = ["dated_captures"]
            if phase == "compare" and (kind in ("versions", "media") or kind in focus):
                needed = ["selected_originals"]
                if kind == "media" and media_goal == "geolocation":
                    needed.append("dated_captures")
            missing_inputs = [item for item in needed if supplied is not None and item not in supplied]
            state = "capability_gap" if "local" not in runnable else "input_gap" if missing_inputs else "planned"
            if state == "planned" and kind == "media" and phase == "compare" and media_goal is None:
                state = "objective_gap"
            candidates.append({"id": identifier, "kind": kind, "task_type": "material", "phase": phase, "question": question,
                "action": action or comparison, "discriminating_check": discriminant,
                "required_input": inputs, "required_inputs": needed, "missing_inputs": missing_inputs,
                "prerequisites": previous, "prerequisites_completed": all(item in completed for item in previous),
                "input_status": "operator_check_required" if supplied is None else "declared",
                "required_capabilities": ["local"], "skill": skill or material_skill,
                **({"helper": focus[kind][1]} if kind in focus and phase == ("extract" if kind == "media" else "compare") else {}),
                "deliverable": deliverable, "state": state})
    status = case_status(case) if case else None
    case_gaps = []
    queue = None
    if status:
        if status["needs_review"]:
            case_gaps.append({"kind": "dependency_review", "count": status["needs_review"], "skill": "of-hypothesis-audit"})
        declared = status["coverage"]
        missing = declared["defined_categories"] - declared["completed_categories"]
        if missing:
            case_gaps.append({"kind": "coverage_gap", "count": missing, "skill": "of-hypothesis-audit"})
        if not declared["requirements"]:
            case_gaps.append({"kind": "coverage_undefined", "count": 1, "skill": "of-case-start"})
        from .queue import review_queue
        queue = review_queue(case, min(limit, 20))
        review_steps = []
        for index, task in enumerate(queue["tasks"]):
            phase = "cite" if task["kind"].startswith("citation_") else "intake" if task["kind"] in (
                "evidence_missing", "coverage_undefined") else "compare"
            review_steps.append({"id": "review:" + task["kind"] + ":" + str(index + 1), "kind": None,
                "task_type": "case_review", "review_kind": task["kind"],
                "phase": phase, "question": question, "action": task["next_check"], "skill": task["skill"],
                "deliverable": "Resolved recorded gap or explicit retained limitation", "references": task["references"],
                "required_inputs": [], "required_capabilities": ["local"], "prerequisites": [],
                "prerequisites_completed": True, "prerequisite_status": "completed_as_declared",
                "state": "planned" if "local" in runnable else "capability_gap", "source": "recorded_case_gap"})
        candidates = review_steps + candidates
    steps = [] if stop else candidates[:limit]
    prior = {}
    for index, row in enumerate(steps):
        row["step"] = index + 1
        ready = all(item in completed or prior.get(item) == "planned" for item in row["prerequisites"])
        row["prerequisite_status"] = "completed_as_declared" if row["prerequisites_completed"] else "scheduled_before" if ready else "missing_or_blocked"
        if row["state"] == "planned" and not ready:
            row["state"] = "prerequisite_gap"
        prior[row["id"]] = row["state"]
    chosen = list(dict.fromkeys(row["kind"] for row in steps if row["task_type"] == "material"))
    review_shown = sum(row["task_type"] == "case_review" for row in steps)
    queue_info = ({"total": queue["total"], "shown": review_shown, "omitted": queue["total"] - review_shown}
                  if queue is not None else None)
    hidden_reviews = queue["omitted"] if queue is not None else 0
    tasks = []
    if specialize and not stop:
        for kind in chosen:
            tasks.append({"id": "inspect:" + kind, "role": "material_specialist", "kind": kind,
                          "skill": methods[kind],
                          "access": "read_only", "may_write_case": False,
                          "depends_on": [], "deliverable": "Evidence-linked observations and conflicting explanations"})
        tasks.append({"id": "challenge", "role": "independent_reviewer", "skill": "of-hypothesis-audit",
                      "access": "read_only", "may_write_case": False, "depends_on": [],
                      "deliverable": "Independently test a competing explanation against the selected originals"})
        tasks.append({"id": "integrate", "role": "case_writer", "skill": "of-investigation-report",
                      "access": "operator_controlled", "may_write_case": True,
                      "depends_on": [row["id"] for row in tasks],
                      "deliverable": "Review proposed findings, then append only operator-authorized records"})
    omitted = candidates if stop else candidates[len(steps):]
    routed = selected if case and not stop else chosen
    selected_skills = list(dict.fromkeys(skill for kind in routed for skill in ([methods[kind]] if kind in focus else ROUTES[kind])))
    active = list(dict.fromkeys(row["skill"] for row in steps + tasks))
    later = [] if stop else list(dict.fromkeys(row["skill"] for row in omitted if row["skill"] not in active))
    bundled = bundled_methods(selected_skills + active + later) if active or later or selected_skills else {}
    skill_usage = []
    for skill in dict.fromkeys(selected_skills + [row["skill"] for row in steps]):
        action_ids = [row["id"] for row in steps if row["skill"] == skill]
        skill_usage.append({"skill": skill, "role": "action" if action_ids else "optional_reference",
                            "action_ids": action_ids, "bundled": skill in bundled})
    return {"kind": selected[0] if len(selected) == 1 else None, "candidate_kinds": selected,
            "goal": goal, "goal_source": origin,
            "kind_source": "explicit" if raw_selected else "goal" if origin == "explicit" else "question",
            "missing_skills": [name for name in active if name not in bundled],
            "missing_deferred_skills": [name for name in later if name not in bundled],
            "method_scope": "This bundle only. Check missing methods in the host or use the full plugin before relying on them",
            "media_goal": media_goal, "requires_media_goal": "media" in selected and media_goal is None,
            "question": question, "requires_scope_question": question is None,
            "ambiguity": "Keep all proposed readings; resolve against the recorded question before collection" if len(selected) > 1 else None,
            "start": "of-case-start", "selected_skills": selected_skills, "skill_usage": skill_usage,
            "review": ["of-hypothesis-audit", "of-investigation-report"], "steps": steps,
            "deferred_kinds": [kind for kind in selected if kind not in chosen], "deferred_leads": deferred,
            "deferred_steps": [row["id"] for row in omitted], "completed_steps_as_declared": completed,
            "resume_from": resume, "next_step": omitted[0]["id"] if omitted and not stop and not hidden_reviews else None,
            "action_budget": {"limit": limit, "planned": len(steps), "remaining": len(omitted) + hidden_reviews},
            "state": "stopped" if stop else "complete_as_declared" if not candidates else "planned",
            "stop_reason": stop, "available": available, "authorized_as_declared": authorized,
            "usable_as_declared": runnable, "missing_capabilities": [value for value in authorized if value not in available],
            "unapproved_capabilities": [value for value in available if value not in authorized],
            "case_review": status, "case_gaps": case_gaps, "case_review_queue": queue_info, "specialist_tasks": tasks,
            "specialization": {"advisory_only": True, "spawned": False, "maximum_case_writers": 1,
                "independence": "Separate model tasks are not independent evidence; review source origins separately"},
            "stop_conditions": ["Question answered within scope", "Action budget exhausted",
                "Required capability or evidence absent", "Remaining observations cannot discriminate hypotheses"],
            "loading": "Read only the selected skill and references needed for the current step",
            "executed": False, "network_authorized": False,
            "limits": "Declared inputs, completed steps and capabilities are not verified host state or permission to install, write or transmit data"}
