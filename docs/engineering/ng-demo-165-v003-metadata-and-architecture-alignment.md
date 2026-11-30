# NG-DEMO-165 — V003 metadata reconciliation and UML 2 alignment

**Review:** 2026-11-29  
**Target branch:** feature/architecture-baseline-v0.2  
**Scope:** non-destructive USD metadata repair and implementation-status alignment against the supplied Nomoyra Grid Twin — UML 2 Component Wiring v1.0 reference.

## 1. Root cause

The local v003 patch failed before creating a USD layer. It required the local asset_manifest.json to already contain geometry_status = LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED. The owner's local copy instead has the historical value LEGACY_BLOCKOUT_REJECTED_FOR_12V_SYSTEM. The follow-on validator failed only because its expected v003 file did not exist. This is a manifest-version mismatch, not a USD composition failure.

The current remote feature-branch manifest already records the intended status for both DC meters: LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED, HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED, inactive, included in candidate configuration. The corrected patch accepts the known historical LEGACY_* status, normalizes the state in a separate manifest, and writes a USD override layer. It does not overwrite the local source manifest.

## 2. V003 outputs

Run patch_ng_demo_165_eastron_metadata_v003.py using the existing project Python with pxr. It creates two new files and refuses to overwrite either if it exists:

- ng_demo_165_engineering_assembly_v003_metadata_fix.usda
- asset_manifest_v003.json

Required composition:

v003_metadata_fix.usda → ng_demo_165_engineering_assembly_v002.usda → ng_demo_165_blockout_v001.usda

Only metadata is overridden on these two prims:

- /World/Assets/DC_Meter_PV_Eastron_DCM230_2 — METER-DC-PV-001
- /World/Assets/DC_Meter_Battery_Eastron_DCM230_2 — METER-DC-BAT-001

Expected attributes for both:

| Attribute | Value |
|---|---|
| nomoyra:geometryStatus | LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED |
| nomoyra:selectionStatus | HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED |
| nomoyra:activeInSystem | false |
| nomoyra:includedInCandidateConfiguration | true |

The meters remain candidate-layout placeholders only. This correction does not approve purchase, wiring, protocol maps or physical activation. Exact order code/revision, minimum voltage, auxiliary supply, shunt, wiring and Modbus map still require written OEM confirmation.

## 3. Preservation and safety

The patch preserves asset_manifest.json, v001 and v002; preserves prim paths and asset keys; does not alter geometry children or transforms; rejects duplicate keys, unexpected prim paths and any meter marked active; writes asset_manifest_v003.json; reopens and verifies the composed stage; and refuses to overwrite existing v003 outputs.

The v3 validator is read-only. It checks centimetre units, Y-up, direct v002 sublayering, transitive v001 preservation, manifest prims/asset keys, visible Gprim counts, and both Eastron HOLD/inactive/candidate-included states.

Five standard-library unit tests cover the historical label migration, preservation of unrelated manifest entries, and fail-closed handling for wrong prim paths, active meters and duplicate keys. These tests do not require pxr. Actual USD generation and composition still require execution in the owner's existing Python environment where pxr is available.

## 4. Execution

Place these three files together in assets/digital-twin/ng-demo-165/:

- patch_ng_demo_165_eastron_metadata_v003.py
- validate_ng_demo_165_usd_v3.py
- test_ng_demo_165_metadata_reconciliation.py

From the repository root, execute the patch and validator using the existing .venv Python. Run the standard-library tests with unittest discovery in the asset directory. If pxr cannot be imported, do not install another USD distribution or change the project environment; use the same Python interpreter that successfully ran the v002 builder.

## 5. UML 2 Component Wiring v1.0 — interpretation

The supplied diagram is a target/reference architecture for the wider Nomoyra Grid Twin product. It is not evidence that every depicted component is implemented or commissioned in NG-DEMO-165. It aligns with the editable PlantUML sources already in diagrams/architecture/:

- nomoyra-system-context.puml: system boundary, physical/OT, edge, data platform, Twin Core/EMS, 3D experiences and command safety boundary.
- nomoyra-data-and-command-planes.puml: telemetry/data plane separated from supervised command flow, with OEM/BMS local authority and rejection on stale or unknown state.

### Implementation mapping at this review

| Diagram area | Repository mapping | Evidence and limit |
|---|---|---|
| 01 Edge & acquisition | services/edge-runtime, services/esp32-node, services/weather-ingestion | Synthetic MeasurementEvent/outbox/MQTT gateway and firmware/weather work exist. Physical Modbus/CAN device drivers and OEM maps are not validated. |
| 02 Data & services | services/platform-api, canonical schemas, PostgreSQL/Alembic, Grafana SQL/infra | Platform API and database vertical slice exist with tests. Real IdP/browser E2E, physical ingest and production Grafana deployment are separate acceptance gates. |
| 03 Twin Core & EMS | services/twin-core | SystemEnergyBalance v0.1 exists and has CI. It is a balance kernel, not full PV/BESS component physics, forecasting, optimization or supervisory-control implementation. |
| 04 Runtime 3D | assets/scenes, assets/digital-twin/ng-demo-165, Kit/streaming configuration | OpenUSD stages and WebRTC client exist. A complete NG-DEMO-165 Kit extension consuming Twin Core/API telemetry has not been demonstrated. |
| 05 Remote access | apps/platform-web, apps/omniverse-streaming | Platform read-only console and Kit WebRTC viewer are separate apps. WebRTC transports the rendered session; it is not the OT telemetry or command bus. |
| Engineering authoring | diagrams and CAD/ECAD/USD pipeline documents | Authoring tools/formats are workflow dependencies, not runtime services. An FMU or CAD artifact is not automatically a validated operational model. |
| Supervised BESS/PCS command | command-plane architecture and contracts | Architectural target only. No physical writes are enabled for this NG-DEMO-165 work; RBAC, limits, interlocks, expiry, ACK/feedback, audit and HIL/FAT/SAT remain independent gates. |

### NG-DEMO-165 boundary

NG-DEMO-165 remains an off-grid 12.8 V nominal solar demonstration. The generalized BESS/PCS control block in the UML reference must not be read as an enabled control path for this bench. The current Kit integration remains read-only/offline-first, with SIMULATED state acceptable for a virtual demonstration. Physical data and control require separate protocol, safety and validation evidence.

## 6. Acceptance state

- v001: conceptual blockout; preserve untouched.
- v002: locally generated engineering assembly; previous structural validator found nine manifest assets with geometry, correct units and Y-up. The two DCM230 prims retained a stale geometry label and lacked candidate-included metadata.
- v003: corrected scripts are versioned; local generation/validation still requires execution on the owner's machine.
- Visual acceptance in Kit remains pending a screenshot of the opened v003 stage, Stage tree and Console.
- Physical validation, commissioning and command control are not claimed.
