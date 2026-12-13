from __future__ import annotations

import base64
import hashlib
import json

from .safeio import MAX_JSON, checkpoint, require
from .viewer import STYLE, escaped


HEADINGS = {
    "record_comparison": ("Record comparison", "Comparaison des enregistrements"),
    "hypothesis_matrix": ("Hypotheses and tests", "Hypothèses et tests"),
    "source_impact": ("Source exclusion simulation", "Simulation d’exclusion de sources"),
    "portable_review": ("Proposed comments", "Commentaires proposés"),
    "review_preview": ("Review preview", "Aperçu de la relecture"),
    "similar_texts": ("Similar texts", "Textes similaires"),
    "organization_candidates": ("Organization candidates", "Organisations à comparer"),
}


def render_exploration(values, title, language="en"):
    require(language in ("en", "fr"), "UNSUPPORTED_LANGUAGE")
    fr = language == "fr"
    heading = "Exploration privée" if fr else "Private exploration"
    notice = ("Résultats à vérifier. Les données sélectionnées peuvent être sensibles." if fr else
              "Review these results before drawing conclusions. Selected data may be sensitive.")
    style_hash = base64.b64encode(hashlib.sha256(STYLE.encode()).digest()).decode()
    policy = f"default-src 'none'; style-src 'sha256-{style_hash}'; base-uri 'none'; form-action 'none'"
    page = (f'<!doctype html><html lang="{language}"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{escaped(policy)}">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{heading} · {escaped(title)}</title><style>{STYLE}</style></head>'
            f'<body><main><p class="brand">OSINT FORGE / {heading}</p>'
            f'<h1>{escaped(title)}</h1><p class="privacy">{notice}</p>')
    data = bytearray(page, "utf-8")
    encoder = json.JSONEncoder(ensure_ascii=False, indent=2, allow_nan=False)
    for value in values:
        label = HEADINGS[value["analysis_type"]][fr]
        data.extend(f'<section class="panel"><h2 class="panel-heading">{label}</h2><pre>'.encode())
        for chunk in encoder.iterencode(value):
            checkpoint()
            data.extend(escaped(chunk, MAX_JSON).encode())
            require(len(data) <= MAX_JSON, "REPORT_TOO_LARGE")
        data.extend(b'</pre></section>')
    data.extend(b'</main></body></html>')
    require(len(data) <= MAX_JSON, "REPORT_TOO_LARGE")
    return bytes(data)
