[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$RepoRoot,
    [Parameter(Mandatory=$true)][string]$GitRef
)
$ErrorActionPreference = 'Stop'
$RepoRoot = (Resolve-Path $RepoRoot).Path
$repoBat = Join-Path $RepoRoot 'repo.bat'
if (-not (Test-Path $repoBat)) { throw "No existe repo.bat en $RepoRoot" }
if (-not (Test-Path (Join-Path $RepoRoot 'source\apps\nomoyra.grid_twin.kit'))) {
    throw 'No existe source/apps/nomoyra.grid_twin.kit. No se puede lanzar la app de Nomoyra.'
}

$short = ([Guid]::NewGuid().ToString('N')).Substring(0,8)
$work = Join-Path $env:TEMP "NG165_KIT_LAUNCH_$short"
$archive = "$work.zip"
$cadRel = 'assets/digital-twin/ng-demo-165/cad'
$assemblyRel = 'step/12_NG-DEMO-165_Assembly_Layout_Study.step'
$oldInput = $env:NG165_STEP_INPUT
$oldOutput = $env:NG165_USD_OUTPUT

try {
    New-Item -ItemType Directory -Path $work -Force | Out-Null
    & git -C $RepoRoot archive --format=zip --output=$archive $GitRef $cadRel
    if ($LASTEXITCODE -ne 0) { throw "git archive failed for $GitRef" }

    $unpack = Join-Path $work 'package'
    Expand-Archive -LiteralPath $archive -DestinationPath $unpack
    $cadDir = Join-Path $unpack 'assets\digital-twin\ng-demo-165\cad'
    $stepInput = Join-Path $cadDir $assemblyRel
    $kitScript = Join-Path $cadDir 'kit_convert_and_open_step.py'
    if (-not (Test-Path $stepInput)) { throw "STEP assembly not found: $stepInput" }
    if (-not (Test-Path $kitScript)) { throw "Kit runner not found in CAD package: $kitScript" }

    $outDir = Join-Path $work 'usd-preview'
    New-Item -ItemType Directory -Path $outDir -Force | Out-Null
    $usdOutput = Join-Path $outDir 'NG_DEMO_165_Assembly_Layout_Study.usd'
    $env:NG165_STEP_INPUT = $stepInput
    $env:NG165_USD_OUTPUT = $usdOutput

    Write-Host 'Launching Nomoyra Grid Twin from PyCharm terminal...' -ForegroundColor Cyan
    Write-Host "STEP: $stepInput"
    Write-Host "USD preview: $usdOutput"
    Write-Host 'HOOPS STEP converter: omni.kit.converter.hoops_core'

    Push-Location $RepoRoot
    try {
        & $repoBat launch -n nomoyra.grid_twin.kit -- --enable omni.kit.converter.hoops_core --exec $kitScript
        if ($LASTEXITCODE -ne 0) {
            throw "Nomoyra Kit exited with code $LASTEXITCODE. Review Kit console/log for extension or HOOPS errors."
        }
    }
    finally {
        Pop-Location
    }

    if (Test-Path $usdOutput) {
        Write-Host "USD preview created: $usdOutput" -ForegroundColor Green
    }
}
finally {
    $env:NG165_STEP_INPUT = $oldInput
    $env:NG165_USD_OUTPUT = $oldOutput
}
