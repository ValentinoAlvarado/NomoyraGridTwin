#!/usr/bin/env python3
"""Validate NG-DEMO-165 functional topology and evidence-gated harness readiness.

Pure Python standard library; safe to run in the project .venv. This validates
data integrity only, not electrical safety, conductor sizing or wiring approval.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOPOLOGY = ROOT / "registers" / "electrical_topology_v001.json"
ANCHORS = ROOT / "registers" / "interface_anchor_register_v001.json"


def main() -> int:
    topology = json.loads(TOPOLOGY.read_text(encoding="utf-8"))
    anchors_doc = json.loads(ANCHORS.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in topology["nodes"]}
    anchors = {(a["asset_key"], a["interface_id"]): a for a in anchors_doc["anchors"]}
    errors, blocked = [], []
    connection_ids = set()
    for edge in topology["connections"]:
        eid = edge["id"]
        if eid in connection_ids:
            errors.append(f"duplicate connection id: {eid}")
        connection_ids.add(eid)
        if edge["from"] not in nodes or edge["to"] not in nodes:
            errors.append(f"{eid}: endpoint node missing")
        interfaces = edge.get("endpoint_interfaces", [])
        if len(interfaces) != 2:
            errors.append(f"{eid}: exactly two endpoint_interfaces required")
            continue
        for asset, interface in zip((edge["from"], edge["to"]), interfaces):
            anchor = anchors.get((asset, interface))
            if anchor is None:
                blocked.append((eid, f"anchor absent: {asset}/{interface}"))
            elif anchor.get("state") != "VERIFIED" or not anchor.get("position_mm"):
                blocked.append((eid, f"anchor not routable: {asset}/{interface} [{anchor.get('state')}]"))
        if edge.get("state", "").startswith("BLOCKED"):
            blocked.append((eid, f"connection state {edge['state']}"))
    result = {
        "validator": "NG165_ELECTRICAL_TOPOLOGY_VALIDATOR",
        "nodes": len(nodes),
        "connections": len(connection_ids),
        "interface_anchors": len(anchors),
        "errors": errors,
        "blocked_routes": [{"connection_id": x, "reason": y} for x, y in blocked],
        "harness_release_ready": not errors and not blocked,
        "scope_warning": "PASS means structural consistency only; it is not electrical design approval."
    }
    print(json.dumps(result, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
