# Nomoyra Grid Shield — Product Decision and Embedded-System Roadmap

**Decision:** selected product direction for Nomoyra Grid.  
**Status:** approved to proceed with engineering development; not yet commercially validated or field-proven.  
**Target branch:** `feature/architecture-baseline-v0.2`.  
**Product platform:** Nomoyra Grid Twin.

## 1. Product decision

Nomoyra Grid Shield is a predictive supervisory energy-management application for existing PV+BESS installations. Its purpose is to anticipate energy deficits under uncertain solar generation and preserve prioritized electrical loads by managing a configurable reserve policy and selectively shedding/reconnecting secondary feeders.

This product direction is fixed for the next engineering phase. Do not reopen generic product ideation or switch to Grid Watch, PeakGuard or AgroFlow absent evidence that falsifies this decision.

Grid Shield is not a replacement for the inverter, MPPT, BMS, PCS, ATS, protective relays or plant SCADA. It does not modify native fast control loops or bypass OEM protection. It supervises the plant through telemetry and, only after separate authorization and validation, commands approved secondary-load feeders or supported supervisory interfaces.

## 2. Existing platform and engineering assets

This repository is the implementation home for Nomoyra Grid Twin and already contains a substantial architecture baseline:
- Platform API and canonical contracts for sites, assets, devices, signals, measurements and command-related envelopes.
- Edge Acquisition Runtime with simulated/ESP32-S3 serial acquisition, SQLite outbox and MQTT pathway.
- Twin Core System Energy Balance v0.1.
- Platform Web read-only operational console.
- Omniverse Kit/OpenUSD scene and streaming client.
- NG-DEMO-165 engineering evidence, electrical topology, interface-anchor registers, CAD/STEP work and separate embedded-controller/ECAD assets on dedicated branches.
- Architecture documentation for supervisory BESS/PCS control, measurement/acquisition requirements, system profiles, implementation status and engineering roadmap.

**Important evidence boundary:** the repository status explicitly says that the physical subsystem, OEM register maps, Modbus/CAN drivers, complete PV/BESS/PCS/load models, deployed forecasting integration, command service, real IdP and physical actuation are not all implemented/verified. Preserve that distinction. Do not claim that the presence of a diagram, contract, CAD model, STEP proxy, simulated event or CI test proves physical integration or field performance.

The existing probabilistic PV forecast is a key differentiating input, but its executable artifact, interface, calibration, horizon, operational weather-input provenance and runtime must be audited and connected through a versioned contract. Never describe it as a complete EMS or as an already field-validated forecast-to-control chain unless evidence exists.

## 3. Target customer problem

In isolated or unreliable-grid installations, solar generation uncertainty and sustained load can create multi-hour or multi-day energy shortfalls. A reactive low-SoC cutoff may protect the battery while disconnecting all downstream loads without preserving service priorities.

Grid Shield estimates the probability and magnitude of future energy deficit, calculates a dynamic reserve target, warns the operator and can stage the disconnection of explicitly designated secondary loads. Load categories, powers, schedules and priorities are configurable inputs to simulation and experiments; they do not block initial software development. Synthetic and replayed load scenarios must be supported before a field site is selected.

Initial buyer hypothesis: microgrid/PV+BESS integrators and operators of remote productive or infrastructure sites where downtime or diesel use has measurable economic consequences. Telecom, rural infrastructure, agriculture and remote industrial sites are segments to investigate, not validated customers. Validate budget owner, procurement channel, current alternative, interruption cost, installation base, integration burden and willingness to pay through interviews and paid pilots before setting price or claiming ROI.

## 4. System boundary and architecture

Implement Grid Shield as application/domain services within the existing Nomoyra Grid Twin architecture, reusing canonical contracts and platform services where suitable. Do not create a disconnected parallel platform or duplicate API/telemetry systems.

Functional layers:
1. **Acquisition:** normalize PV, battery/BMS, inverter/PCS, feeder and meter telemetry. Each point must carry asset/signal identity, unit, timestamp, quality, provenance and protocol/source.
2. **State estimation:** compute a consistent energy state from measured data; distinguish measured, derived, estimated and forecast values.
3. **Forecast integration:** consume probabilistic solar forecasts through a versioned interface containing site, issue time, valid times, horizon, units, quantiles, model version and quality/calibration metadata. Reject stale or incompatible forecasts.
4. **Load estimation:** start with transparent persistence, moving-average and configured schedule baselines; add advanced forecasting only if held-out tests demonstrate benefit.
5. **Predictive reserve engine:** map lower-tail PV trajectories and demand scenarios to future energy deficit and a bounded dynamic reserve target.
6. **Decision/supervision:** evaluate risk and produce advisory or staged feeder actions under explicit priority, dwell-time, switching and electrical constraints.
7. **Command authorization:** use the existing separation between data plane and command plane. API/RBAC, policy/approval, constraint validator, expiry, monotonic sequence, idempotency, edge adapter, ACK, measured feedback and audit remain mandatory.
8. **Observability:** local event history, decision explanation, quality/fault states, audit trail and exportable experiment data. Offline-first behavior must not fabricate or silently extrapolate measurements.

The product must support READ_ONLY and SHADOW operation before any actuation. No UI, WebRTC, Omniverse or 3D client may address actuators directly.

## 5. Actuation scope

MVP actuation is limited to configured secondary-load circuits through appropriately rated, electrically isolated relays/contactors or approved remote I/O, with feedback verification. Do not write inverter/MPPT/BMS setpoints in the initial MVP. The inverter, MPPT and BMS retain native local control and protection authority.

A field actuator cannot be selected from a software assumption. Its contact rating, inrush capability, isolation, output polarity, default state, enclosure, wiring, interlocks, emergency behavior and protection coordination must come from actual equipment data and an electrical design review.

Fail-safe behavior is installation-specific. Detect stale/missing telemetry, bad quality, forecast failure, clock skew, lost communications, command timeout, feedback mismatch, watchdog timeout and restart. Do not assume that “hold last state,” relay-open or relay-closed is universally safe. On failure, inhibit new unsafe commands, expire pending commands and leave the native OEM system operating in its documented local-safe mode. Manual override must be available.

## 6. Mathematical model and research question

Use discrete time step \(\Delta t\), horizon \(H\), and secondary feeder index \(m\).

Energy balance:
\[
P_{pv,k}+P_{dis,k}+P_{grid,k}+P_{dg,k}
=P_{ch,k}+P_{crit,k}+\sum_m u_{m,k}P_{sec,m,k}+P_{loss,k}+P_{curt,k}.
\]
For islanded systems set \(P_{grid}=0\); set \(P_{dg}=0\) when no generator exists.

Battery energy:
\[
E_{k+1}=E_k+\eta_{ch}P_{ch,k}\Delta t-
\frac{P_{dis,k}\Delta t}{\eta_{dis}},
\qquad SoC_k=E_k/E_{usable,k}.
\]
Enforce the actual OEM/BMS limits for SoC, voltage, current, temperature, charge/discharge power, inverter power and mutual exclusion of charge/discharge. Do not invent ratings or interpret nominal capacity as fully usable capacity.

For lower-tail PV quantile \(q\), estimate energy required to serve critical load over a defined reserve horizon. A preliminary formulation is:
\[
E_{reserve,k}=E_{min,BMS}+
\max\left(0,\sum_{j=k+1}^{k+H_r}
(P_{crit,j}-P_{pv,q,j})\Delta t\right),
\]
then correct for charge/discharge efficiency, usable capacity, other sources, inverter limits and uncertainty in demand. Convert to a bounded reserve SoC target within OEM limits. This is a research starting point, not a validated control law.

Decision variables may include \(u_{m,k}\in\{0,1\}\) for feeder connection. Enforce feeder priority, minimum on/off dwell, maximum switching rate, reconnection ramp/staging and minimum service constraints. A candidate objective penalizes critical unserved energy overwhelmingly, then weighted secondary energy shed, switching/chattering, battery throughput/degradation proxy and measured generator fuel/operating cost where such data exist.

**Research question:** Does adaptive reserve management driven by calibrated probabilistic PV forecasts reduce critical-load loss-of-power-supply probability or improve the trade-off between critical continuity and unnecessary secondary-load shedding compared with fixed-reserve rules and deterministic-forecast control, under forecast, demand and communication uncertainty?

**Hypothesis:** across independent held-out weather/load scenarios, the proposed policy produces a statistically measurable improvement in critical-load continuity or the continuity-versus-secondary-shedding trade-off while respecting OEM battery constraints and avoiding excessive switching. This hypothesis is falsifiable and must not be restated as guaranteed LPSP=0.

Potential contribution is a reproducible mapping from calibrated probabilistic PV forecast distributions to dynamic reserve and priority-based supervisory actions, including degraded forecast/data and communications behavior. Applying quantiles, MPC or AI alone is not a novelty claim; establish novelty through literature review and fair comparison.

## 7. Baselines, scenarios and metrics

Baselines:
- Faithful model of native/reactive protection behavior from OEM documentation.
- Fixed SoC reserve and threshold-based load shedding.
- Deterministic forecast policy using the median/central PV estimate.
- Fixed probabilistic quantile reserve.
- Proposed adaptive probabilistic policy.
- Optional MPC/robust/stochastic optimization only after simpler baselines work and complexity earns its place.

Scenario matrix:
- Clear sky, cloud transitions, intermittent PV and consecutive low-solar days.
- Low/high/sustained demand and abrupt load changes.
- Multiple synthetic critical/secondary load partitions, powers and priorities.
- PV forecast bias, under/over-dispersion, missing/stale forecasts.
- Demand forecast error, sensor dropout, communication delay/loss, clock skew and restart.
- Grid-connected, islanded and diesel-backed operating profiles where modelled.

Metrics:
- Critical energy not served (kWh), critical LPSP, interruption duration/count.
- Secondary energy shed (kWh), false-shed rate and service availability.
- Reserve violations and time below reserve target.
- Battery throughput, C-rate, SoC/temperature exposure and degradation proxy; convert to lifetime/cost only with validated chemistry-specific data.
- Diesel fuel/energy only with a defensible model or measurements.
- Switching count, chattering, decision latency, missed deadlines and communication availability.
- Probabilistic forecast calibration, coverage and proper scoring rules.
- Statistical confidence intervals across independent days/sites/scenarios.

Test the full scenario matrix in simulation; do not require a real customer installation to instantiate feeder classes. Real field hardware is required later to establish actual interfaces, actuation safety and commercial performance.

## 8. Digital twin strategy

The existing Nomoyra Grid Twin platform and NG-DEMO-165 work remain relevant. Do not discard the digital-twin infrastructure or confuse it with a requirement to build a high-fidelity battery electrothermal twin before the controller can be developed.

For the MVP, prioritize a parameterized plant simulator/co-simulation and SIL/HIL harness that model energy balance, PV, BESS limits, load feeders, available grid/generator, relay I/O and communications faults. The existing Twin Core System Energy Balance v0.1 is a starting kernel, not a calibrated complete PV+BESS digital twin.

A high-fidelity synchronized digital twin is conditional: build only when online telemetry synchronization, parameter estimation and virtual-state prediction demonstrably improve decisions, diagnostics or lifecycle value beyond a calibrated simulator and state estimator. Static USD geometry alone is not a synchronized digital twin.

## 9. Safety and command governance

Reuse and reconcile this product definition with:
- `docs/architecture/supervisory-control.md`
- `docs/architecture/measurement-acquisition-requirements.md`
- `docs/architecture/data-contracts.md`
- `docs/architecture/system-profiles-and-digital-twins.md`
- `docs/architecture/implementation-status.md`
- `docs/engineering/implementation-roadmap.md`
- `docs/engineering/site-and-equipment-data-capture.md`
- `assets/digital-twin/ng-demo-165/` NG-DEMO-165 evidence and registers.

Do not weaken the existing rules: no physical write without applicable OEM model/firmware/manual/register map; authority and authorization; dynamic limits; stale-data rejection; expiry; interlocks; monotonic sequence/idempotency; ACK and measured feedback; audit; HIL/FAT/SAT. Native BMS/PCS protections remain authoritative. No electrical ratings, register addresses, pins, thresholds, output polarity or fail-safe state may be invented.

## 10. Embedded implementation plan

**Step 0 — reconcile repository reality.** Read current implementation-status and roadmap documents, inspect existing APIs/contracts/runtime, test the existing tree and produce a capability matrix: implemented, tested, simulated, HIL, field validated, planned. Do not duplicate existing modules.

**Step 1 — hardware and interface inventory.** Inventory actual PV/MPPT, battery/BMS, inverter, meters, feeders, relays/contactors, generator/ATS and edge hardware: manufacturer, model, firmware, ratings, manuals, interfaces, register maps, sampling rate, scaling, permissions and limitations. Mark each signal measured/derived/estimated/forecast and identify gaps.

**Step 2 — contracts and functional specification.** Define typed telemetry snapshot, forecast distribution, site configuration, load-priority model, reserve state, risk result, advisory/action proposal, actuator command/result and event/audit schemas. Specify units, timestamps, quality, provenance, versioning and validation.

**Step 3 — hardware-independent supervisory core.** Implement reserve calculations, deficit risk, feeder prioritization and state machine as deterministic pure functions/services on the host. Use site configuration; no hard-coded demo ratings. Write unit, property, scenario and fault-injection tests.

**Step 4 — simulation/SIL.** Implement parameterized PV+BESS+loads/generator/grid simulator and scenario replay/Monte Carlo. Compare the baselines, calibration and sensitivity. Emit reproducible experiment manifests and traces.

**Step 5 — read-only embedded acquisition.** Extend existing Edge Runtime using adapters and contracts. First support simulator and the current serial path; add Modbus/CAN only for documented actual equipment. Implement timestamps, quality, offline buffer, reconnect, watchdog and health diagnostics. Actuation remains disabled.

**Step 6 — shadow operation.** Consume real telemetry where available, compute advisory decisions and record what Grid Shield would have done without operating outputs. Compare against actual site outcomes and operator decisions.

**Step 7 — HIL and actuation gate.** Add isolated output hardware only after output ratings, polarity, interlocks and safe states are documented. Verify command acknowledgement and physical feedback; fault-inject all failure modes. Complete independent electrical review, HIL/FAT/SAT acceptance and rollback procedure before enabling active secondary-load control.

**Step 8 — controlled pilot and publication.** Pilot one or more suitable installations with pre-defined acceptance criteria, shadow period, limited feeder actuation and independent measurement. Publish reproducible methods, limitations and measured results; separate simulation/HIL/field findings.

## 11. Immediate engineering deliverables

Do these before writing a broad speculative firmware stack:
1. Repository audit/status matrix mapped to this charter.
2. System context and functional block diagrams mapped to existing architecture diagrams.
3. NG-DEMO-165/target-site hardware and interface inventory, with unknowns explicit.
4. Telemetry and probabilistic-forecast interface contracts.
5. Load-priority and site-configuration schema.
6. Supervisory state machine and transition/failure table.
7. Plant simulator specification and first deterministic scenario.
8. Implementable backlog with acceptance tests and dependencies.

Then implement the host-side supervisory core and tests, reusing current Twin Core, Edge Runtime and contracts as appropriate. Select or finalize the embedded target only after verifying the current board/firmware branch and actual interface requirements.

## 12. Rules for future ChatGPT/Codex sessions

This file is the authoritative product decision for the next engineering phase. At the beginning of every session:
- Read this file and the current implementation-status/roadmap documents.
- Inspect the current branch and working tree before changes.
- Preserve existing NG-165 CAD/STEP, electrical-topology evidence, interface-anchor registers, KiCad work and architecture decisions.
- Continue from the most advanced relevant branch; do not blindly assume `main` is current or merge specialized branches without comparison.
- Do not repeat product ideation. Work on Grid Shield unless new technical evidence falsifies the direction.
- Do not claim code, tests, firmware, HIL, field integration or commercial validation that has not been executed and evidenced.
- Do not implement physical commands before the explicit safety/integration gate.
- Keep documentation synchronized with implementation and mark capability maturity accurately.

**North star:** Nomoyra Grid Shield is a predictive supervisory controller that preserves prioritized loads in existing PV+BESS installations under solar uncertainty. The immediate objective is to advance the existing Nomoyra Grid Twin platform into its tested, hardware-independent supervisory core, simulation/SIL foundation and then embedded acquisition/HIL path.
