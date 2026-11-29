# Launch NG-DEMO-165 STEP from the PyCharm terminal

Run from the PyCharm integrated PowerShell terminal at the repository root. The launcher invokes the existing Nomoyra Kit application through repo.bat, enables NVIDIA's HOOPS CAD converter backend, converts STEP to a temporary USD preview and opens it automatically in the Kit viewport.

```powershell
Set-Location C:\Projects\NomoyraGridTwin
git fetch origin
$ref = 'origin/feature/architecture-baseline-v0.2'
$launcherRel = 'assets/digital-twin/ng-demo-165/cad/launch_ng_demo_165_from_pycharm.ps1'
$launcher = Join-Path $env:TEMP 'launch_ng_demo_165_from_pycharm.ps1'
$content = & git show "${ref}:$launcherRel"
if ($LASTEXITCODE -ne 0) { throw 'Could not retrieve the Kit launcher' }
[System.IO.File]::WriteAllText($launcher, (($content -join "`n") + "`n"), [System.Text.UTF8Encoding]::new($false))
& $launcher -RepoRoot (Get-Location).Path -GitRef $ref
```

The launcher archives only the tracked CAD folder at the selected remote ref into a unique temporary directory. It sets `NG165_STEP_INPUT` and `NG165_USD_OUTPUT`, then runs the existing Nomoyra application using `repo.bat launch -n nomoyra.grid_twin.kit`, enables `omni.kit.converter.hoops_core`, and executes `kit_convert_and_open_step.py` inside Kit.

The Kit-side Python script calls `get_instance().create_converter_task(...)` from HOOPS Core, converts the STEP assembly to a temporary USD file, and opens it with `omni.usd.get_context().open_stage_async`. This is the supported backend for STEP/IGES; do not substitute the generic Asset Converter.

The Python script must not run with the Nomoyra `.venv`; `omni.*` modules are provided by Kit's embedded interpreter. The USD preview is temporary and does not overwrite v001/v002/v003 or modify the project working tree. It is the STEP assembly layout study, not final v004.

If Kit reports the HOOPS extension unavailable, inspect the Kit console/log for registry, licensing or native dependency errors. Do not silently bypass the error.

References:
- https://docs.omniverse.nvidia.com/extensions/latest/ext_cad-converter/manual.html
- https://docs.omniverse.nvidia.com/kit/docs/omni.kit.converter.hoops_core/512.0.0/SKILL.html
- https://docs.omniverse.nvidia.com/kit/docs/omni.usd/latest/omni.usd/omni.usd.UsdContext.html
