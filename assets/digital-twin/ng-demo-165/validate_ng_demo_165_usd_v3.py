#!/usr/bin/env python3
"""Read-only validator for NG-DEMO-165 v003 -> v002 -> v001 USD composition."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

HOLD = "HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED"
EXPECTED_EASTRON = {
    "METER-DC-PV-001": {
        "prim_path": "/World/Assets/DC_Meter_PV_Eastron_DCM230_2",
        "geometry_status": "LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED",
    },
    "METER-DC-BAT-001": {
        "prim_path": "/World/Assets/DC_Meter_Battery_Eastron_DCM230_2",
        "geometry_status": "LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED",
    },
}


def read_attr(prim: Any, name: str) -> Any:
    attr = prim.GetAttribute(name)
    return attr.Get() if attr and attr.IsValid() else None


def resolve_sublayer(root_layer: Any, authored: str, stage_dir: Path, Sdf: Any) -> Path:
    try:
        resolved = Sdf.ComputeAssetPathRelativeToLayer(root_layer, authored)
        if resolved and not resolved.startswith(("http://", "https://")):
            candidate = Path(resolved)
            return (candidate if candidate.is_absolute() else stage_dir / candidate).resolve()
    except Exception:
        pass
    candidate = Path(authored)
    return (candidate if candidate.is_absolute() else stage_dir / candidate).resolve()


def contains_layer(root_layer: Any, target: str, stage_dir: Path, Sdf: Any) -> bool:
    pending = [root_layer]
    visited: set[str] = set()
    while pending:
        layer = pending.pop()
        for authored in list(layer.subLayerPaths):
            resolved = resolve_sublayer(layer, authored, stage_dir, Sdf)
            if not resolved.is_file():
                continue
            if resolved.name.casefold() == target.casefold():
                return True
            marker = str(resolved).casefold()
            if marker in visited:
                continue
            visited.add(marker)
            child = Sdf.Layer.FindOrOpen(str(resolved))
            if child is not None:
                pending.append(child)
    return False


def visible_gprim_count(prim: Any, Usd: Any, UsdGeom: Any) -> int:
    count = 0
    for child in Usd.PrimRange(prim):
        if child == prim or not child.IsA(UsdGeom.Gprim):
            continue
        try:
            if UsdGeom.Imageable(child).ComputeVisibility(Usd.TimeCode.Default()) != UsdGeom.Tokens.invisible:
                count += 1
        except Exception:
            count += 1
    return count


def validate(stage_path: Path, manifest_path: Path) -> dict[str, Any]:
    try:
        from pxr import Sdf, Usd, UsdGeom
    except Exception as exc:
        raise RuntimeError(
            "No se pudo importar pxr. Usa el Python existente del proyecto que ejecuta los scripts USD."
        ) from exc
    if not stage_path.is_file():
        raise FileNotFoundError(f"No existe el stage: {stage_path}")
    if not manifest_path.is_file():
        raise FileNotFoundError(f"No existe el manifest reconciliado: {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = manifest.get("assets")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Manifest v003 sin lista assets válida")
    stage = Usd.Stage.Open(str(stage_path))
    if stage is None:
        raise RuntimeError("Usd.Stage.Open devolvió None")

    report: dict[str, Any] = {
        "validator": "NG-DEMO-165-USD-STRUCTURAL-READONLY-V3",
        "stage": str(stage_path),
        "manifest": str(manifest_path),
        "checks": [],
        "assets": [],
        "errors": [],
        "warnings": [],
    }

    def check(name: str, passed: bool, detail: str) -> None:
        report["checks"].append({"name": name, "passed": bool(passed), "detail": detail})
        if not passed:
            report["errors"].append(f"{name}: {detail}")

    meters = float(UsdGeom.GetStageMetersPerUnit(stage))
    axis = str(UsdGeom.GetStageUpAxis(stage))
    check("metersPerUnit", abs(meters - 0.01) <= 1e-9, f"esperado=0.01, observado={meters}")
    check("upAxis", axis == "Y", f"esperado=Y, observado={axis}")

    root = stage.GetRootLayer()
    direct = list(root.subLayerPaths)
    check(
        "v003_directly_sublayers_v002",
        any(Path(p.replace("\\", "/")).name == "ng_demo_165_engineering_assembly_v002.usda" for p in direct),
        f"sublayers_directos={direct}",
    )
    check(
        "preserves_v002_in_composition",
        contains_layer(root, "ng_demo_165_engineering_assembly_v002.usda", stage_path.parent, Sdf),
        "v003 debe componer v002",
    )
    check(
        "preserves_v001_transitively",
        contains_layer(root, "ng_demo_165_blockout_v001.usda", stage_path.parent, Sdf),
        "v003 -> v002 -> v001 debe conservar v001",
    )
    world = stage.GetPrimAtPath("/World")
    check("world_prim", bool(world) and world.IsValid(), "/World debe existir")

    expected_by_key = {
        entry.get("asset_key"): entry for entry in entries if isinstance(entry, dict)
    }
    seen: set[str] = set()
    for entry in entries:
        key, path = entry.get("asset_key"), entry.get("prim_path")
        if not key or not path:
            report["errors"].append(f"Manifest entry sin asset_key/prim_path: {entry!r}")
            continue
        if key in seen:
            report["errors"].append(f"asset_key duplicado: {key}")
        seen.add(key)

        prim = stage.GetPrimAtPath(path)
        valid = bool(prim) and prim.IsValid()
        actual_key = read_attr(prim, "nomoyra:assetKey") if valid else None
        geometry = read_attr(prim, "nomoyra:geometryStatus") if valid else None
        visible = visible_gprim_count(prim, Usd, UsdGeom) if valid else 0
        check(f"asset_exists:{key}", valid, f"prim_path={path}")
        check(f"asset_key:{key}", valid and actual_key == key, f"esperado={key}, observado={actual_key!r}")
        check(
            f"geometry_status:{key}",
            valid and isinstance(geometry, str) and bool(geometry.strip()),
            f"observado={geometry!r}",
        )
        if valid and visible == 0:
            report["warnings"].append(f"{key}: sin Gprim visibles; revisar viewport")
        asset_result = {
            "asset_key": key,
            "prim_path": path,
            "prim_valid": bool(valid),
            "asset_key_matches": actual_key == key,
            "geometry_status": geometry,
            "asset_id": read_attr(prim, "nomoyra:assetId") if valid else None,
            "visible_gprim_count": visible,
        }

        if key in EXPECTED_EASTRON:
            desired = EXPECTED_EASTRON[key]
            selection = read_attr(prim, "nomoyra:selectionStatus") if valid else None
            active = read_attr(prim, "nomoyra:activeInSystem") if valid else None
            included = read_attr(prim, "nomoyra:includedInCandidateConfiguration") if valid else None
            manifest_entry = expected_by_key.get(key, {})
            check(
                f"eastron_geometry_status:{key}",
                geometry == desired["geometry_status"]
                and manifest_entry.get("geometry_status") == desired["geometry_status"],
                f"esperado={desired['geometry_status']!r}, stage={geometry!r}, "
                f"manifest={manifest_entry.get('geometry_status')!r}",
            )
            check(
                f"eastron_hold_inactive:{key}",
                selection == HOLD and active is False
                and manifest_entry.get("selection_status") == HOLD
                and manifest_entry.get("active_in_system") is False,
                f"stage selection={selection!r}, active={active!r}; manifest "
                f"selection={manifest_entry.get('selection_status')!r}, "
                f"active={manifest_entry.get('active_in_system')!r}",
            )
            check(
                f"eastron_candidate_included:{key}",
                included is True
                and manifest_entry.get("included_in_candidate_configuration") is True,
                f"stage={included!r}, manifest="
                f"{manifest_entry.get('included_in_candidate_configuration')!r}",
            )
            asset_result.update({
                "selection_status": selection,
                "active_in_system": active,
                "included_in_candidate_configuration": included,
            })
        report["assets"].append(asset_result)

    report["manifest_metadata_reconciliation"] = manifest.get("metadata_reconciliation", {})
    report["summary"] = {
        "asset_count_manifest": len(entries),
        "asset_count_checked": len(report["assets"]),
        "assets_with_visible_geometry": sum(
            1 for item in report["assets"] if item["visible_gprim_count"] > 0
        ),
        "check_count": len(report["checks"]),
        "failed_checks": sum(1 for item in report["checks"] if not item["passed"]),
        "error_count": len(report["errors"]),
        "warning_count": len(report["warnings"]),
        "stage_meters_per_unit": meters,
        "stage_up_axis": axis,
        "root_layer": root.identifier,
        "sublayers": direct,
        "result": "PASS" if not report["errors"] else "FAIL",
    }
    return report


def main() -> int:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--stage",
        type=Path,
        default=here / "ng_demo_165_engineering_assembly_v003_metadata_fix.usda",
    )
    parser.add_argument("--manifest", type=Path, default=here / "asset_manifest_v003.json")
    args = parser.parse_args()
    try:
        report = validate(args.stage.resolve(), args.manifest.resolve())
    except Exception as exc:
        print(f"VALIDATION_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    return 0 if report["summary"]["result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
