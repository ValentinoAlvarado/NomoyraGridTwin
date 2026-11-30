# NG-DEMO-165 — CAD / STEP package

**Package:** NG-DEMO-165-CAD-RECONSTRUCTION-PACKAGE · **Units:** mm · **Axis:** X width/long axis, Y vertical, Z depth.

## Contents

- step/01–step/09: nine NG-DEMO-165 assets plus a separate ESP32-S3-WROOM-1-N16R8 dimensional proxy.
- step/10: TS35 x 7.5 DIN rail layout reference, length 400 mm.
- step/11: 1000 x 900 x 25 mm backplate layout envelope inherited from v001.
- step/12: assembly layout study using v001 translations; not collision-checked or fabrication-ready.
- build_ng_demo_165_cad_package.py: CadQuery parametric source.
- validate_step_package.py: OpenCascade STEP/B-rep/bounds/hash validator.
- registers/asset_geometry_register.json and STEP_DELIVERY_MANIFEST.csv: source, evidence class, bounds, unknowns and SHA-256.
- registers/cad_to_usd_import_plan.json and interface_register.json: mapping to stable USD prim paths and interface uncertainty.
- docs/NGEP-1_Nomoyra_Geometry_Evidence_Protocol.md: controlled OEM search/reconstruction/acceptance method.
- DOWNLOAD_OEM_ESP32_STEP.ps1: Windows downloader for the official Espressif STEP; refuses to overwrite an existing file.

## Engineering limits

This package is complete as an initial geometry hand-off, not as a finished or fabrication-released digital twin. Except for the separately linked OEM STEP that may replace the ESP32 proxy, delivered assets are parametric reconstructions, envelope models or concepts classified under NGEP-1. They enable STEP import, layout iteration, semantic mapping and development of the remaining twin layers. They do not prove terminal positions, connector pinouts, mounting-hole patterns, airflow, cable bend radii or electrical/thermal safety clearances.

Two DCM230 meter models remain HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED, inactive and candidate-included. No purchase, wiring or activation is approved. NG-DAQ and load bank remain G5 concept geometry; no BOM, PCB release, thermal rating or protection design is implied.

## Known import exception

The EPEVER MPPT STEP is oriented to the family mechanical drawing: X=158 mm width, Y=217 mm height, Z=56.5 mm depth. The legacy v001 proxy stores X=217, Y=158, Z=56.5. Do not stretch or silently rotate the STEP. Inspect it in Kit and resolve the child transform explicitly in v004.

## Use

Open individual STEP files in FreeCAD or import with NVIDIA CAD Converter/AIF Pipeline. For the whole bench, open step/12_NG-DEMO-165_Assembly_Layout_Study.step. Compare the file hash and evidence class in the register before replacing a USD prim. Preserve stable assetKey and prim paths; import as child geometry under v003 in a new v004 layer.

## Rebuild

The GitHub workflow installs CadQuery 2.8.0 in an isolated runner, generates the STEP files and register, reimports every file through OpenCascade, checks B-rep/bounds/SHA-256, then commits generated deliverables to the feature branch. Do not install CadQuery into Nomoyra's Torch/CUDA project .venv.

## Open the STEP assembly directly from PyCharm

Run `launch_ng_demo_165_from_pycharm.ps1` using the instructions in `docs/KIT_OPEN_FROM_PYCHARM.md`. It launches the existing `source/apps/nomoyra.grid_twin.kit` application through `repo.bat`, enables `omni.kit.converter.hoops_core`, converts the STEP assembly to a temporary USD preview and opens that USD in the Kit viewport. The Kit-side Python script must execute inside Kit's embedded interpreter, not the project `.venv`.
