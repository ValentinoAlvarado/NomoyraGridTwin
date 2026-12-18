#!/usr/bin/env python3
"""Create NG-DEMO-165 v003 and a reconciled manifest without overwriting sources.

Accepts the known historical local manifest label
LEGACY_BLOCKOUT_REJECTED_FOR_12V_SYSTEM and normalizes it to the current HOLD
decision. Preserves asset_manifest.json, v001 and v002.
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
V001_NAME = "ng_demo_165_blockout_v001.usda"
V002 = HERE / "ng_demo_165_engineering_assembly_v002.usda"
SOURCE_MANIFEST = HERE / "asset_manifest.json"
OUTPUT_STAGE = HERE / "ng_demo_165_engineering_assembly_v003_metadata_fix.usda"
OUTPUT_MANIFEST = HERE / "asset_manifest_v003.json"

HOLD = "HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED"
GEOMETRY_STATUS = "LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED"
EXPECTED: dict[str, dict[str, Any]] = {
    "METER-DC-PV-001": {
        "prim_path": "/World/Assets/DC_Meter_PV_Eastron_DCM230_2",
        "geometry_status": GEOMETRY_STATUS,
        "selection_status": HOLD,
        "active_in_system": False,
        "included_in_candidate_configuration": True,
    },
    "METER-DC-BAT-001": {
        "prim_path": "/World/Assets/DC_Meter_Battery_Eastron_DCM230_2",
        "geometry_status": GEOMETRY_STATUS,
        "selection_status": HOLD,
        "active_in_system": False,
        "included_in_candidate_configuration": True,
    },
}
ACCEPTED_SELECTION_STATES = {
    None, "", HOLD, "REJECTED_FOR_12V_SYSTEM",
    "REJECTED_FOR_12V_DC_VOLTAGE_MEASUREMENT",
}
WARNING = (
    "Legacy DCM230 envelope retained for candidate-layout context only. "
    "Selection remains HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED and the meter "
    "is inactive. Reconcile the exact full order code/revision, measurement "
    "range, auxiliary supply, shunt, wiring and Modbus map with Eastron in writing. "
    "Do not purchase or wire this meter before confirmation."
)
CANDIDATE = (
    "DCM230 family candidate only; exact full order code and revision unresolved. "
    "No purchase or wiring approval is implied."
)


def reconcile_manifest(source: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Return a copy with canonical Eastron metadata; source is never mutated."""
    result = copy.deepcopy(source)
    assets = result.get("assets")
    if not isinstance(assets, list) or not assets:
        raise ValueError("asset_manifest.json no contiene una lista assets válida")

    by_key: dict[str, dict[str, Any]] = {}
    for entry in assets:
        if isinstance(entry, dict) and entry.get("asset_key"):
            key = entry["asset_key"]
            if key in by_key:
                raise ValueError(f"asset_key duplicado en manifest: {key}")
            by_key[key] = entry

    audit = []
    for key, desired in EXPECTED.items():
        entry = by_key.get(key)
        if entry is None:
            raise ValueError(f"Manifest sin activo requerido: {key}")
        if entry.get("prim_path") != desired["prim_path"]:
            raise ValueError(
                f"prim_path inesperado para {key}: {entry.get('prim_path')!r}; "
                f"esperado {desired['prim_path']!r}"
            )

        previous = {
            field: entry.get(field) for field in (
                "geometry_status", "selection_status", "active_in_system",
                "included_in_candidate_configuration",
            )
        }
        old_geometry = previous["geometry_status"]
        if not isinstance(old_geometry, str) or not old_geometry.startswith("LEGACY_"):
            raise ValueError(
                f"Estado geométrico no reconocible para {key}: {old_geometry!r}; "
                "no se modificará un activo que no esté clasificado como legacy."
            )
        if previous["selection_status"] not in ACCEPTED_SELECTION_STATES:
            raise ValueError(
                f"selection_status inesperado para {key}: {previous['selection_status']!r}"
            )
        if previous["active_in_system"] not in (None, False):
            raise ValueError(f"{key} figura activo en el manifest; se aborta.")

        entry.update({
            "geometry_status": desired["geometry_status"],
            "selection_status": desired["selection_status"],
            "active_in_system": False,
            "included_in_candidate_configuration": True,
            "candidate_variant": CANDIDATE,
            "source_note": (
                "Historical DCM230 envelope retained as a candidate-layout placeholder. "
                "The 2024 family datasheet and 2025 model-specific manual do not establish "
                "the exact same SKU. Do not procure or wire until Eastron confirms full "
                "order code, minimum voltage, auxiliary supply, shunt, wiring and Modbus map."
            ),
            "next_action": (
                "HOLD purchase and wiring. Obtain written Eastron confirmation of full "
                "order code, revision, voltage-input minimum, auxiliary supply, shunt, "
                "corrected wiring and exact Modbus manual."
            ),
        })
        audit.append({"asset_key": key, "previous": previous, "reconciled": desired})

    result["status"] = "CONCEPTUAL_BLOCKOUT_WITH_EASTRON_VARIANT_HOLD"
    result["metadata_reconciliation"] = {
        "revision": "v003",
        "source_manifest": SOURCE_MANIFEST.name,
        "scope": "Eastron DCM230 metadata only; no geometry or source assets changed",
        "changed_asset_keys": [item["asset_key"] for item in audit],
        "audit": audit,
        "decision": (
            "Both historical DCM230 envelope prims remain in the candidate configuration "
            "but inactive and on HOLD pending exact OEM variant reconciliation. The family "
            "is not blanket-rejected; neither prim is approved for purchase or wiring."
        ),
    }
    return result, audit


def set_custom(prim: Any, name: str, type_name: Any, value: Any) -> None:
    attr = prim.GetAttribute(name)
    if not attr or not attr.IsValid():
        attr = prim.CreateAttribute(name, type_name, True)
    if not attr.Set(value):
        raise RuntimeError(f"No se pudo establecer {name}={value!r}")


def main() -> int:
    for path in (V002, SOURCE_MANIFEST):
        if not path.is_file():
            raise FileNotFoundError(f"No existe el insumo requerido: {path}")
    for path in (OUTPUT_STAGE, OUTPUT_MANIFEST):
        if path.exists():
            raise FileExistsError(
                f"No se sobrescribe una salida existente: {path}. "
                "Inspecciónala y crea otra revisión si corresponde."
            )

    source_manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    reconciled_manifest, audit = reconcile_manifest(source_manifest)

    try:
        from pxr import Sdf, Usd
    except Exception as exc:
        raise RuntimeError(
            "No se pudo importar pxr. Usa el Python existente del proyecto que ya ejecuta USD; "
            "no instales otro entorno ni cambies dependencias."
        ) from exc

    source_stage = Usd.Stage.Open(str(V002))
    if source_stage is None:
        raise RuntimeError("No se pudo abrir v002 con pxr.Usd")

    for key, desired in EXPECTED.items():
        prim = source_stage.GetPrimAtPath(desired["prim_path"])
        if not prim or not prim.IsValid():
            raise ValueError(f"Prim ausente en v002: {desired['prim_path']}")
        asset_key = prim.GetAttribute("nomoyra:assetKey").Get()
        active_attr = prim.GetAttribute("nomoyra:activeInSystem")
        active = active_attr.Get() if active_attr and active_attr.IsValid() else None
        selection_attr = prim.GetAttribute("nomoyra:selectionStatus")
        selection = selection_attr.Get() if selection_attr and selection_attr.IsValid() else None
        if asset_key != key:
            raise ValueError(f"assetKey inesperado en {desired['prim_path']}: {asset_key!r}")
        if active not in (None, False):
            raise ValueError(f"{key} figura activo en v002; se aborta.")
        if selection not in ACCEPTED_SELECTION_STATES:
            raise ValueError(f"selectionStatus inesperado en v002 para {key}: {selection!r}")

    created_stage = False
    try:
        root_layer = Sdf.Layer.CreateNew(str(OUTPUT_STAGE))
        if root_layer is None:
            raise RuntimeError(f"No se pudo crear la capa: {OUTPUT_STAGE}")
        created_stage = True
        root_layer.subLayerPaths = [V002.name]
        root_layer.comment = (
            "NG-DEMO-165 v003 metadata-only Eastron reconciliation; "
            "composes v002 -> v001."
        )
        stage = Usd.Stage.Open(root_layer)
        if stage is None:
            raise RuntimeError("No se pudo abrir la nueva capa v003")
        stage.SetEditTarget(root_layer)

        for key, desired in EXPECTED.items():
            prim = stage.OverridePrim(desired["prim_path"])
            if not prim or not prim.IsValid():
                raise RuntimeError(f"No se pudo crear override para {key}")
            set_custom(prim, "nomoyra:geometryStatus", Sdf.ValueTypeNames.String,
                       desired["geometry_status"])
            set_custom(prim, "nomoyra:selectionStatus", Sdf.ValueTypeNames.String,
                       desired["selection_status"])
            set_custom(prim, "nomoyra:activeInSystem", Sdf.ValueTypeNames.Bool, False)
            set_custom(prim, "nomoyra:includedInCandidateConfiguration",
                       Sdf.ValueTypeNames.Bool, True)
            set_custom(prim, "nomoyra:candidateVariant", Sdf.ValueTypeNames.String, CANDIDATE)
            set_custom(prim, "nomoyra:warning", Sdf.ValueTypeNames.String, WARNING)

        root_layer.Save()
        verification = Usd.Stage.Open(str(OUTPUT_STAGE))
        if verification is None:
            raise RuntimeError("v003 se guardó pero no pudo reabrirse")

        for key, desired in EXPECTED.items():
            prim = verification.GetPrimAtPath(desired["prim_path"])
            actual = {
                "assetKey": prim.GetAttribute("nomoyra:assetKey").Get(),
                "geometryStatus": prim.GetAttribute("nomoyra:geometryStatus").Get(),
                "selectionStatus": prim.GetAttribute("nomoyra:selectionStatus").Get(),
                "activeInSystem": prim.GetAttribute("nomoyra:activeInSystem").Get(),
                "includedInCandidateConfiguration": prim.GetAttribute(
                    "nomoyra:includedInCandidateConfiguration"
                ).Get(),
            }
            expected = {
                "assetKey": key,
                "geometryStatus": GEOMETRY_STATUS,
                "selectionStatus": HOLD,
                "activeInSystem": False,
                "includedInCandidateConfiguration": True,
            }
            if actual != expected:
                raise RuntimeError(
                    f"Verificación USD falló para {key}: actual={actual!r}, esperado={expected!r}"
                )

        layers = [layer.realPath or layer.identifier for layer in verification.GetLayerStack()]
        layer_names = [Path(str(path).replace("\\", "/")).name for path in layers]
        if V002.name not in layer_names or V001_NAME not in layer_names:
            raise RuntimeError(f"Cadena de capas incompleta: {layer_names!r}")

        OUTPUT_MANIFEST.write_text(
            json.dumps(reconciled_manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps({
            "result": "CREATED_AND_REOPENED",
            "stage": str(OUTPUT_STAGE),
            "manifest": str(OUTPUT_MANIFEST),
            "layer_stack": layer_names,
            "patched_assets": [item["asset_key"] for item in audit],
            "source_manifest_modified": False,
            "v002_modified": False,
            "v001_modified": False,
            "geometry_modified": False,
            "manifest_reconciliation": audit,
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception:
        if created_stage and OUTPUT_STAGE.exists():
            try:
                OUTPUT_STAGE.unlink()
            except OSError:
                pass
        if OUTPUT_MANIFEST.exists():
            try:
                OUTPUT_MANIFEST.unlink()
            except OSError:
                pass
        raise


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"V003_PATCH_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(2)
