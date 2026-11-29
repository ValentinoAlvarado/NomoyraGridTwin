# NGEP-1 — Nomoyra Geometry Evidence & Reconstruction Protocol

**Version:** 1.0 · **Scope:** CAD/STEP/IGES/OpenUSD asset acquisition and reconstruction.

## 1. Operating rule

Every digital-twin asset gets usable 3D geometry. Missing OEM CAD never blocks virtual engineering. A substitute must carry an evidence class, source, units, datum, limits and hash. Never disguise a proxy as OEM CAD or invent a connector, hole, terminal pitch, clearance or internal component.

## 2. Evidence classes

| Class | Definition | Evidence required | Allowed use |
|---|---|---|---|
| G0 OEM_EXACT | Exact manufacturer CAD | Full order code/revision, OEM file/source, SHA-256, reuse rights | Exact geometry integration after revision/license check |
| G1 LIBRARY_EXACT | Exact third-party part CAD | Exact MPN, traceable provider, dimensions checked to OEM drawing, license | Integration after review |
| G2 DRAWING_RECONSTRUCTION | Parametric reconstruction from dimensioned drawing | Drawing revision, datums, dimensional table, tolerances, source hash | Mechanical development; manufacturing only after critical-interface review |
| G3 MEASURED_RECONSTRUCTION | Model of an inspected physical unit | Full nameplate/serial/revision, calibrated instrument, measurement plan, raw measurements, photos, uncertainty | Unit-specific integration after independent verification |
| G4 ENVELOPE_ONLY | Proven outer envelope only | Source dimensions X/Y/Z, provenance and unresolved-feature list | Space claim, selection, early layout and scene composition |
| G5 CONCEPT_ONLY | Proposed/unfrozen equipment | Explicit concept status and decision list | Concept layout and requirements capture only |

Evidence class is per asset revision/file, not per manufacturer. G4 and G5 are not fabrication models.

## 3. Search ladder

1. OEM portal: exact full SKU, suffix, hardware revision; search STEP/STP, IGES/IGS, Parasolid, SAT, 3D PDF, DXF and dimensional drawings.
2. OEM technical support: RFQ for STEP/IGES, dimensioned drawing, mounting/terminal/connector coordinates, revision and redistribution terms.
3. Authorized distributor CAD portals: TraceParts, CADENAS/PartCommunity, 3Dfindit, DigiKey CAD, Mouser CAD, SnapEDA and Ultra Librarian. Verify exact MPN and license.
4. Community libraries: only with traceability, version, dimensions and license; otherwise classify G4/G5.
5. G2 reconstruction: use FreeCAD/CadQuery from an official dimensioned drawing. Unknown features are omitted or marked unplaced.
6. G3 reconstruction: inspect the physical unit with calibrated measuring equipment; record raw values, uncertainty, photos and serial/revision.
7. G4 fallback: produce exact external envelope; connector zones remain unplaced/unknown.
8. G5 fallback: produce a concept envelope with NOT_RELEASED; no procurement/fabrication claims.

## 4. Required per-asset record

- STEP neutral geometry in millimetres.
- Native parametric authoring source (FCStd, CadQuery or KiCad) and build-tool version.
- assetKey, manufacturer, model, complete order code, hardware revision and evidence class.
- Datum, axis convention, overall dimensions, per-feature tolerances and source-document revision.
- Source URL and SHA-256; generated STEP SHA-256.
- unverified_features[] and interface_zones[].
- Interface-state enum: VERIFIED, APPROXIMATE, UNPLACED, HOLD, NOT_APPLICABLE.
- Independent validation: file readability, B-rep validity, solid count where relevant, bounding box, hash and visual inspection.
- Source/license note; public download does not imply redistribution rights.

## 5. Datum and axis

Keep raw dimensions in millimetres. Assign a stable origin and principal mounting face. The Nomoyra USD stage is Y-up with metersPerUnit=0.01. CAD-to-USD conversion must explicitly handle source units and axes; never correct a disagreement by stretching geometry. Preserve original vendor CAD unchanged and import it as a referenced source asset.

## 6. Version and acceptance gates

| Gate | Minimum evidence | Allowed use |
|---|---|---|
| V0 View | Valid STEP, hash, source class, rough bbox | Inspect and select |
| V1 Layout | Envelope/orientation, assetKey, rough placement | Space claim and concept layout |
| V2 Mechanical integration | Critical mounting, terminals/connectors, covers, service envelope, cable direction and clearances verified | Detailed assembly and harness development |
| V3 Fabrication release | G0/G1 or complete G3 plus critical tolerances, materials/process, drawings, BOM and engineering approval | Manufacture/procure |

G4/G5 never pass V2/V3. Assembly acceptance is capped by the lowest evidence gate of its fit- or safety-critical parts.

## 7. OpenUSD digital thread

Keep existing assetKey and prim path stable. Import CAD as a child/reference under the asset prim and use a versioned USD layer (v004); do not overwrite v001/v002/v003. Add metadata such as nomoyra:geometryEvidenceClass, nomoyra:sourceCadSha256, nomoyra:generatedCadSha256, nomoyra:geometryRevision, nomoyra:geometryAcceptanceGate, nomoyra:unverifiedFeatures and nomoyra:interfaceState.

Use NVIDIA AIF Pipeline Samples where compatible: CAD conversion, validation, optimization, metadata and connection points. Do not build a second STEP parser. USD is scene representation, not the operational telemetry database.

## 8. NG-DEMO-165 status at release

- PV CSUN165-36M: G4, third-party published envelope; actual nameplate/revision still required.
- EPEVER XTRA2210N-XDS2: G2/G4 family dimension source; exact suffix/revision and interface dimensions pending.
- LiTech LP12100GB001: G4 external envelope; terminal/BMS details pending.
- EPEVER IP500-12-Plus: G4 manual envelope; mounting/port coordinates pending.
- Eastron DCM230 PV and battery: G4 family envelope; HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED, inactive, candidate-included.
- SDM120-M MID: G4 family envelope; exact MID revision drawing pending.
- NG-DAQ-S3-R1 and resistive load bank: G5 concepts; no frozen PCB/BOM/thermal design.
- ESP32-S3-WROOM-1-N16R8: delivered STEP is a dimensional proxy; official Espressif STEP is listed for direct OEM download and must replace proxy only after revision/hash/license check.
- DIN rail: standard nominal profile; length/material/MPN assumptions remain.
- Backplate and full assembly: G5 layout study, not checked for collision, cable routes, service access or thermal clearances.

## 9. Absolute prohibitions

A dimensioned envelope is not complete OEM CAD. A visually detailed proxy is not dimensional proof. STEP validity is not fit validation. A static USD stage is not a connected twin. A connected twin is not a physically calibrated twin. A working scene does not authorize BESS/PCS commands.
