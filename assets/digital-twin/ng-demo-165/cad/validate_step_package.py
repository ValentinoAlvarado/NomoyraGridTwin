#!/usr/bin/env python3
"""Independent STEP read, B-rep, bbox and SHA-256 validation."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
root=Path(__file__).resolve().parent
manifest=json.loads((root/'registers'/'asset_geometry_register.json').read_text(encoding='utf-8'))
results=[]
for item in manifest['assets']:
 p=root/'step'/item['file']; reader=STEPControl_Reader()
 status=reader.ReadFile(str(p)) if p.exists() else None
 ok=status==IFSelect_RetDone; shape=None
 if ok:
  reader.TransferRoots(); shape=reader.OneShape(); ok=not shape.IsNull()
 valid=BRepCheck_Analyzer(shape).IsValid() if ok else False
 bbox=None
 if ok:
  b=Bnd_Box(); BRepBndLib.Add_s(shape,b); x0,y0,z0,x1,y1,z1=b.Get()
  bbox=[round(x1-x0,3),round(y1-y0,3),round(z1-z0,3)]
 digest=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
 expected=item.get('expected_envelope_mm_xyz')
 bounds=(expected is None or (bbox is not None and all(abs(a-b)<=.5 for a,b in zip(expected,bbox))))
 passed=bool(ok and valid and bounds and digest==item['sha256'])
 results.append({'file':item['file'],'exists':p.exists(),'step_read':bool(ok),'brep_valid':bool(valid),'bbox_mm_xyz':bbox,'expected_bbox_mm_xyz':expected,'bounds_match':bounds,'sha256_match':digest==item['sha256'],'passed':passed})
report={'validator':'NG-DEMO-165-STEP-BREP-VALIDATOR','asset_count':len(results),'passed':sum(x['passed'] for x in results),'failed':sum(not x['passed'] for x in results),'result':'PASS' if all(x['passed'] for x in results) else 'FAIL','files':results}
print(json.dumps(report,ensure_ascii=False,indent=2))
raise SystemExit(0 if report['result']=='PASS' else 1)
