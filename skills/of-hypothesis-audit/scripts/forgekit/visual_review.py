from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
import html
import re

from .report_options import highlighted_changes
from .safeio import MAX_JSON, ForgeError, checkpoint, require, visible


def escaped(value, limit=8000):
    return html.escape(visible(value, limit), quote=True)


def link(identifier, text=None):
    require(isinstance(identifier, str) and re.fullmatch(r"[ECR][0-9]{6}|event-[0-9]+", identifier),
            "INVALID_REPORT_REFERENCE")
    return f'<a href="#row-{identifier}">{escaped(identifier if text is None else text)}</a>'


def refs(ids):
    return ", ".join(link(i) for i in ids) or "—"


def interval(start, end):
    def clock(value):
        seconds, ms = divmod(value, 1000)
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        return (f"{hours:02}:" if hours else "") + f"{minutes:02}:{seconds:02}.{ms:03}"
    return clock(start) + " – " + clock(end)


def event_time(row, tr):
    if row["time_status"] == "media_relative":
        start, end = row.get("start_ms"), row.get("end_ms")
        require(type(start) is int and type(end) is int and 0 <= start < end <= 10**12
                and row.get("utc") is None, "INVALID_EVENT_TIMESTAMP")
        return interval(start, end)
    if row["time_status"] == "date_only":
        date = row.get("publication_date") or row.get("original_timestamp")
        require(isinstance(date, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date)
                and row.get("utc") is None, "INVALID_EVENT_TIMESTAMP")
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError as exc:
            raise ForgeError("INVALID_EVENT_TIMESTAMP") from exc
        if "publication_date" in row:
            return (tr("Published ", "Publication ") + date + tr(" · Event ", " · Acte ")
                    + str(row.get("event_date") or tr("unknown", "inconnu")))
        return date
    return str(row.get("utc") or row.get("original_timestamp") or tr("Time missing", "Heure absente"))


def utc_axis(items, tr):
    if len(items) < 2:
        return ""
    instants = [datetime.fromisoformat(row["utc"]).astimezone(timezone.utc) for _, row in items]
    duration = (instants[-1] - instants[0]).total_seconds()
    if not duration:
        return ""
    bins = defaultdict(list)
    for (index, _), stamp in zip(items, instants):
        x = round((stamp - instants[0]).total_seconds() / duration * 30)
        bins[x].append((index, stamp))
    peak = max(map(len, bins.values()))
    marks = ['<div class="time-axis"><svg width="100%" height="74" role="group" aria-label="'
           + tr("UTC event density, grouped by time. Details below.", "Densité des événements UTC par période. Détails ci-dessous.")
           + '"><line x1="2%" y1="66" x2="98%" y2="66"/>']
    for x, indexes in bins.items():
        height = round(48 * len(indexes) / peak) + 6
        first, stamp = indexes[0]
        label = f'{len(indexes)} · ' + tr("First record", "Première entrée") + f' · {stamp.isoformat()}'
        marks.append(f'<a href="#row-event-{first}" aria-label="{label}"><title>{label}</title>'
                     f'<rect x="{1 + x * 3.2:.1f}%" y="{65-height}" width="2%" height="{height}" rx="2"/></a>')
    scale = " ".join(f'<span>{t.strftime("%Y-%m-%d %H:%M:%S")} UTC</span>' for t in (instants[0], instants[-1]))
    return "".join(marks) + f'</svg></div><div class="scale">{scale}</div>'


def timeline(events, gaps, tr):
    if not events and not gaps:
        return ""
    lanes = {"utc": "UTC", "date_only": tr("Calendar dates", "Dates civiles"),
             "media_relative": tr("Media time", "Temps du média"),
             "unknown": tr("Outside the UTC axis", "Hors de l’axe UTC")}
    types = {"model_text": tr("Model statement", "Déclaration du modèle"),
             "tool_request": tr("Request", "Requête"), "tool_result": tr("Reported result", "Résultat déclaré"),
             "host_observation": tr("Host observation", "Observation de l’hôte")}
    sections = defaultdict(list)
    for index, row in enumerate(events):
        lane = "utc" if row.get("utc") else row["time_status"] if row["time_status"] in ("date_only", "media_relative") else "unknown"
        sections[lane].append((index, row))
    headings = {**lanes, **types}
    output = []
    filters = {}
    for lane, items in sections.items():
        if lane == "date_only":
            items.sort(key=lambda item: item[1].get("publication_date") or item[1]["original_timestamp"])
        elif lane == "media_relative":
            items.sort(key=lambda item: (item[1]["analysis"], item[1]["start_ms"]))
        output.append(f'<div class="track"><h3>{lanes[lane]}</h3>')
        if lane == "utc":
            output.append(utc_axis(items, tr))
        output.append('<ol>')
        filters[lane] = lanes[lane]
        for index, row in items:
            checkpoint()
            event_type = row.get("event_type", "")
            require(isinstance(event_type, str), "INVALID_AGENT_EVENT")
            role = event_type if event_type in types else ""
            labels = []
            if role:
                filters[role] = types[role]
                labels.append(types[role])
            if row.get("call_id"):
                labels.append(escaped(row["call_id"], 200))
            if row.get("source_line") is not None:
                labels.append(tr("Line ", "Ligne ") + escaped(row["source_line"], 20))
            if row.get("request_record_index") is not None:
                labels.append(tr("Request #", "Requête n° ") + escaped(row["request_record_index"], 20))
            if lane == "unknown":
                labels.append(tr("No UTC order", "Ordre UTC inconnu"))
            if lane == "media_relative":
                labels.append(escaped(row["analysis"]))
            reference = row["evidence_id"] + ":" + str(row["record_index"])
            stamp = escaped(event_time(row, tr))
            text = str(row.get("event", row.get("title", "")))
            output.append(f'<li data-lane="{lane}" data-role="{role}"><div><strong>{stamp}</strong> '
                          f'{link("event-" + str(index), reference)}</div><div>'
                          + "".join(f'<span class="badge">{s}</span>' for s in labels)
                          + escaped(text, 220) + ("…" if len(text) > 220 else "") + '</div></li>')
        output.append('</ol></div>')
    options = "".join(f'<option value="{code}">{headings[code]}</option>' for code in filters)
    note = tr("The UTC overview counts all selected events. Track filters apply to the list below.",
              "La vue UTC compte tous les événements datés en UTC. Les filtres de piste s’appliquent à la liste.")
    if any(key in filters for key in types) or gaps:
        note += tr(" Reported actions need independent host evidence.",
                   " Les effets déclarés restent à vérifier sur l’hôte.")
    gap_html = "".join(f'<li>{escaped(path)} · #{escaped(idx, 20)} · {escaped(code, 120)}</li>'
                       for path, idx, code in gaps)
    return (f'<p class="hint">{note}</p><label class="field lane-picker">{tr("Track", "Piste")}'
            f'<select id="lane" data-control disabled><option value="">{tr("All tracks", "Toutes les pistes")}</option>'
            + options + '</select></label>' + ''.join(output)
            + (f'<h3>{tr("Export gaps", "Lacunes de l’export")}</h3><ul>{gap_html}</ul>' if gaps else ''))


def matrix(value, tr, linked=False):
    hypotheses, rows = value["hypotheses"], value["rows"]
    require(isinstance(hypotheses, list) and isinstance(rows, list) and len(hypotheses) <= 50
            and len(rows) <= 100, "INVALID_EXPLORATION_ANALYSIS")
    if not rows and not hypotheses:
        return ""
    labels = {"supports": ("good", tr("Supports", "Appuie")), "contradicts": ("bad", tr("Contradicts", "Contredit")),
              "needs_review": ("warn", tr("Recheck", "À revoir")), "not_recorded": ("", "—"),
              "blocked": ("warn", tr("Blocked", "Bloqué")), "planned": ("", tr("Planned", "Prévu")),
              "undetermined": ("warn", tr("Undetermined", "Indéterminé"))}
    ref = link if linked else escaped
    out = [tr("Only declared links. A dash means no link was recorded.", "Liens déclarés uniquement. Un tiret indique un lien non renseigné.")]
    if hypotheses:
        out.append('<div class="scroll"><table class="matrix"><thead><tr><th scope="col">'
                   + tr("Test and evidence", "Test et pièces") + '</th>')
        for h in hypotheses:
            out.append(f'<th scope="col">{ref(h["id"])}<br>{escaped(h["label"], 300)}</th>')
        out.append('</tr></thead><tbody>')
        for row in rows:
            checkpoint()
            require(isinstance(row["evidence"], list) and len(row["evidence"]) <= 100
                    and isinstance(row["cells"], list) and len(row["cells"]) == len(hypotheses),
                    "INVALID_EXPLORATION_ANALYSIS")
            out.append(f'<tr><th scope="row">{ref(row["test_id"])} · {escaped(row["action"], 4000)}<br>'
                       + ", ".join(ref(i) for i in row["evidence"]) + '</th>')
            for h, cell in zip(hypotheses, row["cells"]):
                require(cell["hypothesis_id"] == h["id"], "INVALID_EXPLORATION_ANALYSIS")
                key = cell["outcome"]
                if key == "undetermined" and cell["test_status"] in ("planned", "blocked"):
                    key = cell["test_status"]
                require(isinstance(key, str) and key in labels, "INVALID_EXPLORATION_ANALYSIS")
                tone, label = labels[key]
                name = escaped(h["label"], 90) if len(hypotheses) <= 5 else escaped(h["id"], 20)
                out.append(f'<td><span class="matrix-label">{name}</span><span class="badge {tone}">{label}</span></td>')
            out.append('</tr>')
        out.append('</tbody></table></div>')
        if not rows:
            out.append(tr("No tests recorded.", "Aucun test enregistré."))
    for test in value.get("off_grid", []):
        out.append('<p class="privacy">' + tr("Review test outside the active matrix", "Test à revoir hors matrice")
                   + f' · {ref(test["test_id"])} · {ref(test["hypothesis"])} → {ref(test["current_hypothesis"])}</p>')
    return "".join(out)


def impact(value, tr):
    def join(ids):
        require(isinstance(ids, list) and len(ids) <= 100, "INVALID_EXPLORATION_ANALYSIS")
        return ", ".join(escaped(i, 20) for i in ids) or "—"
    yield '<p class="privacy">' + tr("Excluded in simulation", "Écartées dans la simulation") + ' · ' + join(value["excluded"]) + '</p>'
    for row in value["impacts"]:
        checkpoint()
        yield f'<article class="entry"><h3>{escaped(row["claim_id"])} · {escaped(row["claim"])}</h3>'
        for key, label in (("excluded_supports", tr("Removed support", "Appuis retirés")),
                           ("excluded_contradictions", tr("Removed objections", "Objections retirées")),
                           ("affected_premises", tr("Affected premises", "Prémisses touchées")),
                           ("remaining_supports", tr("Remaining support", "Appuis restants")),
                           ("remaining_contradictions", tr("Remaining objections", "Objections restantes"))):
            if row[key] or key == "remaining_supports":
                yield f'<p>{label} · {join(row[key])}</p>'
        yield f'<span class="badge">{escaped(row["status"])}</span></article>'
    if not value["impacts"]:
        yield tr("No declared link affected.", "Aucun lien déclaré touché.")


def change_list(delta, tr):
    revised = [link(old) + " → " + link(new) + (tr(" (withdrawn)", " (retiré)") if retired else "")
               for old, new, retired in delta["revised"]]
    return (f'<p>{tr("Added records", "Entrées ajoutées")} · {refs(delta["added"])}</p>'
            f'<p>{tr("Revisions", "Révisions")} · {", ".join(revised) or "—"}</p>'
            f'<p>{tr("New dependency alerts", "Nouvelles alertes de dépendance")} · {refs(delta["affected"])}</p>'
            + '<p class="hint">' + tr("Only registered records are compared. Check analysis files separately.",
                                      "Seules les entrées enregistrées sont comparées. Vérifier les analyses séparément.") + '</p>')


def comparison(value, tr):
    def name(item):
        return link(item["evidence_id"]) + (" · " + escaped(item["analysis"]) if "analysis" in item else "")
    left, right = map(name, value["inputs"])
    out = [f'<p>{left} → {right}</p><p class="hint">' +
           tr("Selected order. Line endings and BOM ignored. Highlights show text edits only.",
              "Ordre choisi. Fins de ligne et BOM ignorés. Le surlignage indique les changements de texte.") + '</p>']
    if not value["changes"]:
        out.append(tr("No changed lines.", "Aucune ligne modifiée."))
    for number, (row, a, b) in enumerate(highlighted_changes(value, escaped), 1):
        out.append(f'<div class="versions" id="edit-{number}">')
        for label, key, text in ((tr("Left", "Gauche"), "left_lines", a), (tr("Right", "Droite"), "right_lines", b)):
            start, end = row[key]
            where = f"{start}–{end}" if start <= end else "—"
            out.append(f'<div><strong>{label} · {where}</strong><p>{text}</p></div>')
        out.append('</div>')
    return "".join(out)


def regions(notes, tr):
    out = ['<p class="hint">' + tr("PNG pixel coordinates from the top left, before rotation. Schematic only. Media links are analyst declarations.",
                                   "Pixels PNG depuis le coin supérieur gauche, avant rotation. Schéma indicatif. Liens au média déclarés par l’analyste.") + '</p>']
    for row in notes:
        width, height = row["width"], row["height"]
        x, y, w, h = row["xywh"]
        label = f'{width} × {height} px · x {x}, y {y} · {w} × {h} px'
        out.append(f'<figure class="zone"><svg viewBox="0 0 {width} {height}" role="img" aria-label="{label}">'
                   f'<rect width="{width}" height="{height}"/><rect class="selection" x="{x}" y="{y}" width="{w}" height="{h}"/>'
                   f'</svg><figcaption>{link(row["evidence_id"])} · {label}<p>{escaped(row["note"])}</p>')
        if "excerpt" in row:
            out.append(f'<p>{escaped(row["transcript"])} · {interval(row["start_ms"], row["end_ms"])}</p>'
                       f'<blockquote>{escaped(row["excerpt"])}</blockquote>')
        out.append('</figcaption></figure>')
    return "".join(out)


def citation_detail(row, item, origins, tr):
    number = item["citation_index"]
    quote = row["citations"][number]
    label = {"line": tr("Line", "Ligne"), "record": tr("Record", "Entrée"),
             "page": "Page", "time_ms": tr("Media", "Média")}[quote["kind"]]
    where = (interval(quote["start"], quote["end"]) if quote["kind"] == "time_ms"
             else f'{quote["start"]}–{quote["end"]}')
    extra = "".join(' · ' + escaped(quote[key]) for key in ("field", "analysis") if key in quote)
    output = [f'<div class="location">{label} {where}{extra}</div>']
    if "quote" in quote:
        output.append(f'<blockquote>{escaped(quote["quote"])}</blockquote>')
    for origin in origins.get((row["id"], number), []):
        role = {"copied": tr("Reused", "Reprise"), "direct_observation": tr("Direct observation", "Observation directe"),
                "unknown": tr("Relationship unknown", "Lien inconnu")}[origin["relationship"]]
        output.append(f'<p>{link(origin["id"])} · {escaped(origin["origin_group"])} · {role} · {escaped(origin["basis"])}</p>')
    return "".join(output)


def group_origins(claims, evidence, origins, tr):
    clusters = defaultdict(set)
    sources = defaultdict(set)
    for (claim, index), entries in origins.items():
        citation = claims[claim]["citations"][index]
        for origin in entries:
            name = origin["origin_group"]
            clusters[name].add((claim, index))
            sources[name].add(citation["evidence_id"])
    parts = []
    for name in sorted(clusters):
        points = clusters[name]
        references = ", ".join(f'<a href="#cite-{i}-{n}">{i} · #{n+1}</a>' for i, n in sorted(points))
        ids = sorted(sources[name])
        warning = tr("Shared attribution", "Attribution commune") if len(ids) > 1 else tr("Attribution", "Attribution")
        parts.append(f'<div class="origin"><span class="badge warn">{warning} · {len(ids)}</span>'
                     f'<h3>{escaped(name)}</h3><p>{refs(ids)}</p><p>{references}</p>'
                     + (f'<button type="button" class="screen-note" data-control disabled data-group="{" ".join(ids)}">'
                        + tr("Simulate removing this group", "Simuler le retrait du groupe") + '</button>' if len(ids) > 1 else '')
                     + '</div>')
    for key, title in (("origin_group", tr("File origin", "Origine déclarée des pièces")),
                       ("sha256", tr("Identical bytes", "Octets identiques"))):
        groups = defaultdict(list)
        for row in evidence:
            if row.get(key):
                groups[row[key]].append(row["id"])
        for name, ids in groups.items():
            if len(ids) > 1:
                parts.append(f'<div class="origin"><h3>{title} · {escaped(name)}</h3><p>{refs(ids)}</p></div>')
    if not parts:
        return ""
    return ('<h3>' + tr("Source origins", "Origine des sources") + '</h3><p class="hint">'
            + tr("Declared groups can expose repeated reporting. Check each attribution and the rest of the file before excluding it.",
                 "Les groupes déclarés signalent des reprises possibles. Vérifier chaque attribution et le reste de la pièce avant de l’écarter.")
            + '</p><div class="origins">' + "".join(parts) + '</div>')


def relationship_view(network, claims, evidence, origins, tr):
    nodes, edges = network["nodes"], network["edges"]
    if not nodes:
        return '<p class="hint">' + tr("No recorded links.", "Aucun lien enregistré.") + '</p>'
    indexed = {c["id"]: c for c in claims}
    names = {node["id"]: node for node in nodes}
    choices, rows, checks = [], [], []
    labels = {"supports": tr("Supports", "Appuie"), "contradicts": tr("Contradicts", "Contredit"),
              "documents": tr("Documents", "Documente"), "premise": tr("Premise", "Prémisse"),
              "supersedes": tr("Replaces", "Remplace")}
    states = {"candidate": tr("Candidate", "Candidat"), "current": tr("Current", "Actuel"),
              "historical": tr("Historical", "Historique"), "retired": tr("Withdrawn", "Retiré"),
              "needs_review": tr("Recheck", "À revoir"), "recorded": tr("Recorded", "Enregistré"),
              "observed": tr("Observed", "Observé"), "analyst_asserted": tr("Analyst declaration", "Déclaration de l’analyste")}
    for node in nodes:
        identifier = node["id"]
        state = states.get(node.get("review_status"), "")
        text = escaped(node["label"], 145) + ("…" if len(node["label"]) > 145 else "")
        choices.append(f'<option value="{identifier}" data-state="{state}">{identifier} · {text}</option>')
        if node["kind"] == "evidence":
            checks.append(f'<label><input data-control disabled type="checkbox" value="{identifier}"> {identifier} · {text}</label>')
    initial = next((c["id"] for c in reversed(claims) if names[c["id"]].get("review_status") != "historical"),
                   next((e["target"] for e in edges), nodes[0]["id"]))
    for edge in edges:
        checkpoint()
        src, dest = edge["source"], edge["target"]
        kind = edge["label"] if dest in indexed or src.startswith("E") else "relation"
        title = labels.get(kind, escaped(edge["label"]))
        state = states.get(edge["state"], escaped(edge["state"]))
        when = time_fields(edge.get("time_context", {}), tr)
        rows.append(f'<li data-from="{src}" data-to="{dest}" data-edge="{kind}">'
                    f'{link(src)} → {link(dest)} · <span>{title} · {state}{when}</span> · {refs(edge["evidence"])}</li>')
    simulation = ""
    if claims and evidence:
        simulation = ('<details id="scenario" class="screen-note"><summary>'
                      + tr("Simulate source exclusion", "Simuler le retrait de sources") + '</summary><p class="hint">'
                      + tr("Select whole files. This follows recorded links, including historical premises. Confidence stays unchanged.",
                           "Sélectionner des pièces entières. La simulation suit les liens déclarés, y compris les prémisses historiques. La confiance reste inchangée.")
                      + '</p><div id="omit">' + "".join(checks) + '</div><button id="keep" type="button" data-control disabled>'
                      + tr("Keep all", "Tout rétablir") + '</button></details><div role="status" id="effects"></div>')
    return ('<div class="screen-note"><label class="field">' + tr("Focus on a record", "Centrer sur une entrée")
            + f'<select id="target" data-initial="{initial}" data-control disabled>' + "".join(choices)
            + '</select></label><div id="network" hidden><svg aria-hidden="true"></svg><div id="upstream"></div>'
            '<div id="center"></div><div id="downstream"></div></div></div>'
            + simulation + group_origins(indexed, evidence, origins, tr)
            + '<details id="edge-list" class="edge-detail" open><summary>' + tr("All declared links", "Tous les liens déclarés")
            + '</summary><ul class="edge-list">' + "".join(rows) + '</ul></details>')


def time_fields(context, tr):
    labels = {"valid_from": tr("From", "Du"), "valid_until": tr("Until", "Au"),
              "event_time": tr("Event", "Événement"), "published_at": tr("Published", "Publication"),
              "available_at": tr("Available", "Disponible")}
    return "".join(f' · {labels[key]} {escaped(context[key])}' for key in labels if key in context)


def history_view(ledger, replaced, tr):
    items = [r for r in ledger if r["kind"] in ("entity", "relation") and r.get("time_context")]
    if not items:
        return ""
    names = {r["id"]: r["label"] for r in ledger if r["kind"] == "entity"}
    out = []
    for row in items:
        title = escaped(row["label"])
        if row["kind"] == "relation":
            title = (link(row["source"], names[row["source"]]) + " → " + title + " → "
                     + link(row["target"], names[row["target"]]) + " · " + escaped(row["state"]))
        state = tr("Historical", "Historique") if row["id"] in replaced else tr("Recorded", "Enregistré")
        out.append(f'<li>{link(row["id"])} · {title} <span class="badge">{state}</span>'
                   f'<p>{time_fields(row["time_context"], tr)[3:]} · {refs(row["evidence"])}</p></li>')
    return '<ol class="lifetimes">' + "".join(out) + '</ol>'
