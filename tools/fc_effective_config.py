"""Content-derived certification configuration identity, not a dispatch grant."""
import hashlib
import json
from fc_remote_cas import SHA
from fc_dispatch_evidence import WORKFLOWS
from fc_federated_identity import FLEET


def effective_config_digest(gate, inventory, *, inventory_verified=False):
    """Hash the complete tracked tools/config/workflows inventory.

    Inventory maps canonical paths to (mode, Git blob SHA). It must come
    from a complete authenticated pinned tree. Runtime dependencies,
    external actions and environment still require independent approval.
    """
    if inventory_verified is not True:
        raise ValueError("CONFIG_AUTHORITY")
    if type(gate) is not str or gate not in WORKFLOWS or type(inventory) is not dict:
        raise ValueError("CONFIG_SCHEMA")
    entries = []
    for path, identity in inventory.items():
        if type(path) is not str or not path.startswith(("tools/", "config/", ".github/workflows/")) or any(p in ("", ".", "..") for p in path.split("/")) or any(ord(c)<32 or ord(c)==127 or c==chr(92) for c in path):
            raise ValueError("CONFIG_PATH")
        if type(identity) not in (tuple,list) or len(identity)!=2:
            raise ValueError("CONFIG_IDENTITY")
        mode, oid = identity
        if mode not in ("100644","100755") or type(oid) is not str or not SHA.fullmatch(oid):
            raise ValueError("CONFIG_BLOB")
        entries.append([path, mode, oid])
    if ".github/workflows/"+WORKFLOWS[gate] not in inventory or not any(p.startswith("tools/") for p in inventory) or not any(p.startswith("config/") for p in inventory):
        raise ValueError("CONFIG_COVERAGE")
    raw = json.dumps(dict(schema_version=1, gate=gate, entries=sorted(entries)),
                     sort_keys=True, separators=(",",":"), ensure_ascii=True).encode("ascii")
    return hashlib.sha256(b"FCE-CONFIG-V1\0"+raw).hexdigest()


def eligible_config_workers(gate, expected_digest, inventories, *, inventory_verified=False):
    """Select exact matches only; missing fleet observations fail closed."""
    if inventory_verified is not True or type(inventories) is not dict or set(inventories)!=set(FLEET):
        raise ValueError("CONFIG_FLEET")
    if type(expected_digest) is not str or len(expected_digest)!=64 or any(c not in "0123456789abcdef" for c in expected_digest):
        raise ValueError("CONFIG_EXPECTED")
    return [worker for worker in FLEET if effective_config_digest(
        gate, inventories[worker], inventory_verified=True)==expected_digest]
