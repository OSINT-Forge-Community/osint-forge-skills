from __future__ import annotations

from pathlib import Path
import re

from .safeio import (MAX_FILE, MAX_JSON, MAX_TOTAL, digest, json_bytes, operation_budget,
                     read_bytes, read_json, read_scope, relative_path, require, safe_path)

SKILL_NAME = re.compile(r"of-[a-z0-9]+(?:-[a-z0-9]+)*\Z")
FINGERPRINT = re.compile(r"[0-9a-f]{64}\Z")
RECEIPT_KIND = "osint-forge-standalone"


def prefix(client: str, scope: str) -> str:
    project = {"claude": ".claude/skills", "codex": ".agents/skills",
               "opencode": ".opencode/skills", "gemini": ".gemini/skills"}
    require(client in project and scope in ("project", "user"), "INVALID_INSTALL_TARGET")
    return ".config/opencode/skills" if client == "opencode" and scope == "user" else project[client]


def owned_path(name, destination, skills):
    relative_path(name)
    require(name.startswith(destination + "/"), "INVALID_INSTALL_RECEIPT")
    parts = Path(name[len(destination) + 1:]).parts
    require(len(parts) >= 2 and parts[0] in skills, "INVALID_INSTALL_RECEIPT")
    member = "/".join(parts[1:])
    allowed = member in ("SKILL.md", "LICENSE", "NOTICE", "agents/openai.yaml", "scripts/forge.py")
    allowed = allowed or len(parts) == 3 and parts[1] == "references" and parts[2].endswith(".md")
    allowed = allowed or len(parts) == 4 and parts[1:3] == ("scripts", "forgekit") and parts[3].endswith(".py")
    allowed = allowed or len(parts) == 3 and parts[1] == "assets" and Path(parts[2]).suffix in (".svg", ".png", ".jpg", ".json", ".txt")
    require(allowed, "INVALID_INSTALL_RECEIPT")
    return parts[0]


def load_receipt(path, client, scope, destination, optional=False):
    safe_path(path, exists=False)
    if optional and not path.exists():
        return None, {}
    value = read_json(path)
    require(isinstance(value, dict) and type(value.get("schema_version")) is int
            and value["schema_version"] in (1, 2) and value.get("client") == client
            and value.get("scope") == scope, "INVALID_INSTALL_RECEIPT")
    skills = value.get("skills")
    require(isinstance(skills, list) and 0 < len(skills) <= 128
            and all(isinstance(name, str) and bool(SKILL_NAME.fullmatch(name)) for name in skills)
            and len(skills) == len(set(skills)), "INVALID_INSTALL_RECEIPT")
    if value["schema_version"] == 2:
        versions = value.get("skill_versions")
        require(value.get("kind") == RECEIPT_KIND and isinstance(versions, dict)
                and set(versions) == set(skills)
                and all(isinstance(version, str) and 0 < len(version) <= 100
                        for version in versions.values()), "INVALID_INSTALL_RECEIPT")
    rows = value.get("files")
    require(isinstance(rows, list) and 0 < len(rows) <= 20000, "INVALID_INSTALL_RECEIPT")
    files = {}
    for row in rows:
        require(isinstance(row, dict) and set(row) == {"path", "sha256"}
                and isinstance(row.get("path"), str), "INVALID_INSTALL_RECEIPT")
        name = row["path"]
        owned_path(name, destination, skills)
        require(name not in files and isinstance(row.get("sha256"), str)
                and bool(FINGERPRINT.fullmatch(row["sha256"])), "INVALID_INSTALL_RECEIPT")
        files[name] = row["sha256"]
    require(all(destination + "/" + skill + "/SKILL.md" in files for skill in skills),
            "INVALID_INSTALL_RECEIPT")
    return value, files


def receipt_bytes(client, scope, files, versions):
    data = json_bytes({"schema_version": 2, "kind": RECEIPT_KIND, "client": client,
                       "scope": scope, "skills": sorted(versions), "skill_versions": versions,
                       "files": [{"path": name, "sha256": fingerprint}
                                 for name, fingerprint in sorted(files.items())]})
    require(len(data) <= MAX_JSON, "INSTALL_RECEIPT_TOO_LARGE")
    return data


def runtime_identity(directory=None):
    folder = safe_path(directory if directory is not None else Path(__file__).parent)
    with read_scope(folder):
        return _runtime_identity(folder)


def _runtime_identity(folder):
    files = sorted(folder.glob("*.py"))
    require(0 < len(files) <= 128, "INVALID_RUNTIME_INVENTORY")
    rows = []
    total = 0
    for path in files:
        content = read_bytes(path, MAX_JSON)
        total += len(content)
        require(total <= 16 * 1024 * 1024, "RUNTIME_INVENTORY_TOO_LARGE")
        rows.append({"path": path.name, "sha256": digest(content)})
    require(sorted(folder.glob("*.py")) == files, "RUNTIME_CHANGED_DURING_READ")
    return {"content_sha256": digest(json_bytes(rows)), "file_count": len(rows),
            "scope": "runtime_python_files", "authenticity": "not_established"}


def diagnose_installation(root, receipt):
    base = safe_path(root)
    require(base.is_dir(), "DIRECTORY_REQUIRED")
    with operation_budget(), read_scope(base):
        return _diagnose_installation(base, receipt)


def _diagnose_installation(base, receipt):
    selected = safe_path(receipt)
    metadata = read_json(selected)
    require(isinstance(metadata, dict), "INVALID_INSTALL_RECEIPT")
    client, scope = metadata.get("client"), metadata.get("scope")
    destination = prefix(client, scope)
    value, expected = load_receipt(selected, client, scope, destination)
    require(value == metadata, "INSTALL_RECEIPT_CHANGED_DURING_READ")
    transaction = base / ".osint-forge-skills" / ("transaction-" + client + "-" + scope)
    require(not safe_path(transaction, exists=False).exists(), "INSTALL_TRANSACTION_PENDING")
    actual = {}
    matching = modified = missing = total = 0
    for name, fingerprint in sorted(expected.items()):
        path = safe_path(base / name, exists=False)
        if not path.exists():
            actual[name] = None
            missing += 1
            continue
        require(path.stat().st_size <= min(MAX_FILE, MAX_TOTAL - total), "INSTALLATION_TOO_LARGE")
        content = read_bytes(path, min(MAX_FILE, MAX_TOTAL - total))
        total += len(content)
        actual[name] = digest(content)
        matching += actual[name] == fingerprint
        modified += actual[name] != fingerprint
    require(read_json(selected) == value, "INSTALL_RECEIPT_CHANGED_DURING_READ")
    require(not safe_path(transaction, exists=False).exists(), "INSTALL_TRANSACTION_PENDING")
    return {"status": "matches_receipt" if not modified and not missing else "changes_detected",
            "client": client, "scope": scope, "receipt_schema": value["schema_version"],
            "skill_versions": value.get("skill_versions", {name: "legacy-unversioned" for name in value["skills"]}),
            "checked_files": len(expected), "matching_files": matching,
            "modified_files": modified, "missing_files": missing,
            "recorded_content_sha256": digest(json_bytes(expected)),
            "content_sha256": digest(json_bytes(actual)),
            "unlisted_files": "not_checked", "authenticity": "not_established"}
