"""Core logic: inventory, validation and credential redaction.

Stdlib only, no network. Input is an already-parsed n8n workflow export
(dict) or a list of them, as produced by the n8n UI / API export.
"""
import re
from collections import Counter

REDACTED = "[REDACTED]"
SECRET_KEY_RE = re.compile(
    r"(api[_-]?key|access[_-]?token|refresh[_-]?token|token(?![a-z])|"
    r"auth|authorization|"
    r"password|passwd|secret|private[_-]?key|client[_-]?secret|"
    r"credential[_-]?value|bearer|cookie|session)", re.IGNORECASE)
# Keys that look secret-adjacent but carry no secret value in n8n exports.
# "author"/"authority"/"secretary" only match because SECRET_KEY_RE is a
# substring search ("auth"/"secret"); redacting them loses useful metadata.
SAFE_KEYS = {"credentials", "credentialtype", "authentication",
             "author", "authors", "authority", "secretary", "authtype"}
VALUE_PATTERNS = [
    re.compile(r"^Bearer\s+\S+$", re.IGNORECASE),
    re.compile(r"^sk-[A-Za-z0-9_-]{16,}$"),
    re.compile(r"^gh[pousr]_[A-Za-z0-9]{20,}$"),
    re.compile(r"^AKIA[A-Z0-9]{16}$"),
]
# Secrets embedded inside a longer string: URLs, jsCode, expressions, notes.
# Each pattern keeps its non-secret prefix so the output stays readable.
EMBEDDED_PATTERNS = [
    # https://user:password@host
    (re.compile(r"(://[^/@\s:]+:)[^/@\s]+(@)"), r"\1" + REDACTED + r"\2"),
    # ?api_key=...&token=... (also #fragment / ;params)
    (re.compile(r"([?&#;](?:api[_-]?key|access[_-]?token|refresh[_-]?token|"
                r"token|password|passwd|secret|client[_-]?secret|auth|"
                r"authorization|key)=)[^&\s#]+", re.IGNORECASE),
     r"\1" + REDACTED),
    # Bearer/Basic <token> anywhere in the string
    (re.compile(r"\b(Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE),
     r"\1 " + REDACTED),
    # JWT
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"),
     REDACTED),
    # Well-known token shapes embedded in text/code
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), REDACTED),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), REDACTED),
    (re.compile(r"\bAKIA[A-Z0-9]{16}\b"), REDACTED),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{8,}\b"), REDACTED),
    # Code/text assignment: apiKey = '...', 'X-Api-Key': "...", password: '...'
    (re.compile(r"((?:api[_-]?key|access[_-]?token|refresh[_-]?token|"
                r"authorization|password|passwd|secret|private[_-]?key|"
                r"client[_-]?secret|cookie|session|auth)"
                r"\s*['\"]?\s*[:=]\s*['\"])[^'\"]+(['\"])", re.IGNORECASE),
     r"\1" + REDACTED + r"\2"),
]
# Header/query parameter names that are secret-bearing even though they do
# not contain a SECRET_KEY_RE word: "key", "X-Custom-Key", "X-Auth-Key"…
HEADER_SECRET_NAME_RE = re.compile(r"^(key|x-[\w-]*-key)$", re.IGNORECASE)

def _workflows(data):
    if isinstance(data, dict):
        # n8n API list shape {"data": [...]} or a single workflow.
        if isinstance(data.get("data"), list) and "nodes" not in data:
            return data["data"]
        return [data]
    if isinstance(data, list):
        return data
    return []

_CRYPTO_IN_CODE_RE = re.compile(
    r"(require\(\s*['\"]crypto['\"]\s*\)|from\s+['\"]crypto['\"]|"
    r"\bcreateHash\b|\bcreateHmac\b|\brandomBytes\b)")

def _contains_expression(obj):
    """True if any string in obj is an n8n expression (={{ ... }})."""
    if isinstance(obj, str):
        return obj.lstrip().startswith("={{")
    if isinstance(obj, dict):
        return any(_contains_expression(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_contains_expression(v) for v in obj)
    return False

def inventory(data):
    """Count node types, credential types and triggers; never emit values.

    Also counts, without emitting any parameter value: workflow tags
    (names only), Code nodes, Code nodes doing crypto in code (upstream
    czlonkowski/n8n-mcp#762 prefers the built-in Crypto node), nodes whose
    parameters contain an expression (upstream #1037: expression-set
    properties must not be read as empty), and malformed workflows whose
    'nodes' is not a list (previously inventoried silently as 0 nodes;
    run validate() for the named problems).
    """
    workflows = _workflows(data)
    node_types, cred_types, triggers, tags = Counter(), Counter(), Counter(), Counter()
    total_nodes = 0
    code_nodes = crypto_in_code = expression_nodes = malformed = 0
    for wf in workflows:
        if not isinstance(wf, dict) or not isinstance(wf.get("nodes"), list):
            malformed += 1
            continue
        for tag in wf.get("tags") or []:
            name = tag.get("name") if isinstance(tag, dict) else tag
            if isinstance(name, str) and name:
                tags[name] += 1
        for node in wf["nodes"]:
            if not isinstance(node, dict):
                continue
            total_nodes += 1
            ntype = node.get("type") or "<missing>"
            node_types[ntype] += 1
            if "trigger" in ntype.lower() or ntype.endswith("webhook"):
                triggers[ntype] += 1
            creds = node.get("credentials") or {}
            if isinstance(creds, dict):
                for cred_type in creds:
                    cred_types[cred_type] += 1
            params = node.get("parameters") or {}
            if ntype.endswith(".code"):
                code_nodes += 1
                js = params.get("jsCode") if isinstance(params, dict) else None
                if isinstance(js, str) and _CRYPTO_IN_CODE_RE.search(js):
                    crypto_in_code += 1
            if _contains_expression(params):
                expression_nodes += 1
    return {
        "workflows": len(workflows),
        "nodes": total_nodes,
        "node_types": dict(sorted(node_types.items())),
        "credential_types": dict(sorted(cred_types.items())),
        "triggers": dict(sorted(triggers.items())),
        "tags": dict(sorted(tags.items())),
        "code_nodes": code_nodes,
        "crypto_in_code_nodes": crypto_in_code,
        "expression_nodes": expression_nodes,
        "malformed_workflows": malformed,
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
            if not node.get("name"):
                problems.append(f"{label}.nodes[{ni}]: missing 'name'")
            else:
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
        if not isinstance(connections, dict):
            problems.append(f"{label}: 'connections' is not an object")
            connections = {}
        for source, by_type in connections.items():
            if source not in names:
                problems.append(f"{label}: connection from unknown node {source!r}")
            if not isinstance(by_type, dict):
                problems.append(
                    f"{label}: connections[{source!r}] is not an object")
                continue
            # targets: {main: [[{node: name, ...}]]}
            for conn_type, outputs in by_type.items():
                if not isinstance(outputs, list):
                    problems.append(
                        f"{label}: connections[{source!r}][{conn_type!r}] "
                        "is not a list of branches")
                    continue
                for branch in outputs:
                    if not isinstance(branch, list):
                        problems.append(
                            f"{label}: connections[{source!r}]"
                            f"[{conn_type!r}] branch is not a list")
                        continue
                    for target in branch:
                        if not isinstance(target, dict) or "node" not in target:
                            problems.append(
                                f"{label}: connection target from {source!r} "
                                "is not an object with 'node'")
                        elif target.get("node") not in names:
                            problems.append(
                                f"{label}: connection to unknown node "
                                f"{target.get('node')!r}")
    return problems

def _is_secret_value(value):
    return isinstance(value, str) and any(p.match(value.strip()) for p in VALUE_PATTERNS)

def _redact_string(value):
    if _is_secret_value(value):
        return REDACTED
    out = value
    for pattern, replacement in EMBEDDED_PATTERNS:
        out = pattern.sub(replacement, out)
    return out

def _redact_all(obj):
    """Redact every scalar leaf (secret key whose value is a dict/list)."""
    if isinstance(obj, dict):
        return {key: _redact_all(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [_redact_all(item) for item in obj]
    return REDACTED if obj not in (None, "") else obj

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
            SECRET_KEY_RE.search(obj["name"])
            or HEADER_SECRET_NAME_RE.match(obj["name"].strip()))
        for key, value in obj.items():
            if key == "value" and name_is_secret:
                out[key] = (_redact_all(value) if isinstance(value, (dict, list))
                            else REDACTED if value not in (None, "") else value)
                continue
            lk = str(key).lower().replace("-", "_")
            if lk not in SAFE_KEYS and SECRET_KEY_RE.search(str(key)):
                # Scalar secret, or a dict/list stuffed under a secret key
                # ({"token": {"value": ...}}): redact every leaf.
                out[key] = (_redact_all(value) if isinstance(value, (dict, list))
                            else REDACTED if value not in (None, "") else value)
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
    if isinstance(obj, str):
        return _redact_string(obj)
    return obj
