#!/usr/bin/env python3
"""Build NG-DEMO-165 parametric STEP geometry using NGEP-1 evidence classes.

All dimensions are millimetres. G4/G5 proxies are not OEM CAD or fabrication
models. Bounds, evidence classes, hashes and unresolved features are registered.
"""
from __future__ import annotations
import csv, hashlib, json
from pathlib import Path
from typing import Callable
import cadquery as cq
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer

ROOT=Path(__file__).resolve().parent
STEP=ROOT/'step'; REG=ROOT/'registers'
STEP.mkdir(parents=True,exist_ok=True); REG.mkdir(parents=True,exist_ok=True)

ASSETS={
 'PV-MODULE-001': dict(file='01_PV_Module_CSUN165-36M_RECONSTRUCTION.step',model='CSUN165-36M',maker='CSUN',dims=(1480.,670.,35.),evidence='G4_ENVELOPE_FROM_SECONDARY_DATASHEET',source='https://autosolar.es/pdf/Red-solar-165W-ficha.pdf',confidence='Third-party external dimensions; physical nameplate/revision pending',unknown=['OEM revision','frame section','mounting holes','junction box coordinates','connectors','cell layout']),
 'MPPT-001': dict(file='02_MPPT_EPEVER_XTRA2210N-XDS2_RECONSTRUCTION.step',model='XTRA2210N-XDS2',maker='EPEVER',dims=(158.,217.,56.5),evidence='G2_G4_OEM_FAMILY_DIMENSION_ENVELOPE',source='https://www.epever.com/upload/file/2108/XTRA-N-Manual-EN-V4.0%28ETL%29.pdf',confidence='XTRA N family envelope; exact XDS2 suffix/revision pending',unknown=['hole coordinates','terminal pitch/covers','LCD/control positions','vents','RS485 connector'],stage_dims=(217.,158.,56.5),orientation_note='STEP X=158 width, Y=217 height, Z=56.5 depth; legacy v001 proxy stores X=217,Y=158,Z=56.5. Inspect and explicitly resolve in v004; do not distort source STEP.'),
 'BESS-BATTERY-001': dict(file='03_Battery_LiTech_LP12100GB001_RECONSTRUCTION.step',model='LP12100GB001',maker='LiTech Power',dims=(282.,225.,225.),evidence='G4_OEM_PUBLISHED_EXTERNAL_ENVELOPE',source='https://litechpower.com/es/producto/lifepo4-12v-12-8v-100ah-battery-pack-lp12100gb001/',confidence='OEM external envelope; terminal/BMS drawing pending',unknown=['M8 centers/heights','BMS connector/pinout','seams/handles/vents','internal cells']),
 'INVERTER-001': dict(file='04_Inverter_EPEVER_IP500-12-Plus_RECONSTRUCTION.step',model='IP500-12-Plus',maker='EPEVER',dims=(286.,163.5,78.),evidence='G4_OEM_MANUAL_EXTERNAL_ENVELOPE',source='https://www.epever.com/upload/file/2108/IPower-Plus-Manual-EN-V2.1.pdf',confidence='OEM manual external dimensions; regional revision pending',unknown=['mounting holes','fans/vents','DC/AC terminal coordinates','RJ45 position']),
 'METER-DC-PV-001': dict(file='05A_DC_Meter_PV_Eastron_DCM230_HOLD_RECONSTRUCTION.step',model='DCM230 family / exact SKU HOLD',maker='Eastron',dims=(36.,100.,63.),evidence='G4_OEM_CATALOG_FAMILY_ENVELOPE_HOLD',source='https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf',confidence='Family enclosure only; exact order code unresolved',unknown=['full SKU','minimum voltage','auxiliary wiring','shunt','terminal covers','Modbus map'],selection='HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED'),
 'METER-DC-BAT-001': dict(file='05B_DC_Meter_Battery_Eastron_DCM230_HOLD_RECONSTRUCTION.step',model='DCM230 family / exact SKU HOLD',maker='Eastron',dims=(36.,100.,63.),evidence='G4_OEM_CATALOG_FAMILY_ENVELOPE_HOLD',source='https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf',confidence='Family enclosure only; exact order code unresolved',unknown=['full SKU','minimum voltage','auxiliary wiring','shunt','terminal covers','Modbus map'],selection='HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED'),
 'METER-AC-001': dict(file='06_AC_Meter_Eastron_SDM120-M_MID_RECONSTRUCTION.step',model='SDM120-M MID',maker='Eastron',dims=(18.,118.,64.),evidence='G4_OEM_CATALOG_ENVELOPE_ORDER_CODE_PENDING',source='https://www.eastrongroup.com/product/solar-pv-zero-export-meter/mid-din-rail-single-phase-multifunction-solar-pv-zero-export-meter.html',confidence='Family envelope; exact MID order code/revision pending',unknown=['terminal geometry','DIN clip','front panel','exact MID revision']),
 'DAQ-PCB-001': dict(file='07_NG-DAQ-S3-R1_BOARD_CONCEPT.step',model='NG-DAQ-S3-R1',maker='Nomoyra',dims=(160.,110.,25.),evidence='G5_CONCEPT_NOT_FROZEN_PCB',source=None,confidence='Concept envelope only; no released PCB',unknown=['outline','holes','stackup','MPNs','connector positions','power tree','isolation','ERC/DRC/DFM']),
 'ESP32-S3-WROOM-1-N16R8': dict(file='08_ESP32-S3-WROOM-1-N16R8_PARAMETRIC_PROXY.step',model='ESP32-S3-WROOM-1-N16R8',maker='Espressif',dims=(18.,25.5,3.1),evidence='G2_OFFICIAL_DATASHEET_DIMENSIONAL_PROXY_OEM_STEP_AVAILABLE',source='https://www.espressif.com/en/products/modules/esp32/esp32-s3-wroom-1',official_step='https://www.espressif.com/sites/default/files/3dmodel/ESP32-S3-WROOM-1%203D%20Model.STEP',confidence='External envelope; proxy not official STEP geometry',unknown=['shield contour/pin coplanarity','redistribution terms']),
 'LOAD-BANK-001': dict(file='09_AC_LoadBank_CONCEPT_ENVELOPE.step',model='RESISTIVE_LOAD_BANK_CONCEPT',maker='Nomoyra',dims=(250.,200.,150.),evidence='G5_CONCEPT_NO_BOM_OR_THERMAL_RATING',source=None,confidence='Illustrative envelope only',unknown=['resistor MPN/rating','duty','thermal limits','airflow','guards','protection']),
}

LAYOUT_CM={'PV-MODULE-001':(-105,34,0),'MPPT-001':(52,100,13),'BESS-BATTERY-001':(76,12,-20),'INVERTER-001':(92,43,15),'METER-DC-PV-001':(34,132,13),'METER-DC-BAT-001':(42,132,13),'METER-AC-001':(51,130,13),'DAQ-PCB-001':(83,112,13),'LOAD-BANK-001':(130,12,-5)}
def box(x,y,z,c=(0,0,0)): return cq.Workplane('XY').box(x,y,z).translate(c)
def rounded(x,y,z,r=2):
 w=box(x,y,z)
 try: return w.edges().fillet(r) if r else w
 except Exception: return w
def compound(parts): return cq.Compound.makeCompound([s for p in parts for s in (p.solids().vals() if isinstance(p,cq.Workplane) else [p])])
def pv():
 L,W,T=ASSETS['PV-MODULE-001']['dims']; return compound([rounded(L,W,T,3),box(L-36,W-36,.8,(0,0,T/2-.45)),box(L-52,W-52,.35,(0,0,T/2-.25))])
def mppt():
 W,H,D=ASSETS['MPPT-001']['dims']; p=[rounded(W,H,D,5),box(W*.34,H*.16,.7,(0,H*.10,-D/2+.35))]
 for x in (-W*.27,0,W*.27): p.append(box(W*.08,H*.05,.5,(x,-H*.16,-D/2+.25)))
 for i in range(7): p.append(box(1,H*.48,D*.52,(-W*.36+i*W*.12,0,D*.18)))
 return compound(p)
def battery():
 L,H,D=ASSETS['BESS-BATTERY-001']['dims']; p=[rounded(L,H-6,D,6).translate((0,-3,0)),box(L*.92,1,D*.92,(0,H*.25,0))]
 for x in (-L*.18,L*.18):
  p.append(box(25,2,25,(x,H/2-5,0)))
  p.append(cq.Workplane('XY').circle(4).extrude(4).rotate((0,0,0),(1,0,0),90).translate((x,H/2,0)))
 return compound(p)
def inverter():
 L,H,D=ASSETS['INVERTER-001']['dims']; p=[rounded(L,H,D,5),box(L*.28,H*.17,.8,(0,H*.17,-D/2+.4))]
 for x in (-L*.27,L*.27): p.append(cq.Workplane('XY').circle(2.5).extrude(.8).translate((x,H*.15,-D/2)))
 for i in range(9): p.append(box(L*.7,1,.7,(0,-H*.34+i*H*.085,D/2-.35)))
 return compound(p)
def meter(W,H,D):
 p=[rounded(W,H,D,2),box(W*.68,H*.22,.7,(0,H*.2,-D/2+.35)),cq.Workplane('XY').circle(max(1.5,min(W,H)*.035)).extrude(.6).translate((0,-H*.18,-D/2)),box(W*.82,H*.10,D*.8,(0,H*.4,0)),box(W*.82,H*.10,D*.8,(0,-H*.4,0)),box(W*.45,4,2,(0,-H*.46,D/2-1.2))]
 return compound(p)
def daq():
 L,W,H=ASSETS['DAQ-PCB-001']['dims']; mx,my=-L*.24,W*.16
 p=[box(L,W,1.6,(0,0,-H/2+.8)),rounded(18,25.5,3.1,.6).translate((mx,my,1.6)),box(8,7,.5,(mx,my+8,4))]
 for x in (-L*.36,-L*.12,L*.12,L*.36): p.append(box(18,9,9,(x,-W*.37,8)))
 p.append(box(9,7,3.5,(L*.43,W*.20,2.8)))
 for x in (-L*.35,L*.35): p.append(box(16,11,8,(x,W*.38,8.5)))
 return compound(p)
def esp():
 L,W,H=ASSETS['ESP32-S3-WROOM-1-N16R8']['dims']; p=[rounded(L,W,H,.6)]
 for y in (-W*.42,W*.42):
  for i in range(19): p.append(box(1,.7,.15,(-L*.42+i*L*.84/18,y,-H/2+.075)))
 p.append(box(L*.8,W*.47,.25,(0,-W*.08,H/2-.2))); return compound(p)
def loadbank():
 L,W,H=ASSETS['LOAD-BANK-001']['dims']; p=[rounded(L,W,H,4)]
 for i in range(4): p.append(box(L*.12,W*.45,H*.36,(-L*.30+i*L*.20,W*.10,H*.18)))
 p.append(cq.Workplane('XY').circle(35).extrude(2).translate((0,0,-H/2))); return compound(p)
def rail(length=400):
 pts=[(-17.5,0),(17.5,0),(17.5,1.2),(14.2,1.2),(13.1,2.2),(13.1,6.3),(11.6,7.5),(-11.6,7.5),(-13.1,6.3),(-13.1,2.2),(-14.2,1.2),(-17.5,1.2)]
 return cq.Workplane('XY').polyline(pts).close().extrude(length).translate((0,0,-length/2))
def plate(): return rounded(1000,900,25,1)
BUILDERS:dict[str,Callable]={ 'PV-MODULE-001':pv,'MPPT-001':mppt,'BESS-BATTERY-001':battery,'INVERTER-001':inverter,'METER-DC-PV-001':lambda:meter(36,100,63),'METER-DC-BAT-001':lambda:meter(36,100,63),'METER-AC-001':lambda:meter(18,118,64),'DAQ-PCB-001':daq,'ESP32-S3-WROOM-1-N16R8':esp,'LOAD-BANK-001':loadbank}
def check_step(path):
 r=STEPControl_Reader(); status=r.ReadFile(str(path))
 if status!=IFSelect_RetDone: raise RuntimeError(f'STEP read failed: {path.name}')
 r.TransferRoots(); shape=r.OneShape()
 if shape.IsNull() or not BRepCheck_Analyzer(shape).IsValid(): raise RuntimeError(f'Invalid B-rep: {path.name}')
 b=Bnd_Box(); BRepBndLib.Add_s(shape,b); a,c,d,e,f,g=b.Get(); return [round(e-a,3),round(f-c,3),round(g-d,3)]
def export(shape,path):
 cq.exporters.export(shape,str(path),exportType='STEP'); return check_step(path)
def main():
 rows=[]; shapes={}
 for key,a in ASSETS.items():
  shape=BUILDERS[key](); shapes[key]=shape; path=STEP/a['file']; bbox=export(shape,path)
  if any(abs(x-y)>1 for x,y in zip(bbox,a['dims'])): raise RuntimeError(f'Bounds mismatch {key}: {bbox}/{a["dims"]}')
  rows.append({'asset_key':key,'file':path.name,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'expected_envelope_mm_xyz':list(a['dims']),'step_bbox_mm_xyz':bbox,'evidence_class':a['evidence'],'manufacturer':a['maker'],'model':a['model'],'source_url':a.get('source'),'official_step_url':a.get('official_step'),'confidence':a['confidence'],'not_verified':a['unknown'],'selection_status':a.get('selection'),'stage_manifest_dimensions_mm_xyz':list(a['stage_dims']) if a.get('stage_dims') else None,'orientation_reconciliation_required':bool(a.get('stage_dims')),'orientation_note':a.get('orientation_note')})
 rail_path=STEP/'10_DIN_TS35x7.5_400mm_LAYOUT_REFERENCE.step'; rail_bbox=export(rail(),rail_path)
 plate_path=STEP/'11_NG-DEMO-165_Backplate_1000x900x25_LAYOUT.step'; plate_bbox=export(plate(),plate_path)
 assy=cq.Assembly(name='NG-DEMO-165_LAYOUT_STUDY_NOT_FABRICATION')
 for key,shape in shapes.items():
  if key in LAYOUT_CM:
   x,y,z=LAYOUT_CM[key]; assy.add(shape,name=key,loc=cq.Location(cq.Vector(x*10,y*10,z*10)))
 assy.add(plate(),name='MOUNTING_BACKPLATE_LAYOUT_1000x900x25',loc=cq.Location(cq.Vector(780,800,80)))
 assy.add(rail(),name='DIN_TS35x7.5_LENGTH400_LAYOUT',loc=cq.Location(cq.Vector(780,800,110)))
 assy_path=STEP/'12_NG-DEMO-165_Assembly_Layout_Study.step'; assy.save(str(assy_path),exportType='STEP'); assy_bbox=check_step(assy_path)
 extras=[
  {'asset_key':'MNT-DIN-TS35-400','file':rail_path.name,'expected_envelope_mm_xyz':None,'step_bbox_mm_xyz':rail_bbox,'evidence_class':'G2_STANDARD_PROFILE_WITH_LAYOUT_LENGTH_ASSUMPTION','manufacturer':'Generic standard profile','model':'TS35x7.5','source_url':'https://www.en-standard.eu/bs-en-60715-2017-dimensions-of-low-voltage-switchgear-and-controlgear-standardized-mounting-rails-for-mechanical-support-of-electrical-devices-in-switchgear-and-controlgear-installations/','confidence':'Nominal profile; 400mm length and formed details are layout assumptions','not_verified':['rail MPN','material','thickness variant','cut length']},
  {'asset_key':'MNT-BACKPLATE-001','file':plate_path.name,'expected_envelope_mm_xyz':[1000,900,25],'step_bbox_mm_xyz':plate_bbox,'evidence_class':'G5_EXISTING_USD_LAYOUT_ENVELOPE','manufacturer':'Nomoyra layout study','model':'InstrumentBackplate','source_url':None,'confidence':'Inherited v001 layout envelope; not released for fabrication','not_verified':['material','hole pattern','edge distances','thickness/material selection']},
  {'asset_key':'NG-DEMO-165-ASM-LAYOUT','file':assy_path.name,'expected_envelope_mm_xyz':None,'step_bbox_mm_xyz':assy_bbox,'evidence_class':'G5_LAYOUT_STUDY_ASSEMBLY','manufacturer':'Nomoyra','model':'NG-DEMO-165_LAYOUT_STUDY','source_url':None,'confidence':'v001 translations; not final mechanical mounting layout','not_verified':['collision/clearance','mounting hardware','cable paths','service access','thermal clearances','electrical separation']}
 ]
 for x in extras:
  path=STEP/x['file']; x.update({'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}); rows.append(x)
 manifest={'schema_version':'1.0','package':'NG-DEMO-165-CAD-RECONSTRUCTION-PACKAGE','generated_by':'build_ng_demo_165_cad_package.py','units':'mm','axis_convention':'X=width/long axis; Y=vertical; Z=depth; assembly inherits v001 Y-up translations','protocol':'NGEP-1 Nomoyra Geometry Evidence Protocol','warning':'STEP files are reconstructions/envelopes/concept proxies, not OEM CAD or fabrication release. Unknown connectors, terminals, holes and safety clearances are not implied.','known_reconciliation_flags':[{'asset_key':'MPPT-001','type':'STAGE_PROXY_AXIS_ORIENTATION_MISMATCH','step_bbox_mm_xyz':[158,217,56.5],'legacy_stage_manifest_bbox_mm_xyz':[217,158,56.5],'action':'Inspect v003 import and explicitly resolve in v004; do not distort STEP source.'}],'assets':rows,'oem_step_downloads':[{'asset_key':'ESP32-S3-WROOM-1-N16R8','vendor':'Espressif','url':ASSETS['ESP32-S3-WROOM-1-N16R8']['official_step'],'status':'OEM STEP listed by vendor; local package contains dimensional proxy until downloaded','note':'Replace proxy only after checking downloaded file, revision and redistribution terms.'}]}
 (REG/'asset_geometry_register.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 fields=['asset_key','file','bytes','sha256','evidence_class','step_bbox_mm_xyz','manufacturer','model','source_url','stage_manifest_dimensions_mm_xyz','orientation_reconciliation_required','orientation_note']
 with (REG/'STEP_DELIVERY_MANIFEST.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
  for row in rows: w.writerow({k:json.dumps(row.get(k),ensure_ascii=False) if isinstance(row.get(k),(list,dict)) else row.get(k) for k in fields})
 print(json.dumps({'status':'STEP_PACKAGE_BUILT','cadquery_version':getattr(cq,'__version__','unknown'),'file_count':len(rows),'files':rows},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
