# NG-DEMO-165 USD blockout

Package: NG-DEMO-165-USD-BLOCKOUT-001  
File: ng_demo_165_blockout_v001.usda  
Units: centimetres (metersPerUnit = 0.01), Y-up  
Status: L0 conceptual visual blockout

## What this is

A first native OpenUSD scene for the proposed NG-DEMO-165 energy bench. It places envelope proxies for the CSUN165-36M PV module, EPEVER XTRA2210N-XDS2 MPPT, LiTech LP12100GB001 battery, EPEVER IP500-12-Plus inverter, two planned Eastron DCM230-2 DC meters, Eastron SDM120-M MID AC meter, conceptual Nomoyra NG-DAQ-S3-R1 PCB and conceptual resistive load bank.

Each asset is a separate USD prim with custom semantic metadata: assetKey, manufacturer, model, role, geometry status, dimensions and an unregistered asset-ID placeholder.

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
| Eastron DCM230-2 | Manufacturer dimension drawing | Construct parametric DIN meter envelope; request CAD |
| Eastron SDM120-M MID | Manufacturer one-module 18 mm width; catalog envelope needs revision check | Confirm exact dimensions from ordered revision before DIN layout |
| LiTech LP12100GB001 | Manufacturer dimensions published | Request STEP/IGES or create envelope from 282 x 225 x 225 mm |
| CSUN165-36M | Secondary catalog dimensions only | Verify nameplate/datasheet; request official CAD or model frame/glass/junction box from verified drawing |
| NG-DAQ-S3-R1 | PCB concept not frozen | Finish schematic, pin map, PCB outline and footprints before exporting board STEP |

The manifest is authoritative for source and status of each proxy. Update it when a supplier drawing, STEP, physical measurement or board revision is verified.
