#!/usr/bin/env python3
"""Generate USD BasisCurves for approved harness routes inside Omniverse Kit.

Run with Kit's embedded Python, not the project .venv:
    kit.exe --exec build_ng165_harness_usd.py

The script intentionally refuses to draw a route unless both endpoint anchors
are VERIFIED and contain explicit positions in millimetres. It does not guess
terminal positions, cable sizes, or routing. Coordinates are converted from mm
to the stage's metresPerUnit. The stage must be Y-up and use the expected units.
"""
from __future__ import annotations
import json
import os
from pathlib import Path

import omni.usd
from pxr import Gf, Sdf, Usd, UsdGeom, Vt

ROOT = Path(__file__).resolve().parent
ANCHOR_FILE = ROOT / "registers" / "interface_anchor_register_v001.json"
TOPOLOGY_FILE = ROOT / "registers" / "electrical_topology_v001.json"
OUTPUT_LAYER = ROOT / "generated" / "ng165_harness_routes_v001.usda"
PARENT_PATH = "/World/Engineering/HarnessRoutes"


def load_json(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    anchors_doc = load_json(ANCHOR_FILE)
    topology = load_json(TOPOLOGY_FILE)
    anchors = {
        (a["asset_key"], a["interface_id"]): a
        for a in anchors_doc.get("anchors", [])
    }
    stage = omni.usd.get_context().get_stage()
    if stage is None:
        raise RuntimeError("No USD stage is open in Kit.")
    if UsdGeom.GetStageUpAxis(stage) != UsdGeom.Tokens.y:
        raise RuntimeError("Expected Y-up stage; refusing implicit axis conversion.")
    meters_per_unit = UsdGeom.GetStageMetersPerUnit(stage)
    if abs(meters_per_unit - 0.01) > 1e-9:
        raise RuntimeError(
            f"Expected metersPerUnit=0.01 (centimetres); got {meters_per_unit}"
        )

    routes = []
    blocked = []
    for edge in topology.get("connections", []):
        if edge.get("domain") not in {"DC_POWER", "AC_POWER", "RS485", "MEASUREMENT_DATA"}:
            continue
        from_id, to_id = edge["from"], edge["to"]
        from_if, to_if = edge.get("endpoint_interfaces", [None, None])
        a = anchors.get((from_id, from_if))
        b = anchors.get((to_id, to_if))
        if not a or not b:
            blocked.append((edge["id"], "ANCHOR_RECORD_MISSING"))
            continue
        if a.get("state") != "VERIFIED" or b.get("state") != "VERIFIED":
            blocked.append((edge["id"], f"ANCHOR_STATE:{a.get('state')}->{b.get('state')}"))
            continue
        if not a.get("position_mm") or not b.get("position_mm"):
            blocked.append((edge["id"], "VERIFIED_ANCHOR_WITHOUT_POSITION"))
            continue
        routes.append((edge, a, b))

    # Do not produce an apparently complete harness when some routes are blocked.
    if blocked:
        report = {
            "status": "BLOCKED_NO_HARNESS_GEOMETRY_GENERATED",
            "route_count": len(topology.get("connections", [])),
            "approved_routes": len(routes),
            "blocked_routes": [{"connection_id": x, "reason": y} for x, y in blocked],
            "required_action": "Resolve exact OEM interfaces and populate verified anchors before generation."
        }
        report_path = OUTPUT_LAYER.with_suffix(".report.json")
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        raise RuntimeError(json.dumps(report, indent=2))

    OUTPUT_LAYER.parent.mkdir(parents=True, exist_ok=True)
    layer = Sdf.Layer.CreateNew(str(OUTPUT_LAYER))
    route_stage = Usd.Stage.Open(layer)
    UsdGeom.SetStageUpAxis(route_stage, UsdGeom.Tokens.y)
    UsdGeom.SetStageMetersPerUnit(route_stage, meters_per_unit)
    UsdGeom.Scope.Define(route_stage, "/World")
    UsdGeom.Scope.Define(route_stage, PARENT_PATH)
    for edge, a, b in routes:
        prim_path = Sdf.Path(PARENT_PATH + "/" + edge["id"])
        curve = UsdGeom.BasisCurves.Define(route_stage, prim_path)
        curve.CreateTypeAttr(UsdGeom.Tokens.linear)
        curve.CreateCurveVertexCountsAttr([2])
        # mm -> cm because stage units are centimetres.
        points = [Gf.Vec3f(*(float(v) / 10.0 for v in a["position_mm"])),
                  Gf.Vec3f(*(float(v) / 10.0 for v in b["position_mm"]))]
        curve.CreatePointsAttr(Vt.Vec3fArray(points))
        curve.CreateWidthsAttr(Vt.FloatArray([0.25, 0.25]))
        curve.CreateWrapAttr(UsdGeom.Tokens.nonperiodic)
        curve.GetPrim().CreateAttribute(
            "nomoyra:connectionId", Sdf.ValueTypeNames.String
        ).Set(edge["id"])
        curve.GetPrim().CreateAttribute(
            "nomoyra:domain", Sdf.ValueTypeNames.String
        ).Set(edge["domain"])
        curve.GetPrim().CreateAttribute(
            "nomoyra:fromAsset", Sdf.ValueTypeNames.String
        ).Set(edge["from"])
        curve.GetPrim().CreateAttribute(
            "nomoyra:toAsset", Sdf.ValueTypeNames.String
        ).Set(edge["to"])
    layer.Save()
    report = {
        "status": "HARNESS_ROUTES_GENERATED",
        "generated_routes": len(routes),
        "output_layer": str(OUTPUT_LAYER),
        "note": "Two-point centreline preview only; engineering route shaping, bend radius, separation, clamps and cable sizing still require design review."
    }
    OUTPUT_LAYER.with_suffix(".report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
