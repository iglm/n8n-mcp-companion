"""Core logic: inventory, validation and credential redaction.

Stdlib only, no network. Input is an already-parsed n8n workflow export
(dict) or a list of them, as produced by the n8n UI / API export.
"""
import re
from collections import Counter

REDACTED = "[REDACTED]"
SECRET_KEY_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|refresh[_-]?token|auth|authorization|"
    r"password|passwd|secret|private[_-]?key|client[_-]?secret|"
    r"credential[_-]?value|bearer|cookie|session)", re.IGNORECASE)
# Keys that look secret-adjacent but carry no secret value in n8n exports.
SAFE_KEYS = {"credentials", "credentialtype", "authentication"}
VALUE_PATTERNS = [
    re.compile(r"^Bearer\s+\S+$", re.IGNORECASE),
    re.compile(r"^sk-[A-Za-z0-9_-]{16,}$"),
    re.compile(r"^gh[pousr]_[A-Za-z0-9]{20,}$"),
    re.compile(r"^AKIA[A-Z0-9]{16}$"),
]

def _workflows(data):
    if isinstance(data, dict):
        # n8n API list shape {"data": [...]} or a single workflow.
        if isinstance(data.get("data"), list) and "nodes" not in data:
            return data["data"]
        return [data]
    if isinstance(data, list):
        return data
    return []

def inventory(data):
    """Count node types, credential types and triggers; never emit values."""
    workflows = _workflows(data)
    node_types, cred_types, triggers = Counter(), Counter(), Counter()
    node_type_versions = Counter()
    total_nodes = 0
    for wf in workflows:
        if not isinstance(wf, dict):
            continue
        for node in wf.get("nodes") or []:
            if not isinstance(node, dict):
                continue
            total_nodes += 1
            ntype = node.get("type") or "<missing>"
            node_types[ntype] += 1
            # Version-compatibility audit (upstream #549/#1264): which exact
            # node schema versions an export pins, counted, no values.
            version = node.get("typeVersion")
            node_type_versions[f"{ntype}@{version if version is not None else '<missing>'}"] += 1
            if "trigger" in ntype.lower() or ntype.endswith("webhook"):
                triggers[ntype] += 1
            creds = node.get("credentials") or {}
            if isinstance(creds, dict):
                for cred_type in creds:
                    cred_types[cred_type] += 1
    return {
        "workflows": len(workflows),
        "nodes": total_nodes,
        "node_types": dict(sorted(node_types.items())),
        "node_type_versions": dict(sorted(node_type_versions.items())),
        "credential_types": dict(sorted(cred_types.items())),
        "triggers": dict(sorted(triggers.items())),
    }

def validate(data):
    """Return a list of structural problems (empty list = valid shape)."""
    problems = []
    workflows = _workflows(data)
    if not workflows:
        return ["input is not a workflow object, list, or {data: [...]} export"]
    for wi, wf in enumerate(workflows):
        label = f"workflow[{wi}]"
        if not isinstance(wf, dict):
            problems.append(f"{label}: not an object")
            continue
        nodes = wf.get("nodes")
        if not isinstance(nodes, list):
            problems.append(f"{label}: 'nodes' missing or not a list")
            continue
        names, ids = Counter(), Counter()
        for ni, node in enumerate(nodes):
            if not isinstance(node, dict):
                problems.append(f"{label}.nodes[{ni}]: not an object")
                continue
            if not node.get("type"):
                problems.append(f"{label}.nodes[{ni}] ({node.get('name','?')}): missing 'type'")
            # Upstream validate_workflow rejects exports without these
            # (see FRICTIONS.md #2); flag them offline before import.
            if node.get("typeVersion") is None:
                problems.append(f"{label}.nodes[{ni}] ({node.get('name','?')}): missing 'typeVersion'")
            if not isinstance(node.get("position"), (list, tuple)):
                problems.append(f"{label}.nodes[{ni}] ({node.get('name','?')}): missing 'position'")
            if node.get("name"):
                names[node["name"]] += 1
            if node.get("id"):
                ids[node["id"]] += 1
        for name, count in names.items():
            if count > 1:
                problems.append(f"{label}: duplicate node name {name!r} x{count}")
        for nid, count in ids.items():
            if count > 1:
                problems.append(f"{label}: duplicate node id {nid!r} x{count}")
        connections = wf.get("connections") or {}
        if isinstance(connections, dict):
            for source in connections:
                if source not in names:
                    problems.append(f"{label}: connection from unknown node {source!r}")
                # targets: {main: [[{node: name, ...}]]}
                for outputs in (connections[source] or {}).values():
                    for branch in outputs or []:
                        for target in branch or []:
                            if isinstance(target, dict) and target.get("node") not in names:
                                problems.append(
                                    f"{label}: connection to unknown node {target.get('node')!r}")
    return problems

def _is_secret_value(value):
    return isinstance(value, str) and any(p.match(value.strip()) for p in VALUE_PATTERNS)

def redact(obj, _key=""):
    """Deep-copy obj with secret-looking values replaced by [REDACTED].

    Credential references ({"id","name"} under a credentials type) are kept:
    they identify *which* credential a node uses without carrying its secret.
    """
    if isinstance(obj, dict):
        out = {}
        # n8n header/query parameter shape: {"name": "Authorization", "value": ...}
        # The secret is in "value", named only by its sibling "name".
        name_is_secret = isinstance(obj.get("name"), str) and bool(
            SECRET_KEY_RE.search(obj["name"]))
        for key, value in obj.items():
            if key == "value" and name_is_secret and not isinstance(value, (dict, list)):
                out[key] = REDACTED if value not in (None, "") else value
                continue
            lk = str(key).lower().replace("-", "_")
            if lk not in SAFE_KEYS and SECRET_KEY_RE.search(str(key)) and not isinstance(value, (dict, list)):
                out[key] = REDACTED if value not in (None, "") else value
            elif lk == "credentials" and isinstance(value, dict):
                # Keep type -> {id, name}; drop anything else a hand-edited
                # export might have stuffed in there.
                kept = {}
                for cred_type, ref in value.items():
                    if isinstance(ref, dict):
                        kept[cred_type] = {k: ref[k] for k in ("id", "name") if k in ref}
                    else:
                        kept[cred_type] = REDACTED
                out[key] = kept
            else:
                out[key] = redact(value, str(key))
        return out
    if isinstance(obj, list):
        return [redact(item, _key) for item in obj]
    if _is_secret_value(obj):
        return REDACTED
    return obj
