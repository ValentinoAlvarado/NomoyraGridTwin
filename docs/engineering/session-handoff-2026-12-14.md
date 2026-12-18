# Engineering continuity handoff — 2026-12-14

**Project:** Nomoyra Grid Shield / Nomoyra Grid Twin  
**Repository:** https://github.com/ValentinoAlvarado/NomoyraGridTwin  
**Branch checked:** `feature/architecture-baseline-v0.2`  
**Reference commit inspected before this handoff:** `2638425de2de86a1c51cb9ca676bf61e93c47f17`  
**Document status:** continuity record; not an engineering release, approved BOM, wiring instruction, or authorization to energize hardware.

This document preserves the engineering state and unresolved decisions from the 14 December 2026 session. It is intended to let a future contributor resume work without treating conversational assumptions or NotebookLM extraction as verified design evidence.

---

## 1. Product and architecture baseline

Nomoyra Grid Shield is the predictive supervisory controller direction for continuity of prioritized loads in existing PV+BESS installations. It uses site telemetry and probabilistic PV forecasts to estimate energy deficits, calculate reserve, and supervise only explicitly approved secondary-load feeders.

Nomoyra Grid Twin is the platform for identified, normalized, time-stamped telemetry, energy models, scenario analysis, and visualization.

Non-negotiable boundaries:

- OEM BMS, MPPT, inverter/PCS and protective functions retain their native safety authority. Nomoyra does not replace, bypass, or disable them.
- Telemetry and command paths are separate. A web UI, WebRTC session, MQTT broker, or digital twin must not directly actuate physical outputs.
- Physical writes/actuation remain disabled until the exact OEM manual, protocol/register map, write permissions, dynamic limits, interlocks, command expiry, acknowledgement, independent feedback, HIL/FAT/SAT and commissioning evidence are established.
- Loss or staleness of internet forecast data must degrade forecast confidence, not stop local safety logic.
- The embedded controller is supervisory and not a fast protection loop.

The repository's architecture and product records remain authoritative for the broader platform. See:
- `docs/architecture/README.md`
- `docs/architecture/decision-register.md`
- `docs/architecture/measurement-acquisition-requirements.md`
- `docs/engineering/embedded-electronics-component-inventory.md`
- `docs/engineering/embedded-node-and-instrumentation-plan.md`
- `docs/engineering/ng-demo-165-electrical-baseline-and-ese-link.md`
- `docs/product/nomoyra-grid-shield-product-and-embedded-roadmap.md`

## 2. Repository state observed

The checked branch currently contains a firmware baseline for **ESP32-S3-DevKitC-1 N16R8**, not the 30-pin classic ESP32 board shown by the user later in this session.

Verified repository details:
- `services/esp32-node/platformio.ini` currently uses `board = esp32-s3-devkitc-1`, Arduino framework and PlatformIO.
- `services/esp32-node/README.md` describes ESP32-S3-DevKitC-1 N16R8, DS18B20 powered mode, GPIO4, 4.7 kΩ pull-up, 10 s sampling and USB serial JSONL at 115200 baud.
- The current firmware scope is PV-module backsheet temperature acquisition. It does not yet implement EPEVER Modbus, SDM120 Modbus, SmartShunt/VE.Direct, Open-Meteo client logic, relay outputs or physical control.
- `docs/engineering/embedded-electronics-component-inventory.md` currently contains an ESP32-S3 carrier-board Rev. A candidate BOM. It is not released for manufacture.
- `docs/architecture/measurement-acquisition-requirements.md` says the Measurement & Acquisition subsystem is requirement-led and does not yet have an approved BOM/SKU.

**Do not silently replace the S3 firmware target or declare the S3 carrier PCB compatible with the 30-pin board.** The physical board discrepancy must be resolved explicitly.

## 3. Physical ESP32 board shown on 2026-12-14

The user supplied a top-view photograph of a 30-pin board. Its header markings/layout are consistent with a common **ESP32 DevKit V1-compatible, 30-pin, classic ESP32 layout**, not an ESP32-S3 DevKitC-1.

Visible header labels in the photograph:

- Upper row: `VIN, GND, D13, D12, D14, D27, D26, D25, D33, D32, D35, D34, VN, VP, EN`.
- Lower row: `3V3, GND, D15, D2, D4, RX2, TX2, D5, D18, D19, D21, RX0, TX0, D22, D23`.

Interpretation:
- The layout is compatible with the common 30-pin classic ESP32 DevKit V1 arrangement.
- `VN` and `VP` correspond to GPIO39 and GPIO36 respectively.
- The photo does **not** make the module's metal-shield marking legible. Exact module ordering code (for example ESP-WROOM-32), SoC suffix, flash size, USB-UART bridge and regulator implementation must therefore remain **unconfirmed** until the actual board markings are inspected or its vendor/model is identified.
- Do not claim that 30 pins alone prove a particular ESP32 module, clone vendor, flash capacity, USB-UART bridge, or regulator input limit.

### 3.1 Practical classic-ESP32 constraints to carry forward

These are family/layout constraints for review, not a final pin assignment:

- GPIO34, GPIO35, GPIO36/VP and GPIO39/VN are input-only; they lack internal pull-up/pull-down capability.
- GPIO6–GPIO11 are used by module flash and must not be allocated as ordinary application GPIO.
- GPIO1/TX0 and GPIO3/RX0 are associated with UART0 and the board's USB-UART programming/console path.
- GPIO16/RX2 and GPIO17/TX2 are the conventional UART2 pins on the pictured layout.
- ESP32 classic has three hardware UART controllers: UART0, UART1 and UART2. A proposed allocation named **UART3 is invalid** for this MCU family.
- GPIO12 is a boot-strapping pin and must not be externally forced to an unsafe level during reset; GPIO0, GPIO2, GPIO5 and GPIO15 also require boot-strapping review.
- GPIO logic is 3.3 V; do not apply 5 V logic directly.
- ADC2 and Wi-Fi resource contention must be considered; prefer ADC1 for analog work when Wi-Fi is active.
- The DevKit's VIN/5 V regulator limits and clone-specific implementation must be verified before selecting its supply method. Avoid feeding multiple board power paths simultaneously.

### 3.2 Firmware decision still open

Two options must be decided:

1. **Keep ESP32-S3 as the official firmware/PCB platform**, and treat the 30-pin classic ESP32 as a separate laboratory board or spare. This preserves the existing PlatformIO target and S3-oriented carrier BOM.
2. **Adopt the 30-pin classic ESP32 for the prototype**, add a separate PlatformIO environment (likely generic `esp32dev`, after exact module/board confirmation), port and compile the DS18B20 firmware, then validate serial behavior on the physical board. If selected, revise the carrier connector geometry and pin/resource design; do not assume the S3 carrier footprint/header layout is compatible.

No final MCU-family decision or GPIO allocation was made in this session.

## 4. NotebookLM audit — eight consolidated source packages

The user added eight consolidated PDF packages to NotebookLM, bringing the source collection to 100 items:

1. `01_ESP32_DEVKIT_V1_30P_DOCUMENTATION.pdf`
2. `02_POWER_PROTECTION_DESIGN.pdf`
3. `03_ISOLATION_RS485_INTERFACES.pdf`
4. `04_DIGITAL_OUTPUTS_AND_DRIVERS.pdf`
5. `05_TIMING_AND_SENSORS.pdf`
6. `06_EPEVER_XTRA2210N_INTERFACE.pdf`
7. `07_EASTRON_SDM120_INTERFACE.pdf`
8. `08_VICTRON_BATTERY_INTERFACES.pdf`

NotebookLM produced a technical extraction covering the following candidates and findings. These are **extracted claims**, not yet an independently verified engineering dataset; all critical parameters must be checked against the exact OEM datasheet revision and page before schematic release.

| Subsystem | Components / extracted findings | Current disposition |
|---|---|---|
| MCU | 30-pin classic ESP32 DevKit V1-compatible layout; 3.3 V logic; input-only GPIOs; strapping pins; ADC2/Wi-Fi limitation | Board layout identified from photo; module identity and firmware family decision pending |
| Input protection / buck | Analog Devices LTC4368 with external back-to-back N-MOSFETs; TI LMR36520FADDAR for 5 V rail | Candidate topology; resistor thresholds, FETs, surge, thermal and layout calculations pending |
| Isolated buses / DI | TI ISOW1412 for isolated RS-485; SM712 TVS; ISO1212 digital inputs; ISO7721; RECOM R05C1TF05S family | Candidate parts only; verify channel architecture, isolation domains, power budgets and OEM layout rules |
| Digital outputs | Toshiba TLP291-4 and TI TPL7407L | Candidate only; verify safety/altitude rating, output clamp behavior, VCOM, coil current and thermal derating |
| Time / sensor / watchdog | DS3231, TPS3435, DS18B20 | Candidate/interface extraction; verify details including unused RTC pins and reset topology |
| MPPT | EPEVER XTRA2210N-XDS2 RS-485/Modbus | **HOLD:** exact RJ45 pinout and exact Modbus register map/communication instructions are missing |
| AC meter | Eastron SDM120-M, Modbus RTU, registers listed in source audit | Register extraction available, but default serial parity is contradictory in the manual/audit; confirm actual meter configuration |
| Battery / BMS interface | Victron SuperPack NG EFS; SmartShunt VE.Direct | SuperPack NG EFS is discrete status, not SoC telemetry; SmartShunt gives VE.Direct measurements but the product-specific TX/RX levels and Power+ pin conditions remain HOLD |

### 4.1 Existing candidate Rev. A component set (not a released BOM)

The current repository inventory proposes a carrier-board concept around the S3 DevKit and includes:
- LTC4368 + external back-to-back N-MOSFETs for input protection.
- LMR36520FADDAR buck.
- Two ISOW1412 isolated RS-485 segments (EPEVER and Eastron), with SM712 protection.
- Four ISO1212 devices for eight isolated digital inputs.
- TLP291-4 and TPL7407L for isolated low-side output interfaces.
- RECOM isolated DC/DC modules for separate isolation domains.
- ISO7721 plus isolated supply for SmartShunt VE.Direct.
- DS3231 RTC and TPS3435 external watchdog.
- Field connectors for DC input, two RS-485 buses, VE.Direct, DI, DO and DS18B20.
- No CAN transceiver, W5500/Ethernet, microSD, SBC or local weather station in this Rev. A candidate.

This candidate set is not approved for procurement, fabrication, energization or actuation. Its MCU carrier/header geometry is tied to the S3-oriented repository proposal and must be reconciled against the actual MCU choice.

## 5. Critical audit corrections and review flags

Do not copy the NotebookLM extraction straight into a schematic. The following need correction or independent verification:

1. **UART3 assignment is invalid.** NotebookLM's interface table proposes UART1 for EPEVER, UART2 for Eastron and UART3 for VE.Direct. The classic ESP32 has UART0/1/2 only. Resolve the three serial interfaces against the actual MCU, reserving UART0 for programming/debug unless intentionally disabled or multiplexed.
2. **Exact module identity is not visible in the photo.** NotebookLM's claim of ESP-WROOM-32 / ESP32-D0WDQ6 may derive from a datasheet included in the merged PDF, but the user's physical module has not been positively identified by shield marking.
3. **Do not use GPIO absolute-maximum or aggregate current numbers as output design ratings.** Recheck recommended per-pin and total IO current limits in the exact Espressif datasheet and apply margins.
4. **Recheck the DS3231 unused-pin recommendation.** Do not connect N.C. pins to ground or another net unless the exact datasheet explicitly instructs it for the selected ordering code/package.
5. **Recheck TPL7407L VCOM, package thermal derating and inductive transient restrictions.** Verify the complete output topology against the datasheet and the proposed relay/coil before choosing channels.
6. **Recheck altitude statements** for TLP291-4 and SDM120-M. Distinguish safety-certification/clearance altitude limits from general functional operating limits; consider actual deployment altitude before selecting components.
7. **SDM120-M serial parity conflict:** the audit reports one table defaulting to None and a holding-register description indicating Even. Read the physical unit configuration or test both documented profiles before setting firmware defaults.
8. **VE.Direct electrical interface remains HOLD.** Do not connect the SmartShunt TX/RX or Power+ pins to ESP32/ISO7721/RECOM until the exact SmartShunt model, cable pinout, logic levels, current sourcing and isolation circuit have been verified from Victron evidence.
9. **EPEVER remains HOLD.** Do not infer RJ45 pin assignments or fabricate Modbus register addresses. Obtain exact XTRA2210N-XDS2 communication instructions from EPEVER.
10. **SuperPack NG EFS is not SoC telemetry.** It must be treated as the documented discrete status/diagnostic output; SmartShunt is a separate candidate required if battery current/SoC is required.
11. **Do not duplicate isolated supplies without a power-domain reason.** ISOW1412 includes integrated isolated power. Check whether each RECOM belongs to a separate domain and do a current/power budget.
12. **Do not treat a component's max voltage/current as a recommended working point.** Check continuous ratings, transient ratings, package thermal limits, derating, layout, creepage/clearance and system-level protection.

## 6. Current explicit HOLDs and decisions

| ID | Decision / missing evidence | Gate |
|---|---|---|
| H-01 | Choose whether the physical 30-pin classic ESP32 is the actual prototype platform or whether S3 remains the official platform | P0 |
| H-02 | Read actual module shield markings and identify board vendor/revision, USB-UART and regulator | P0 |
| H-03 | Resolve UART resource allocation for two RS-485 buses plus VE.Direct without inventing UART3 | P0 |
| H-04 | Obtain official XTRA2210N-XDS2 RJ45 pinout and exact Modbus RTU register/communication map | P0 |
| H-05 | Confirm exact SmartShunt model and product-specific VE.Direct electrical levels, Power+ behavior and cable pinout | P0 |
| H-06 | Confirm SDM120-M parity/baud/address on the physical meter | P1 |
| H-07 | Independently verify safety, altitude, isolation, thermal and layout restrictions in primary OEM datasheets | P1 |
| H-08 | Reconcile isolation domains and RECOM/ISOW power budgets | P1 |
| H-09 | Produce final ICD and pin allocation only after H-01 through H-05 are closed | P1 |
| H-10 | Finish component-level schematics, calculations, PCB rules and review before fabrication | P2 |

## 7. NG-DEMO-165 reference context

The current electrical baseline should be read from `docs/engineering/ng-demo-165-electrical-baseline-and-ese-link.md` and the Energy Systems Engine selection source. The reference configuration previously discussed includes:
- PV module: CSUN CSUN165-36M, 165 W.
- MPPT: EPEVER XTRA2210N-XDS2.
- Battery: Victron Lithium SuperPack NG, 12.8 V / 100 Ah.
- Inverter: EPEVER IP500-12-Plus.
- AC meter candidate/selection: Eastron SDM120-M.
- Reference AC load: Philips 100 W / 220 V.

Do not state that all listed equipment has been purchased, assembled, energized or commissioned. The previously reported owned item was the PV panel; verify current possession/status from the user or ESE record.

## 8. Recommended next-session sequence

1. Ask the user to read the exact text printed on the ESP32 RF shield (or provide a sharper macro photo) and identify whether the 30-pin board is the intended Nomoyra board or only a spare/lab board.
2. Decide S3 vs classic ESP32 explicitly. If classic is adopted, create a separate PlatformIO environment first; do not delete or overwrite the existing S3 environment. Port the existing DS18B20 firmware and run build + physical serial smoke test before changing the product inventory.
3. Obtain the official EPEVER XTRA2210N-XDS2 communications package, including RJ45 pinout, Modbus map, baud/parity defaults and firmware applicability.
4. Verify SmartShunt VE.Direct levels and connector/power pin requirements with Victron's exact product documentation or approved interface cable.
5. Resolve SDM120-M parity against the physical unit.
6. Re-audit the NotebookLM numeric extraction against original OEM datasheets and fix the issues in section 5.
7. Create **Nomoyra Embedded Master Controller — Hardware Interface Control Document (ICD), Rev. 0.1** with interface direction, protocol, levels, isolation boundary, connector, pin/resource, update rate, failure behavior and source/page for every point.
8. Only then finalize GPIO allocation, schematics, power/thermal/surge calculations, PCB layout rules, and SIL/HIL/FAT/SAT test plans.

## 9. Working rule for future sessions

Use this handoff plus the current repository files as the continuity baseline. Do not assume this handoff supersedes newer commits or later user decisions. Before editing the repository, inspect the current branch/head and relevant files. Preserve the distinction between:
- **VERIFIED:** directly supported by current source/repository evidence;
- **USER-PROVIDED:** directly shown or stated by the user (for example the 30-pin board photo);
- **INFERENCE:** engineering interpretation requiring review;
- **HOLD:** insufficient evidence to decide or implement.

No component value, pin assignment, protocol register, safety function or energization instruction is final merely because it appears in the NotebookLM extraction.


---

## 10. Overleaf master-document revision 0.4 (prepared 2026-12-14)

A new importable LaTeX source package was prepared in the ChatGPT working session:

- Package: `NG165_EMB_001_OVERLEAF_REV04.zip`
- Main source: `main.tex` at the ZIP root.
- Bibliography: `references.bib` using BibLaTeX with Biber.
- Compiler: pdfLaTeX.
- Separate rendered preview: `NG165_EMB_001_REV04_PREVIEW.pdf`.
- Local build: 33 A4 pages.
- Clean extraction smoke test: PASS; Biber resolved; no unresolved citations/references, LaTeX errors, undefined control sequences or overfull boxes in the final build.
- The ZIP is an artifact delivered in the conversation, not yet committed as a binary asset into this GitHub repository.

### 10.1 Active editorial architecture

The active document is **NG165-EMB-001 — Memoria maestra de ingeniería, Rev. 0.4**. It is a methodological and technical authoring baseline, not a completed engineering calculation package and not a design release.

Active source chapters:
- `chapters/00_control_y_uso.tex`
- `chapters/01_sistema_y_fronteras.tex`
- `chapters/02_metodo_ingenieria_inversa.tex`
- `chapters/03_notacion_matematica.tex`
- `chapters/04_modelado_multidominio.tex`
- `chapters/05_aplicaciones_y_reproducibilidad.tex`
- `chapters/06_justificacion_componentes.tex`
- `chapters/07_verificacion_y_metrologia.tex`
- `chapters/08_trazabilidad_y_decisiones.tex`
- Appendices A/B: component justification sheet and traceability matrix.

LaTeX packages include AMS math/mathtools, bold and tensor notation, SI units, chemical notation, TikZ/CircuitikZ/PGFPlots, tables/longtables, algorithms, code listings, BibLaTeX/Biber, hyperref and cleveref. Mathematical object conventions explicitly distinguish scalars, complex scalars, vectors, matrices, tensors, sets, continuous signals and discrete samples. Use matrices/tensors only when their axes and physical semantics are real and defined.

The old Rev. 0.2 technical proposal is retained under `archive/legacy_rev02/`; the previous Rev. 0.3 methodology snapshot is retained under `archive/rev03_methodology/`. Neither archive is the active design. The prior material must be reverse-engineered and reconciled rather than copied into the active document.

### 10.2 ESE software profile now documented

The ESE profile was inspected from `ValentinoAlvarado/energy-systems-engine`, branch `feat/main`:
- `pyproject.toml` declares version 0.1.0 and Python >=3.11.
- Streamlit entry point: `apps/web/app.py`.
- Observed build ID: `ESE-ELECTRICAL-ENGINE-3.0-NATIVE-COMMERCIAL-IOT`.
- Direct dependencies include Pydantic, NumPy, SciPy, pandas, Pint, PyMuPDF, Streamlit, FastAPI, Uvicorn, python-multipart, python-docx and openpyxl.
- Pyomo >=6.8 is an optional optimization extra; dependency presence does not prove a solver is used/validated for every formula.
- The document records the A-F provenance classes: design/user, OEM, site/scenario, measurement, calculated and normative.
- The ESE README declares formula families EQ-PV, EQ-BAT, EQ-MPPT, EQ-INV and EQ-CABLE; a catalogue of 29 design equations and 33 registered physical models in six domains. Catalogue membership is not solver validation.
- Known ESE limits recorded include incomplete ampacity derating, short-circuit, breaking-capacity and protection-coordination workflows. Results remain PASS/FAIL/HOLD by evidence and scope.
- NG-DEMO-165 approval is interpreted only within the controlled-bench scope in its baseline JSON.

### 10.3 New engineering-method requirements

The Rev. 0.4 source adds:
- Recurring reverse engineering across schematic, PCB, netlist, BOM, physical assembly, firmware and test data.
- Inverse sizing examples for capacitor effective value from ripple/charge limits, divider ratio including loading, and buck inductance from ripple constraints.
- Parameter sensitivity and multivariable constraints across operating scenarios.
- Component-level requirements for ICs, passives, inductors, ferrites, TVS, fuses, connectors and mechanical mounting.
- Reproducibility contracts for ESE calculations, source hashes, software environment and independent verification.

Important limitation: Rev. 0.4 sets the rigorous authoring method and mathematical scaffolding. It does **not** yet perform final numerical design for every NG-DEMO-165 circuit/passive, prove the current schematic, or release a PCB/BOM. Actual capacitor/resistor/inductor values and MPNs must be justified only after the currently authoritative configuration, actual schematic/netlist, exact component variants and OEM source pages are established.

### 10.4 New-session continuation order

1. Retrieve the delivered Overleaf ZIP from the conversation or ask for its re-upload if the artifact is no longer accessible. Its filename is `NG165_EMB_001_OVERLEAF_REV04.zip`.
2. Do not overwrite the archived Rev. 0.2/0.3 material.
3. Reconcile the 30-pin classic ESP32 board against the repository's ESP32-S3 firmware and carrier baseline. Keep both platform options explicit until the user selects one and the module shield is identified.
4. Continue ESE, KiCad and physical-system reverse engineering from actual code, equipment evidence, schematic/netlist, BOM and measurements.
5. Close the EPEVER exact RJ45/Modbus HOLD, SmartShunt VE.Direct electrical-level HOLD, and SDM120-M serial configuration HOLD before final ICD or PCB pinout.
6. Populate the technical chapters from the verified baseline one subsystem at a time. Every equation, parameter, passive value and component choice must include symbol definitions, SI units, assumptions, range of validity, derivation, tolerance/worst-case analysis, exact primary-source citation and a verification method.
7. No fabricated MPN, parameter, register, GPIO, passive value, protection margin or actuation behavior. Keep unresolved points marked HOLD.


---

## 11. NotebookLM technical integration — Overleaf Rev. 0.5

**Delivered project:** `NG165_EMB_001_OVERLEAF_REV05.zip`  
**Standalone preview:** `NG165_EMB_001_REV05_PREVIEW.pdf`  
**Source project root:** `main.tex` and `references.bib` at ZIP root.  
**Build:** pdfLaTeX + Biber; independent extraction smoke test PASS; 62 A4 pages.  
**Artifact ZIP is delivered in the conversation, not committed as a binary asset to this repository.**

### 11.1 Active Rev. 0.5 technical chapters

- `chapters/09_reconstruccion_sistema_electrico.tex`: topology, DC power-flow boundary, cable equations, PV single-diode array model, CSUN source discrepancy, conditional thermal calculations, MPPT checks and cable-drop reconstruction.
- `chapters/10_bateria_inversor_y_tierra.tex`: nominal battery energy, EFS/SmartShunt interface boundary, corrected 2RC/Thevenin model and SoC differential equation, inverter DC current, cable/protection coordination and AC grounding HOLD.
- `chapters/11_electronica_pcb_master.tex`: LTC4368 current sense and UV/OV divider, retry timing, LMR36520 CCM/passive equations, candidate passives, ISOW1412, ISO1211/1212, TLP291-4/TPL7407L, RTC/watchdog and DS18B20.
- `chapters/12_firmware_y_comunicaciones.tex`: classic ESP32 vs S3 mismatch, UART resource conflict (classic ESP32 has UART0/1/2, not UART3), Modbus timing, SDM120-M register extraction/parity discrepancy, VE.Direct checksum, telemetry quality, polling and fault-state requirements.
- `chapters/13_energy_systems_engine.tex`: inspected ESE version/build/dependencies, A-F data provenance, DAG, PASS/FAIL/HOLD, discrete optimisation formulation and reproducibility contract.
- `chapters/14_brechas_y_validacion.tex`: HOLD register, SIL/HIL test plan, latency/error metrics, GO/NO-GO and explicit evidence requests.

The previous methodology chapters 00--08 and historical archives Rev. 0.2/0.3 are retained. The active project now includes Spanish chapter/table/figure labels and BibLaTeX/Biber references.

### 11.2 Important technical audit corrections

- The extracted CSUN165-36M dataset conflicts with ESE baseline values. Both (V_{mp}I_{mp}) pairs are arithmetically near 165 W, but this does not prove the exact module ratings. Both datasets remain HOLD until exact OEM evidence/physical label/measurement.
- Under NotebookLM's conditional coefficients, (V_{oc}(-10^circ C)=24.6864,V), (I_{sc}(65^circ C)=9.792,A), and (1.25I_{sc}=12.24,A). Normative applicability is not established.
- (24.6864/92=0.2683) is limit utilisation; remaining relative margin is (73.17%), not (26.8%). The 92/100 V MPPT limit interpretation remains HOLD.
- The communicated 3.81% cable drop cannot be reproduced without an explicit reference voltage, one-way/loop length, current, temperature and section basis. A conditional reconstruction gives (0.7262,V) at 12.24 A, 10 m one-way and 6 mm²; percentage depends on reference voltage.
- The 2RC SoC equation supplied by NotebookLM was physically inconsistent. Rev. 0.5 replaces it with a current-driven SoC derivative under an explicit positive-discharge sign convention; discharge integrates terminal current directly and charge applies (eta_c).
- EPEVER XTRA2210N-XDS2 RJ45 pinout and exact Modbus map remain HOLD.
- SmartShunt VE.Direct signal levels, exact cable pinout and pin-4 Power+ behavior remain HOLD.
- SDM120-M parity defaults contradict in the source material and must be verified on the physical unit.
- AC neutral/earth/IT/TN/RCD/IMD conclusions remain HOLD pending exact inverter wiring documentation and system PE diagram.
- Candidate passive values for the LMR36520 and other devices are not final; exact IC variant, OEM application circuit, load conditions, PCB layout and component datasheets are needed.
- ESE PASS/FAIL/HOLD statements attributed by NotebookLM were not reproduced from an executable project export in this session.
- NotebookLM internal IDs such as `[142--148]` and `[154--170]` are not portable citations; source filename/revision/section/page mapping is still required.

### 11.3 Build and package validation

- Final ZIP has `main.tex` and `references.bib` at its root.
- Clean extraction to a separate directory and `latexmk -pdf` build succeeded.
- PDF output: 62 A4 pages; no unresolved citations/references, no LaTeX errors, no undefined control sequences and no overfull boxes in final `main.log`.
- Build artefacts are excluded from the Overleaf ZIP; the standalone PDF preview is delivered separately.

### 11.4 Required next work

1. Obtain the NotebookLM source-ID mapping for [142--148] and [154--170] so the exact OEM source, revision and page can be cited.
2. Obtain actual KiCad schematic/PCB, netlist and MPN-level BOM. Without them, component/passive-level reverse engineering cannot be completed.
3. Resolve the physical MCU family and module marking; do not alter existing S3 firmware target until classic-vs-S3 is decided.
4. Obtain exact EPEVER Modbus/RJ45 package, SmartShunt VE.Direct electrical details, SDM120-M configuration and inverter grounding instructions.
5. Continue the electrical calculations and component-by-component justification against those exact sources, with conditional inputs separated from verified design data.
6. Reproduce the exact NG-DEMO-165 ESE run at a pinned commit with exported inputs/results/logs before asserting its reported PASS/FAIL/HOLD.

Rev. 0.5 is a substantive technical draft, not a released schematic, BOM, PCB, procurement package, installation instruction, or authorization to energize/actuate hardware.


---

## 12. Overleaf architecture Rev. 0.6.1 — based on NotebookLM outline

**Delivered archive:** `Nomoyra_NG165_Overleaf_Rev06_1.zip`  
**PDF preview:** `Nomoyra_NG165_Rev06_1_Preview.pdf`  
**Local source root:** `/mnt/data/NOMOYRA_NG165_REV06`  
**Archive composition:** 104 source/resource files; 166,997 bytes compressed; `main.tex` and `TesisUNI.cls` at archive root; no generated PDF or LaTeX auxiliary files in ZIP.  
**Build:** XeLaTeX + Biber; clean extraction smoke test PASS; 47 A4 pages; no unresolved citations/references or overfull boxes in final log.  
**The archive and preview are conversation deliverables, not binary files committed in this Git repository.**

### 12.1 Structure
The active structure uses nine main chapters:
1. Introduction, scope and engineering requirements.
2. Theoretical foundations and mathematical models.
3. Electrical system.
4. Electronics and master-controller PCB.
5. Firmware, communications and supervisory control.
6. Energy Systems Engine and computational methods.
7. Multidisciplinary simulation and co-simulation.
8. Verification, metrology and risk.
9. Integration and economics.

The FIIS-UNI class/layout has been used as a typographic/structural starting point. The source template is explicitly a pregraduate thesis template; Rev. 0.6.1 does not claim to be an officially approved doctoral/postgraduate format. Programme metadata remain editable.

### 12.2 Multi-agent organization
Sixteen workspaces exist:
- AG00: coordinator and master editor.
- AG01–AG15: requirements/regulation; PV/MPPT; BESS/inverter; conductors/protection/grounding; MCU resources; power/protection electronics; isolated interfaces/buses; outputs/safety; KiCad audit; Fusion 360; SPICE; ESE/economics; firmware/control; verification/metrology/FMEA/HIL; engineering graphics/UML.

Each specialist has an exclusive source path and must provide a LaTeX fragment, parameter/symbol register, reproducible calculations, source citations, editable figures/data, version identifiers and HOLD items. AG00 integrates rather than silently rewriting technical work.

### 12.3 Simulation architecture
A controlled matrix exists in `data/requirements/simulation_matrix.csv` and Appendix C. It includes ESE energy/economic scenarios and Monte Carlo; SPICE operating point, transients, AC/stability/ripple/loss, RS-485 and inductive I/O; Fusion 360 studies visible in the user's UI (electronics cooling, thermal, thermal stress, static stress, modal, buckling, nonlinear static, quasi-static events, dynamic events, shape optimization and injection molding); SIL/HIL/PHIL.

The matrix distinguishes HOLD, conditional, proposed and post-baseline studies. Tool-menu availability does not prove licensing, solver availability, physical applicability, valid boundary conditions or model fidelity. Fusion studies require actual STEP/CAD, materials, losses, loads and supports. SPICE requires exact schematic, MPNs, models and parasitics. No fabricated study results are included.

### 12.4 Regulatory gate
`REGULATORY_GATE.md` and Chapter 1 apply DS 031-2026-EM as a profile filter. The isolated lab bench (Profile A) is separated from the future grid-connected user installation (Profile B). For Profile B the source records the nominal AC installed power cap as the minimum of contracted power and the class limit (10 kW single-phase BT, 50 kW three-phase BT, 200 kW MT); EDE integration capability is a separate network-specific constraint, not a fixed national percentage. Art. 6.2 no-export control, Art. 10 connection package and Art. 11 metering/protection duties are also distinguished. Official PDF is registered as source SRC-REG-001.

### 12.5 Current contents and limitations
- Requirement, parameter, interface, evidence, simulation, component-justification and simulation-run CSV templates are provided.
- PlantUML source diagrams are provided for system context/state logic. No fabricated electrical schematic or decorative cover diagram is included.
- KiCad schematic/PCB/netlist/BOM and STEP mechanical models are not present. Their folders contain intake/verification instructions only.
- Hardware HOLDs remain: classic ESP32 30-pin versus ESP32-S3 firmware/carrier, EPEVER exact RJ45/Modbus map, SmartShunt VE.Direct electrical levels/pinout, SDM120-M serial parity and grounding arrangement.
- Source evidence register intentionally marks package revision/page locators HOLD until exact source documents are mapped; do not cite NotebookLM internal index numbers as bibliographic locators.
- No final component-by-component passive sizing, manufacturing release, or energization approval is implied by this structure.

### 12.6 Next steps
1. Import the ZIP with Overleaf `New Project → Upload Project`; root `main.tex` is the master. Set compiler XeLaTeX; Biber is configured.
2. Assign AG01–AG15 according to `agents/AGxx/PROMPT.md`; do not let multiple agents edit the same path.
3. Populate the source register with document title, exact MPN/variant, revision, page/table/figure and claim supported.
4. Upload KiCad `.kicad_sch`, `.kicad_pcb`, BOM, netlist and STEP exports when they exist; do not infer their contents from a proposed BOM.
5. Resolve hardware HOLDs before final pinout, SPICE models, Fusion loads/BCs or PCB release.
6. Develop and correlate simulations before physical build; preserve input decks, solver versions, mesh/time-step studies, raw data and acceptance evidence.

Rev. 0.6.1 is a project architecture and collaboration scaffold for technical authoring; it is not a completed thesis, validated design, released PCB/BOM or manufacturing/installation document.
