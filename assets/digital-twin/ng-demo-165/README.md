# NG-DEMO-165 USD blockout

Package: NG-DEMO-165-USD-BLOCKOUT-001  
File: ng_demo_165_blockout_v001.usda  
Units: centimetres (metersPerUnit = 0.01), Y-up  
Status: L0 conceptual visual blockout

## What this is

A first native OpenUSD scene for the proposed NG-DEMO-165 energy bench. It places envelope proxies for the CSUN165-36M PV module, EPEVER XTRA2210N-XDS2 MPPT, LiTech LP12100GB001 battery, EPEVER IP500-12-Plus inverter, two Eastron DCM230-series candidate placeholders (both on HOLD pending exact order-code, voltage-range and wiring confirmation from OEM), Eastron SDM120-M MID AC meter, conceptual Nomoyra NG-DAQ-S3-R1 PCB and conceptual resistive load bank.

Each asset is a separate USD prim with custom semantic metadata: assetKey, manufacturer, model, role, geometry status, dimensions and an unregistered asset-ID placeholder.

## Instrument selection — exact Eastron variant on hold (2026-11-29)

The two DC meter prims in v001 are **historical geometry placeholders**, not approved or rejected hardware selections. The full DCM230 order code must be identified before purchase or wiring.

Eastron's 2024 DCM230-series datasheet states:
- standard **DCM230-2** auxiliary supply: 9–40 V DC;
- voltage measurement ranges: 5–1000 V, 5–600 V or 5–300 V DC;
- shunt input: 75/60/45 mV;
- RS485 Modbus RTU.

However, the 2025 **DCM230-2 V2.0 user manual** lists specific models such as DCM230-2-150 at 100–1000 V DC and shows other current-rated variants with no voltage range. The 2024 and 2025 documents cannot safely be applied to an unspecified order code as though they describe one identical SKU.

**Decision: HOLD.** Ask Eastron to map the exact full order code and revision to the correct voltage range, DC auxiliary supply, shunt and Modbus map. Do not use a DCM230-2-150 or other 100 V-minimum variant for a 12.8 V branch. Do not order a generic DCM230/ DCM230-2 by family name alone.

Sources:
- [2024 DCM230 series datasheet](https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf)
- [2025 DCM230-2 V2.0 user manual](https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf)
- [Eastron DCM230 product family](https://www.eastrongroup.com/product/dc-energy-meter/din-rail-single-load-dc-energy-meter-51000v-dc-rs485-modbus-dlt645.html)

See the acquisition dossier and RFQ template for the technical questions to send to Eastron.

## Critical limitation

This is NOT manufacturer CAD. It is an envelope/blockout scene for layout discussion and as a starting USD asset hierarchy. A cube envelope does not represent terminals, mounting holes, airflow, cable bend radii, keep-out zones, DIN-rail engagement, connector geometry, insulation barriers or clearances. Do not use it to fabricate an enclosure, drill a plate, size conductors or install electrical equipment.

The CSUN panel dimensions come from a distributor catalogue reference and must be checked against the physical panel/nameplate. The SDM120-M MID envelope must be matched to its exact hardware revision. The DAQ PCB and load bank sizes are placeholders only.

## Open it

1. Pull the current feature branch.
2. Open NVIDIA USD Composer or the Nomoyra Kit application.
3. Choose File → Open and select this USDA file.
4. In the Stage tree open /World/Assets.
5. Select each asset prim and inspect its nomoyra custom properties.
6. This is a separate stage and does not overwrite assets/scenes/nomoyra_grid_twin_v001.usda.

## Next modeling pass

Replace envelope cubes one at a time with official STEP/IGES from the manufacturer, a parametric model based on an official dimension drawing, or a measured reconstruction from the actual purchased unit.

Keep the outer prim path and assetKey stable when replacing child geometry. Keep original STEP untouched. Commit generated USD/metadata only after checking redistribution rights.

## Geometry maturity

| Asset | Current source/maturity | Required action |
|---|---|---|
| ESP32-S3-WROOM-1-N16R8 | Official Espressif STEP download exists | Download STEP from product page and place module on custom PCB in ECAD/MCAD; this scene only shows the whole-board envelope |
| EPEVER XTRA2210N-XDS2 | Manufacturer dimension table | Request STEP/IGES or construct parametric enclosure from mechanical drawing |
| EPEVER IP500-12-Plus | Manufacturer manual dimensions | Request STEP/IGES and verify exact 12 V/regional suffix |
| Eastron DCM230-2 | Rejected for the 12.8 V DC branches; historical blockout only | Do not procure or connect. Replace with DCM230 candidate after exact order-code/shunt/manual confirmation |
| Eastron DCM230 | Manufacturer product range 5–1000 V DC; catalog nominal dimensions available | Confirm exact drawing and shunt full-scale, then reconstruct DIN housing or use OEM STEP |
| Eastron SDM120-M MID | Manufacturer one-module 18 mm width; catalog envelope needs revision check | Confirm exact dimensions from ordered revision before DIN layout |
| LiTech LP12100GB001 | Manufacturer dimensions published | Request STEP/IGES or create envelope from 282 x 225 x 225 mm |
| CSUN165-36M | Secondary catalog dimensions only | Verify nameplate/datasheet; request official CAD or model frame/glass/junction box from verified drawing |
| NG-DAQ-S3-R1 | PCB concept not frozen | Finish schematic, pin map, PCB outline and footprints before exporting board STEP |

The manifest is authoritative for source and status of each proxy. Update it when a supplier drawing, STEP, physical measurement or board revision is verified.


The file `asset_acquisition_matrix.json` is the control register for CAD availability, evidence, licenses, geometry maturity and open actions. A public download is not treated as an open license. Assets remain proxies until the required evidence is recorded.
