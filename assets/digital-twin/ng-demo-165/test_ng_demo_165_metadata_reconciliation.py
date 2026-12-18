from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

SCRIPT = Path(__file__).with_name("patch_ng_demo_165_eastron_metadata_v003.py")
spec = importlib.util.spec_from_file_location("metadata_v003", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)


class ReconcileManifestTests(unittest.TestCase):
    def manifest(self):
        return {
            "schema_version": "0.4",
            "system_profile": "NG-DEMO-165",
            "assets": [
                {
                    "asset_key": "METER-DC-PV-001",
                    "prim_path": "/World/Assets/DC_Meter_PV_Eastron_DCM230_2",
                    "geometry_status": "LEGACY_BLOCKOUT_REJECTED_FOR_12V_SYSTEM",
                    "active_in_system": False,
                },
                {
                    "asset_key": "METER-DC-BAT-001",
                    "prim_path": "/World/Assets/DC_Meter_Battery_Eastron_DCM230_2",
                    "geometry_status": "LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED",
                    "selection_status": "HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED",
                    "active_in_system": False,
                    "included_in_candidate_configuration": True,
                },
                {"asset_key": "PV-MODULE-001", "prim_path": "/World/Assets/PV_Module_Csun165_36M"},
            ],
        }

    def test_repairs_historical_rejected_label_and_missing_fields(self):
        original = self.manifest()
        repaired, audit = module.reconcile_manifest(original)
        self.assertEqual(len(audit), 2)
        self.assertEqual(
            original["assets"][0]["geometry_status"],
            "LEGACY_BLOCKOUT_REJECTED_FOR_12V_SYSTEM",
        )
        for asset in repaired["assets"][:2]:
            self.assertEqual(asset["geometry_status"], module.GEOMETRY_STATUS)
            self.assertEqual(asset["selection_status"], module.HOLD)
            self.assertIs(asset["active_in_system"], False)
            self.assertIs(asset["included_in_candidate_configuration"], True)

    def test_refuses_wrong_prim_path(self):
        source = self.manifest()
        source["assets"][0]["prim_path"] = "/World/Wrong"
        with self.assertRaisesRegex(ValueError, "prim_path inesperado"):
            module.reconcile_manifest(source)

    def test_refuses_active_meter(self):
        source = self.manifest()
        source["assets"][0]["active_in_system"] = True
        with self.assertRaisesRegex(ValueError, "figura activo"):
            module.reconcile_manifest(source)

    def test_refuses_duplicate_asset_keys(self):
        source = self.manifest()
        source["assets"].append(dict(source["assets"][0]))
        with self.assertRaisesRegex(ValueError, "asset_key duplicado"):
            module.reconcile_manifest(source)

    def test_preserves_other_assets_and_top_level_metadata(self):
        source = self.manifest()
        repaired, _ = module.reconcile_manifest(source)
        self.assertEqual(repaired["schema_version"], source["schema_version"])
        self.assertEqual(repaired["assets"][2], source["assets"][2])
        self.assertEqual(len(repaired["assets"]), len(source["assets"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
