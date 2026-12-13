from __future__ import annotations

import argparse
import json
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/of-case-start/scripts"))
sys.path.insert(0, str(ROOT / "shared"))
from forgekit.agents import agent_events
from forgekit.analysis import save_analysis, timeline
from forgekit.assurance import check_citations
from forgekit.casefiles import add_claim, add_evidence, initialize, verify
from forgekit.exploration import hypothesis_matrix, source_impact
from forgekit.explorer_view import render_exploration
from forgekit.public_imports import transcript
from forgekit.report_options import review_baseline
from forgekit.review import append_review
from forgekit.safeio import atomic_write, digest, json_bytes, read_bytes, require, safe_path
from forgekit.viewer import render_html


def frame():
    def chunk(key, data):
        return struct.pack(">I", len(data)) + key + data + struct.pack(">I", zlib.crc32(key + data))
    pixels = b"".join(b"\0" + bytes(195 if 12 <= y < 24 and 20 <= x < 42 else 75
                                     for x in range(64)) for y in range(36))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 36, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def demo(destination):
    output = safe_path(destination, exists=False)
    require(not output.exists(), "OUTPUT_EXISTS")
    output.mkdir(mode=0o700)
    inputs, case = output / "inputs", output / "case"
    inputs.mkdir(mode=0o700)
    initialize(case, "Quai 7 · Dock 7", "Dossier fictif / Synthetic review")

    def add(name, data):
        atomic_write(inputs / name, data)
        return add_evidence(case, inputs / name)["id"]

    def save(name, value):
        path = "analysis/" + name + ".json"
        return path + "=" + save_analysis(case, case / path, value)["sha256"]

    articles, citations = [], []
    for letter in "abc":
        name = f"article-{letter}.json"
        data = read_bytes(ROOT / "examples/inputs" / name)
        identifier = add(name, data)
        articles.append(identifier)
        citations.append(dict(evidence_id=identifier, kind="line", start=5, end=5,
                              quote=data.decode().splitlines()[4]))
    bulletin = add_claim(case, "Trois articles citent le même bulletin de fermeture à 9 h.", articles, [],
                         "observed", "medium", "Attribution explicite.", citations=citations)["id"]
    for index, identifier in enumerate(articles):
        append_review(case, dict(kind="origin", claim_id=bulletin, citation_index=index,
                                 origin_group="Harbor Bulletin", relationship="unknown",
                                 evidence=[identifier], basis="Harbor Bulletin figure dans le texte.",
                                 rationale="La source originale manque."))
    baseline = save("baseline", review_baseline(case))
    data = read_bytes(ROOT / "examples/inputs/events.json")
    log = add("events.json", data)
    events = timeline(case, log, "json")
    events["input"] = {"evidence_id": log, "sha256": digest(data)}
    save("events", events)

    def locator(index):
        return [dict(evidence_id=log, kind="record", start=index, end=index, field="event",
                     format="json", quote=json.loads(data)[index]["event"])]

    observation = add_claim(case, "Le quai est signalé ouvert à 08:05 UTC.", [log], [], "observed",
                            "medium", "Relevé du terminal.", citations=locator(0))["id"]
    add_claim(case, "L’ordre entre 9 h et le relevé reste incertain.", [log], [], "inferred", "low",
              "Le fuseau de l’annonce manque.", depends_on=[bulletin, observation], citations=locator(1))
    first, second = [append_review(case, dict(kind="hypothesis", label=label, statement=label,
                     status="candidate", rationale="Scénario à tester."))["id"]
                     for label in ("Une annonce a circulé", "Le quai a fermé à 9 h")]
    append_review(case, dict(kind="test", hypothesis=first, action="Lire les trois articles",
                              expected="Une attribution explicite.", observation="Trois mentions relevées.",
                              outcome="supports", status="completed", evidence=articles, rationale="Attribution commune."))
    append_review(case, dict(kind="test", hypothesis=second, action="Vérifier le registre de fermeture",
                              expected="Un relevé horodaté avec fuseau.", status="blocked", rationale="Registre absent."))
    company, port = [append_review(case, dict(kind="entity", entity_type="organization", label=label,
                    evidence=[log], rationale="Fiction."))["id"] for label in ("Quai Exemple", "Port Exemple")]
    append_review(case, dict(kind="relation", source=company, target=port, label="Exploitation",
                             state="candidate", time_context={"valid_from": "2025-01-01", "valid_until": "2025-12-31"},
                             evidence=[log], rationale="Hypothèse historique."))
    versions = [add(f"version-{n}.txt", f"Quai 7\nAccès {word} à 9 h.\n".encode())
                for n, word in enumerate(("ouvert", "fermé"))]
    trace = add("trace.json", json_bytes({"format": "of-agent-events-v1", "events": [
        {"event_type": "model_text", "text": "Avis mis à jour."},
        {"event_type": "tool_request", "call_id": "edit", "text": "Réviser l’avis."},
        {"event_type": "tool_result", "call_id": "edit", "text": "Succès déclaré."},
        {"event_type": "host_observation", "text": "Ancien avis encore visible."}]}))
    save("agent", agent_events(case, trace, "json"))
    subtitles = add("captions.vtt", b"WEBVTT\n\n00:01.000 --> 00:12.000\nDock 7\n")
    cues = save("captions", transcript(case, subtitles, "vtt"))
    image = frame()
    still = add("frame.png", image)
    notes = save("regions", [{"evidence_id": still, "sha256": digest(image), "width": 64, "height": 36,
                              "xywh": [20, 12, 22, 12], "note": "Rectangle clair sur la mire fictive.",
                              "transcript": cues, "start_ms": 1000, "end_ms": 12000}])
    analyses = ["analysis/events.json", "analysis/agent.json", "analysis/captions.json"]
    selections = [source_impact(case, articles), hypothesis_matrix(case)]
    for lang in ("fr", "en"):
        atomic_write(case / f"reports/report.{lang}.html", render_html(
            case, lang, analyses, baseline=baseline, compare=versions, regions=notes))
        atomic_write(case / f"reports/exploration.{lang}.html", render_exploration(selections, "Quai 7", lang))
    require(check_citations(case)["counts"]["excerpt_found"] == 5, "DEMO_CITATION_FAILED")
    return {"case": str(case), "verification": verify(case), "baseline": baseline, "regions": notes,
            "compare": versions, "inputs": analyses, "network_calls": False, "model_calls": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Review a synthetic case in French and English without network access.")
    parser.add_argument("--out", required=True)
    print(json.dumps(demo(parser.parse_args().out), sort_keys=True))
