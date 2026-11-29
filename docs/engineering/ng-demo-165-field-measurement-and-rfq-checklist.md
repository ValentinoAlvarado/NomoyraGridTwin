# NG-DEMO-165 — hoja de levantamiento físico, placas y dimensiones

**Uso:** completar en sitio antes de congelar CAD, BOM o diseño eléctrico. No se usa para energizar ni para dimensionar protecciones sin revisión.

## A. Registro de equipos y trazabilidad

Para cada unidad existente o comprada, registrar:
- Fabricante, nombre comercial, modelo completo, sufijo y número de serie.
- Hardware revision, firmware/software version, batch/lot/date code.
- Fotografía frontal completa, trasera, laterales, placa, conectores y etiquetas.
- Fotografía legible de terminales y polaridad sin desmontar cubiertas energizadas.
- Estado físico: declarado poseído / inspeccionado / comprado / instalado / probado / comisionado.
- Fecha de inspección, inspector y archivo original de las fotos.

### Equipo PV — CSUN165-36M
- [ ] Foto de etiqueta delantera/trasera y serial.
- [ ] Foto del junction box, etiqueta y conectores.
- [ ] Confirmar exacto CSUN165-36M y branding Red Solar/CSUN.
- [ ] Medir ancho, largo y espesor del marco en 4 puntos.
- [ ] Medir posición de agujeros y dimensiones desde el datum de esquina inferior izquierda.
- [ ] Registrar cable length, connector family, cable exits and junction-box dimensions.
- [ ] Obtener datasheet que coincida con placa y revisión.

### MPPT — EPEVER XTRA2210N-XDS2
- [ ] Foto del order code completo, serial y revisión.
- [ ] Foto frontal/pantalla, tapa de terminales, laterales, trasera y etiqueta.
- [ ] Medir overall X/Y/Z y posición/diámetro/profundidad de agujeros de fijación.
- [ ] Registrar ancho de clip DIN o tipo de montaje, terminal covers, opening directions and clearance.
- [ ] Registrar top/bottom terminal labels, screw size, spacing, cable entry clearance.
- [ ] Confirmar interface port, label and pinout.
- [ ] Obtener STEP/drawing and Modbus map that matches exact suffix and firmware.

### Batería — LiTech LP12100GB001
- [ ] Confirmar nameplate, serial, BMS/model, batch and date code.
- [ ] Medir length/width/height at max dimensions, not just nominal body.
- [ ] Medir centres of M8 terminals, thread engagement, terminal height, polarity, cover and torque spec.
- [ ] Medir connector opening, communications connector, vents, handles and label positions.
- [ ] Fotografiar BMS access/communication cable/ports; no abrir pack.
- [ ] Confirmar charge current, voltage and temperature restrictions in exact manual.
- [ ] Confirmar STEP, register map/DBC and wiring diagram for exact battery BMS.

### Inversor — EPEVER IP500-12-Plus
- [ ] Confirm exact IP500-12-Plus suffix, AC output region, serial/revision.
- [ ] Fotos front/top/bottom/back, vent, fan, DC/AC terminals and RJ45.
- [ ] Dimensiones globales, mounting-hole centres, hole diameter, foot height and cable bend clearance.
- [ ] Registrar AC outlet/terminal, DC lug size, input polarity labels, fans and airflow direction.
- [ ] Confirmar RJ45 pinout and isolation using OEM-approved docs; never infer from connector shape.
- [ ] Request OEM register/protocol data before code.

### Eastron DC meter(s) — DCM230 family
- [ ] Do not purchase/wire until the full SKU and conflicting docs have been reconciled.
- [ ] Foto del exact order code and meter nameplate if an actual unit exists.
- [ ] Confirm minimum measurable voltage, current-only vs voltage/current/power/energy, auxiliary supply and terminal wiring from written Eastron response.
- [ ] Record shunt primary current, secondary mV, overload, terminal position/bolt size, cable lengths and wiring polarity.
- [ ] Measure DIN housing W/H/D and terminal cover clearance.
- [ ] Record exact Modbus register map revision and baud/address settings.
- [ ] Preserve corrected OEM wiring diagram.

### Eastron AC meter — SDM120-M MID
- [ ] Exact order code/certification, serial and firmware.
- [ ] Frontal/side/back terminal photographs.
- [ ] Measure width 18mm nominal and exact height/depth of ordered version.
- [ ] Confirm DIN clip, top/bottom terminal clearance, screw terminal sizes.
- [ ] Pin and Modbus map revision.

### NG-DAQ-S3-R1
- [ ] Do not buy PCB or connectors until board design is released.
- [ ] Final schematic, power tree, isolation boundary, RS485 segment count, USB-C/boot interface.
- [ ] Exact MPN/footprint/model for each component.
- [ ] PCB outline, layer stackup, copper weight, soldermask, connector access and mounting.
- [ ] ERC, DRC, creepage/clearance review, DFM, assembly review and test points.
- [ ] STEP export from released KiCad board and hash of native files.
- [ ] Save Gerber/ODB++, drill, BOM, CPL/Pick&Place, assembly drawings and test procedure in the release package.

## B. Mechanical layout and CAD survey

For each asset record:
- Datum/origin definition and XYZ axes.
- Overall envelope with measurement uncertainty.
- Mounting-hole centres, diameter, thread, depth and counterbore.
- DIN rail footprint or bracket and engagement geometry.
- Terminal pitch, screw axis, exposed metal and cable direction.
- Cable minimum bend radius from cable manufacturer's datasheet.
- Terminal-cover/service-removal envelope.
- Air intake/exhaust and manufacturer clearance.
- Labels, display, buttons, service connector and status LEDs.
- Safety/access zones and insulation barriers.
- Photograph scale reference and caliper/laser instrument used.

Store raw measurements in mm and use a single agreed coordinate convention. The OpenUSD stage is Y-up and metersPerUnit=0.01; do not change physical measurements to cm in the source records.

## C. Site and environmental information

- [ ] Location indoors/outdoors and ambient temperature range.
- [ ] Humidity, dust, water exposure, direct sun and corrosion exposure.
- [ ] Mounting orientation, tilt and elevation.
- [ ] PV cable route, panel-to-MPPT distance, battery-to-inverter distance, AC load distance.
- [ ] Enclosure location and accessible maintenance side.
- [ ] ventilation, airflow obstruction, noise restrictions.
- [ ] Available protective earth and grounding arrangement.
- [ ] Fire/egress/clearance constraints.

## D. Electrical commissioning inputs — qualified engineer only

Do not infer these from nominal voltage or product headline values:
- Approved single-line diagram.
- Fault current/source impedance and protective-device interrupt rating.
- Conductor lengths, routing, ambient/bundling/temperature and voltage drop.
- Fuse/breaker/disconnect ratings, coordination, DC voltage rating, polarity and interrupt capability.
- Battery short-circuit capability and BMS current/thermal cutoffs.
- PV max Voc at minimum cell temperature and Isc correction.
- MPPT max PV Voc, charge current and battery profile.
- Inverter input current under rated AC load and surge.
- Shunt primary current, mV, dissipation and mounting.
- AC RCD/overcurrent/PE bonding design.
- Enclosure temperature rise/thermal design and IP requirement.
- Safe isolation, lockout and test procedure.

These must be calculated from OEM manuals, site conditions and applicable standards by a competent electrical designer. Do not energize until approved.

## E. Digital-twin completion checklist per asset

- [ ] Exact model and revision captured.
- [ ] Source CAD STEP/IGES or native FCStd/KiCad with provenance and SHA-256.
- [ ] License/redistribution rights documented separately from software license.
- [ ] Parametric reconstruction dimensioned and tolerances recorded if no OEM STEP.
- [ ] Terminals, covers, connectors, fasteners, mounts and ports modeled.
- [ ] Stable USD prim path and assetKey preserved.
- [ ] Position/orientation and electrical/data ports recorded.
- [ ] Electrical/data/thermal topology linked.
- [ ] Signals have unit, scaling, sign, timestamp, quality and provenance.
- [ ] Behavior model and limits documented.
- [ ] Telemetry sync path tested if claiming L1.
- [ ] Model validated against measured data if claiming L2+.
- [ ] Evidence attached: calibration, tests, photos, approvals, CAD checksums.
