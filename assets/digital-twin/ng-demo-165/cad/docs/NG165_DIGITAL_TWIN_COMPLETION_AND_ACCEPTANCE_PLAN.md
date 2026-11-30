# NG-DEMO-165 — Digital Twin Completion & Acceptance Plan

**Target:** complete, auditable, engineering-grade digital twin for the 12.8 V nominal standalone PV demonstrator.  
**Current branch:** `feature/ng-demo-165-infrastructure-v004`  
**Current status:** engineering baseline and functional topology defined; not a completed or commissioned twin.

## 1. Definition of done

The project is complete only when all gates below pass and the evidence bundle is reproducible.

1. **Mechanical master:** exact asset identity/revision, native parametric CAD source, assembly constraints, mounting hardware, service clearances, enclosure/backplate, DIN rails, cable ducts, glands, covers, labels, access and collision checks.
2. **Electrical master:** reviewed single-line diagram, detailed schematics, protective devices, conductor schedule, grounding/bonding design, isolation, terminal plan, connector pinouts, wire labels and approved BOM. Ratings are calculated from exact equipment data and applicable standards; none are guessed.
3. **Harness:** every power, measurement and communication connection has source/destination, terminal IDs, conductor/cable MPN, cross-section, insulation rating, color, length, route, bend radius, protection, segregation and evidence. 3D routes are generated only from verified interface anchors.
4. **Simulation:** calibrated/traceable PV, battery, MPPT, inverter, load, thermal and measurement models; test cases include irradiance/temperature changes, SOC range, charge/discharge limits, overload, faults and sensor failures. Model assumptions and residual errors are recorded.
5. **DAQ/firmware:** released NG-DAQ PCB and BOM, schematic/ERC/DRC, power/isolation design, firmware source, protocol maps, sampling rates, timestamps, calibration and watchdog/fail-safe behavior.
6. **Digital thread:** stable `assetKey` and USD prim paths; CAD revision/hash, evidence class, interface state, simulation model, telemetry tags, alarm limits, source timestamps and calibration status linked to each asset.
7. **Runtime twin:** Nomoyra exposes topology, live/historical telemetry, simulated-vs-measured separation, alarm/event history, operating modes, model status and data quality. No control writes to BESS/PCS are enabled without separate safety validation and authorization.
8. **Verification:** CAD/STEP/USD integrity; assembly collision and access checks; electrical review; simulation validation against test data; DAQ calibration; end-to-end integration tests; commissioning procedure and signed safety review.
9. **Handover:** source files, native CAD, STEP/USD, schematics, PCB, firmware, models, BOM, harness schedule, test results, software versions, license inventory, build instructions and reproducible release tag.

## 2. Work packages and tools

| Work package | Authoritative source/tool | Exchange/integration |
|---|---|---|
| Parametric mechanical CAD and assembly | Siemens Designcenter (NX family) | STEP AP242, JT where supported, native CAD retained |
| Mechanical FEA and thermal analysis | Siemens Simcenter 3D | Solver decks/results, reviewed reports |
| Power electronics | Siemens Simcenter PSIM | Model files, parameter sets, waveforms, reports |
| Multidomain system model | Simcenter Amesim or Simscape as selected | FMU where supported, CSV/HDF5 results |
| Electrical schematics and harness documentation | EPLAN or AutoCAD Electrical (choose one master) | PDF, DWG/DXF, netlist, terminal and wire reports |
| DAQ PCB | KiCad | Native project, Gerbers, drill, BOM, ERC/DRC |
| USD scene and visualization | NVIDIA Omniverse Kit/OpenUSD | USD layers, references, variants, materials |
| Twin semantics/runtime | Nomoyra Grid Twin | Versioned schemas, asset graph, telemetry/event APIs |
| Source and verification | Git + CI | Build logs, hashes, test reports, signed release |

**No software license is assumed.** Record the exact installed product, edition, build, modules, educational/commercial restrictions and file-transfer compatibility before choosing the authoritative authoring tool.

## 3. Ordered execution

### WP0 — Freeze baseline and evidence
- Preserve v001/v002/v003 and existing asset keys/prim paths.
- Record physical equipment nameplates, full order codes, hardware revisions, serials where appropriate and photo evidence.
- Resolve the MPPT axis discrepancy from original CAD/drawing; do not stretch geometry.
- Acquire OEM CAD or dimensioned drawings under NGEP-1.

### WP1 — Mechanical assembly
- Rebuild the backplate/enclosure from a dimensioned design, not a generic plane.
- Place devices using verified mounting datums and hardware.
- Add DIN rails, end-stops, brackets, ducts, glands, protective covers and service access.
- Model cable ducts and harnesses only after terminal anchors and bend constraints are verified.
- Run interference, clearance, mass-property and thermal-boundary reviews.
- Release native Designcenter files plus neutral STEP AP242 and review snapshots.

### WP2 — Electrical design
- Freeze system ratings and operating envelope from exact OEM documents.
- Calculate PV string limits, MPPT input/output current, battery charge/discharge limits, inverter DC current, conductor ampacity/voltage drop, protection coordination and fault interruption.
- Select DC/AC disconnects, fuses/breakers, busbars, terminals, grounding/bonding and enclosure ratings.
- DCM230 meters remain on HOLD until exact SKU, shunt and wiring variant are reconciled.
- Release schematics, netlist, terminal plan, wire schedule and reviewed BOM.

### WP3 — Simulation
- Build component models from manufacturer curves/parameters and measured validation data.
- Model PV I-V/P-V behavior versus irradiance and temperature.
- Model battery SOC, voltage, internal resistance, BMS current/temperature limits and aging assumptions.
- Model MPPT/control behavior at the level supported by available evidence.
- Model inverter efficiency, output limits and thermal derating.
- Validate predicted values against controlled bench measurements; quantify error.

### WP4 — DAQ and firmware
- Freeze sensor/channel list, analog front ends, isolation, power tree and connectors.
- Complete NG-DAQ schematic/PCB and manufacturing outputs.
- Implement firmware, protocol drivers, timestamping, buffering, data-quality flags and safe failure behavior.
- Calibrate voltage/current/temperature channels against traceable references.
- Do not assume BMS/MPPT register maps without exact vendor documentation.

### WP5 — USD and runtime integration
- Keep CAD as geometry master; use USD as scene/integration representation.
- Preserve stable `assetKey` and prim paths. Import new geometry as versioned child/reference layers.
- Bind each asset to electrical nodes, interfaces, simulation model IDs, telemetry tags and evidence metadata.
- Implement topology graph, telemetry ingestion, historical storage, alarm/event model and dashboard.
- Distinguish MEASURED, SIMULATED, ESTIMATED and MISSING values in schema and UI.
- Keep operational writes disabled until an explicit safety case is approved.

### WP6 — Verification and release
- Run automated geometry, topology, schema, API, firmware, model and end-to-end tests.
- Perform controlled commissioning only after electrical and safety review.
- Deliver reproducible build scripts, exact source revisions, hashes, software inventory, CAD, diagrams, models, test reports and release notes.

## 4. Current blockers (not to be fabricated)
- Exact physical nameplate/revision and full OEM CAD/dimensioned drawings for major equipment.
- Verified terminal/connector positions and pinouts for PV, MPPT, battery, inverter and meters.
- Exact DCM230 order code and shunt/wiring variant (HOLD).
- SDM120-M MID exact order code and terminal drawing.
- Released NG-DAQ-S3-R1 PCB, BOM, isolation and connector layout.
- Load-bank resistor MPNs, ratings, duty cycle, thermal design, airflow and guards.
- Backplate material, hole pattern, enclosure, grounding and mounting hardware.
- Measured validation datasets and calibration certificates.
- Exact Siemens product editions/modules and license terms available to the project.

## 5. Safety and scope

This is a standalone 12.8 V nominal PV demonstrator, not a grid-connected PCS. AC output remains hazardous and requires appropriate enclosure, protective devices, earthing/bonding, isolation, guarded terminals and qualified review. Do not infer protection ratings or conductor sizes. Do not energize an unverified harness. Do not enable BESS/PCS control writes from Nomoyra.

## 6. Acceptance matrix

| Gate | Pass evidence |
|---|---|
| M1 CAD source | Native parametric source, exact revision, constraints and released drawings |
| M2 Assembly | Verified mounts, clearances, collision-free service access |
| E1 Electrical | Reviewed single-line and detailed schematics, calculations, protection and BOM |
| H1 Harness | Every endpoint and physical route verified; cable schedule and continuity test plan |
| S1 Simulation | Traceable parameters, reproducible runs and validation error against measurements |
| D1 DAQ | Released PCB/firmware, calibration and protocol verification |
| T1 Twin | Stable asset graph, telemetry, history, alarms, model coupling and data-quality semantics |
| V1 Verification | Automated tests plus physical/electrical/thermal validation |
| R1 Release | Full source/evidence bundle, reproducible tag and handover dossier |

**Completion rule:** the twin must not be called complete while any required acceptance gate is open. Visual fidelity alone is not acceptance.
