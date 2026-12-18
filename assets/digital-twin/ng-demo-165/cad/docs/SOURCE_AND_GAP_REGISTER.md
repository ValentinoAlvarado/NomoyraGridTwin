# NG-DEMO-165 — CAD source and gap register

| Asset | Source used | CAD status in this review | Delivered model | Open issue |
|---|---|---|---|---|
| CSUN165-36M | Red Solar/Autosolar third-party datasheet, 1480x670x35 mm | Exact OEM STEP not located/validated | G4 envelope | Verify nameplate/revision; get frame, hole and junction-box drawing |
| EPEVER XTRA2210N-XDS2 | XTRA N family mechanical table | Exact XDS2 STEP not located/validated | G2/G4 envelope | Confirm suffix/revision and exact mounting/terminal geometry |
| LiTech LP12100GB001 | LiTech OEM page, 282x225x225 mm | STEP not located in current register | G4 enclosure | M8 centers, BMS connector, ports and revision |
| EPEVER IP500-12-Plus | OEM manual, 286x163.5x78 mm | Exact regional STEP not located | G4 envelope | Mounting holes, vents, DC/AC terminals and RJ45 |
| Eastron DCM230 PV/Battery | DCM230 family datasheet, 36x100x63 mm | Exact SKU STEP not located; both meters HOLD | G4 family models | Written order-code, range, auxiliary, shunt, wiring and Modbus reconciliation |
| Eastron SDM120-M MID | Family/catalog envelope 18x118x64 mm | Exact MID revision STEP not located | G4 envelope | Exact order code, dimensional drawing and terminal geometry |
| NG-DAQ-S3-R1 | Existing concept envelope 160x110x25 mm | Custom PCB not frozen | G5 board concept | KiCad schematic, MPNs, outline, stackup, isolation, ERC/DRC/DFM |
| ESP32-S3-WROOM-1-N16R8 | Espressif module page, 18x25.5x3.1 mm | Official STEP listed; binary not present in container build | G2 dimensional proxy + downloader | Download vendor STEP, verify revision/hash/license, replace proxy |
| AC load bank | Existing concept envelope 250x200x150 mm | No BOM, rating or thermal design | G5 concept | Select load steps, duty, thermal design, protection and enclosure |
| TS35 rail | Nominal TS35x7.5 section | Exact MPN/material/length not selected | G2 profile/layout reference | Select actual rail supplier and cut length |
| Backplate | v001 scene layout 1000x900x25 mm | No material/hole drawing | G5 layout envelope | Freeze material, thickness and hole/edge pattern |
| Full assembly | v001 authored translations | No clearance/collision/service review | G5 layout study | Layout, cable routing, thermal/access/electrical separation review |

## Official/source references

- PV: https://autosolar.es/pdf/Red-solar-165W-ficha.pdf
- EPEVER XTRA N: https://www.epever.com/upload/file/2108/XTRA-N-Manual-EN-V4.0%28ETL%29.pdf
- LiTech: https://litechpower.com/es/producto/lifepo4-12v-12-8v-100ah-battery-pack-lp12100gb001/
- EPEVER inverter: https://www.epever.com/upload/file/2108/IPower-Plus-Manual-EN-V2.1.pdf
- Eastron DCM230: https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf
- Eastron SDM120-M MID: https://www.eastrongroup.com/product/solar-pv-zero-export-meter/mid-din-rail-single-phase-multifunction-solar-pv-zero-export-meter.html
- Espressif: https://www.espressif.com/en/products/modules/esp32/esp32-s3-wroom-1
- Espressif OEM STEP: https://www.espressif.com/sites/default/files/3dmodel/ESP32-S3-WROOM-1%203D%20Model.STEP

A public download is not automatically licensed for redistribution. Keep vendor binaries in source/oem only after license/revision checks; do not replace them with proxies without updating evidence class and SHA-256.
