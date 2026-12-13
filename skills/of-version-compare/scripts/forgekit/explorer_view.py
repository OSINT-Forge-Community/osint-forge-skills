from __future__ import annotations

import base64
import hashlib
import json

from .safeio import ForgeError, MAX_JSON, checkpoint, require
from .viewer import STYLE, escaped
from .visual_review import impact, matrix


HEADINGS = {
    "record_impact": ("Which claims need review?", "Quelles conclusions relire ?"),
    "record_comparison": ("Record comparison", "Comparaison des enregistrements"),
    "hypothesis_matrix": ("Hypotheses and tests", "Hypothèses et tests"),
    "source_impact": ("Source exclusion simulation", "Simulation d’exclusion de sources"),
    "portable_review": ("Proposed comments", "Commentaires proposés"),
    "review_preview": ("Review preview", "Aperçu de la relecture"),
    "similar_texts": ("Similar texts", "Textes similaires"),
    "organization_candidates": ("Organization candidates", "Organisations à comparer"),
}


LABELS = {
    "direct": ("Changed or absent", "Modifiée ou absente"),
    "manual": ("Manual check", "Contrôle manuel"),
    "dependent": ("Affected premise", "Prémisse touchée"),
    "unchanged_citations": ("No change located", "Sans écart localisé"),
    "support": ("Support", "Appui"),
    "contradiction": ("Counterevidence", "Contradiction"),
    "missing": ("Missing citation", "Citation absente"),
    "mismatch": ("Quote or locator mismatch", "Extrait ou repère différent"),
    "locator_found": ("Locator without a quote", "Repère sans extrait"),
    "unverifiable": ("Unverifiable citation", "Citation invérifiable"),
    "outside_single_raw_cell": ("Outside a single original cell", "Hors cellule originale unique"),
    "identity_field_changed": ("Check the row identity", "Vérifier l’identité de la ligne"),
    "prior_revision": ("Prior revision", "Révision antérieure"),
    "current": ("Current target", "Cible actuelle"),
    "target_changed": ("Target changed", "Cible modifiée"),
    "historical_target": ("Historical target", "Cible historique"),
    "base_changed": ("Case changed", "Dossier modifié"),
    "unknown_target": ("Unknown target", "Cible inconnue"),
}

REPORT_STYLE = STYLE + """
.panel-body{overflow-wrap:anywhere}.panel-body details{border-top:1px solid var(--line);margin-top:1rem}
.panel-body summary{padding:.8rem 0;font-size:1rem}.panel-body summary:focus-visible{outline-offset:0}
.entry{border-top:1px solid var(--line);padding:.9rem 0}.entry h3{margin-bottom:.4rem}
.entry code{font-size:.87rem;white-space:pre-wrap}.entry p{margin-top:.25rem;white-space:pre-wrap}
mark{background:var(--warn-soft);color:var(--warn);outline:1px solid currentColor}
.panel-body .stats{margin:1rem 0}.stat{min-width:0}.panel-body .privacy{margin:.75rem 0}
@media(max-width:680px){.panel-body .stats{grid-template-columns:repeat(2,minmax(0,1fr));gap:.5rem}
.panel-body .stat{padding:.65rem}.panel-body{padding:.85rem}}
"""


def _label(key, fr):
    return LABELS[key][fr] if key in LABELS else escaped(key)


def _joined(values):
    require(isinstance(values, list), "INVALID_EXPLORATION_ANALYSIS")
    return ", ".join(escaped(v) for v in values)


def _impact(value, fr):
    inputs = value["inputs"]
    yield (f'<p class="brand">{escaped(inputs[0]["evidence_id"])} → {escaped(inputs[1]["evidence_id"])}'
           f' · {"Clé" if fr else "Key"} {escaped(value["key"])}</p>')
    total = escaped(value["active"])
    priority = len(value["review"])
    yield f'<h3>{priority} / {total} {"à relire en priorité" if fr else "prioritized for review"}</h3>'
    yield '<div class="stats">'
    for tier in ("direct", "dependent", "manual", "unchanged_citations"):
        yield (f'<div class="stat"><strong>{escaped(value["counts"].get(tier, 0))}</strong>'
               f'<span class="stat-label">{_label(tier, fr)}</span></div>')
    yield '</div>'
    fields = _joined(value["identity_fields"])
    yield (f'<p>{"Champs d’identité" if fr else "Identity fields"} · {fields}</p>' if fields else
           '<p class="privacy">' + ("Aucun champ d’identité sélectionné. Vérifiez la stabilité de la clé." if fr else
                                   "No identity field selected. Check that the key is stable.") + '</p>')
    if value["additions"]:
        yield (f'<p class="privacy">{"Clés ajoutées" if fr else "Added keys"} · {_joined(value["additions"])}. '
               + ("Vérifiez les totaux, les absences et la couverture." if fr else
                  "Check totals, absence claims and coverage.") + '</p>')
    yield ('<p class="hint">' + ("Indices à partir de zéro, hors en-tête. Une ligne absente ne prouve aucune suppression. "
                                 "Le tri ne valide aucune conclusion." if fr else
                                 "Record indexes start at zero after the header. Absence does not prove deletion. "
                                 "Prioritization does not validate claims.") + '</p>')
    groups = [[], [], []]
    for code, item in value["claims"].items():
        checkpoint()
        groups[2 if item["historical"] else 0 if item["review"] else 1].append((code, item))
    titles = (("À relire", "Sans écart localisé", "Historique") if fr else
              ("Review first", "No change located", "History"))
    for index, rows in enumerate(groups):
        if not rows:
            continue
        yield f'<details{" open" if index == 0 else ""}><summary>{titles[index]} · {len(rows)}</summary>'
        for code, item in rows:
            yield (f'<article class="entry"><h3>{escaped(code)} · {_label(item["tier"], fr)}</h3>'
                   f'<p>{escaped(item["claim"])}</p>')
            if item["role"]:
                yield f'<span class="badge">{_label(item["role"], fr)}</span>'
            if item["premises"]:
                yield f'<p>{"Dépend de" if fr else "Depends on"} {_joined(item["premises"])}</p>'
            for gap in item["gaps"]:
                number = ' · #'+escaped(gap["citation"]) if "citation" in gap else ''
                yield f'<span class="badge warn">{_label(gap["reason"], fr)}{number}</span>'
            for cell in item["cells"]:
                target = cell["right_record"]
                after = ("Absente" if fr else "Absent") if target is None else escaped(cell["after"], MAX_JSON)
                yield (f'<p><code>#{escaped(cell["citation"])} · {escaped(cell["key"], MAX_JSON)} / '
                       f'{escaped(cell["field"])} · [{escaped(cell["left_record"])} → '
                       f'{escaped(target) if target is not None else "—"}]</code></p>'
                       f'<p><code>“{escaped(cell["before"])}” → “{after}”</code></p>')
                if cell["identity_changes"]:
                    yield f'<p class="review-reasons">{_joined(cell["identity_changes"])}</p>'
            yield '</article>'
        yield '</details>'


def _excerpt(text, position, fr):
    if position is None:
        return escaped(text)
    require(isinstance(text, str) and 0 <= position <= len(text) <= 300, "INVALID_EXPLORATION_ANALYSIS")
    char = text[position:position+1]
    marked = repr(char) if char and not char.isprintable() or char == " " else char
    if not char:
        marked = "fin du texte" if fr else "end of text"
    return escaped(text[:position]) + '<mark>' + escaped(marked) + '</mark>' + escaped(text[position+1:])


def _highlights(value, fr):
    kind = value["analysis_type"]
    if kind == "record_impact":
        yield from _impact(value, fr)
    elif kind in ("hypothesis_matrix", "source_impact"):
        def tr(en, french):
            return french if fr else en
        if kind == "hypothesis_matrix":
            yield matrix(value, tr) or tr("No recorded hypotheses or tests.", "Aucune hypothèse ni aucun test enregistré.")
        else:
            yield from impact(value, tr)
    elif kind == "record_comparison":
        for row in value["changes"]:
            checkpoint()
            yield f'<article class="entry"><h3>{escaped(value["key"])} · {escaped(row["key"])}</h3>'
            for cell in row["cells"]:
                before, after = (escaped(cell[k], MAX_JSON) if cell[k] is not None else
                                 ("Absente" if fr else "Absent") for k in ("before", "after"))
                yield (f'<h4>{escaped(cell["column"])}</h4><div class="versions">'
                       f'<div><del>{before}</del></div><div><ins>{after}</ins></div></div>')
            yield '</article>'
        if not value["changes"]:
            yield "Aucun écart observé." if fr else "No changes observed."
    elif kind == "similar_texts":
        yield '<p class="privacy">' + ("Un score de 1 peut masquer un signe différent. Vérifiez aussi la suite." if fr else
                                      "A score of 1 can hide a changed sign. Check later edits too.") + '</p>'
        for pair in value["pairs"]:
            if "first_difference" not in pair:
                continue
            offset = pair["first_difference"]
            position = None if offset is None else offset - pair["excerpt_start"]
            label = ("Textes identiques" if fr else "Identical text") if offset is None else (
                ("Premier écart à l’indice " if fr else "First difference at offset ") + escaped(offset))
            yield f'<article class="entry"><h3>{label} · {escaped(pair["similarity"])}</h3>'
            for side in ("left", "right"):
                source = value["inputs"][pair[side]]
                name = source.get("analysis", source["evidence_id"])
                yield f'<p>{escaped(name)} · <code>{_excerpt(pair[side+"_excerpt"], position, fr)}</code></p>'
            yield '</article>'
    elif kind == "organization_candidates" and "conflicts_total" in value:
        yield (f'<p class="privacy">{"Conflits visibles" if fr else "Conflicts shown"} · '
               f'{escaped(value["conflicts_shown"])} / {escaped(value["conflicts_total"])}</p>')
        if value["next_offset"] is not None:
            yield f'<p>{"Suite" if fr else "Next page"} · <code>--offset {escaped(value["next_offset"])}</code></p>'
        for pair in value["pairs"]:
            if pair["conflicting_schemes"]:
                yield (f'<p class="review-reasons">{escaped(pair["left"])} · {escaped(pair["right"])}'
                       f' · {_joined(pair["conflicting_schemes"])}</p>')
    elif kind in ("review_preview", "portable_review"):
        yield (f'<p class="privacy">{"Auteur déclaré" if fr else "Declared author"} · {escaped(value["author"])}. '
               + ("Aucun avis appliqué." if fr else "No comments applied.") + '</p>')
        for item in value["comments"]:
            state = _label(item["status"], fr) if "status" in item else ("Proposition" if fr else "Proposal")
            yield (f'<article class="entry"><h3>{escaped(item["target"])} · {state}</h3>'
                   f'<p>{escaped(item["comment"])}</p></article>')


def render_exploration(values, title, language="en"):
    require(language in ("en", "fr"), "UNSUPPORTED_LANGUAGE")
    fr = language == "fr"
    heading = "Exploration privée" if fr else "Private exploration"
    notice = ("Résultats à vérifier. Les données sélectionnées peuvent être sensibles." if fr else
              "Review these results before drawing conclusions. Selected data may be sensitive.")
    style_hash = base64.b64encode(hashlib.sha256(REPORT_STYLE.encode()).digest()).decode()
    policy = f"default-src 'none'; style-src 'sha256-{style_hash}'; base-uri 'none'; form-action 'none'"
    page = (f'<!doctype html><html lang="{language}"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{escaped(policy)}">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{heading} · {escaped(title)}</title><style>{REPORT_STYLE}</style></head>'
            f'<body><main><p class="brand">OSINT FORGE / {heading}</p>'
            f'<div class="title-block"><h1>{escaped(title)}</h1><p class="privacy">{notice}</p></div>')
    data = bytearray(page, "utf-8")

    def write(html):
        checkpoint()
        data.extend(html.encode())
        require(len(data) <= MAX_JSON, "REPORT_TOO_LARGE")

    encoder = json.JSONEncoder(ensure_ascii=False, indent=2, allow_nan=False)
    for value in values:
        label = HEADINGS[value["analysis_type"]][fr]
        write(f'<section class="panel"><h2 class="panel-heading">{label}</h2><div class="panel-body">')
        try:
            for chunk in _highlights(value, fr):
                write(chunk)
        except (KeyError, AttributeError, IndexError, TypeError) as exc:
            raise ForgeError("INVALID_EXPLORATION_ANALYSIS") from exc
        write(f'<details><summary>{"Données complètes" if fr else "Full data"}</summary><pre>')
        for chunk in encoder.iterencode(value):
            write(escaped(chunk, MAX_JSON))
        write('</pre></details></div></section>')
    write('</main></body></html>')
    return bytes(data)
