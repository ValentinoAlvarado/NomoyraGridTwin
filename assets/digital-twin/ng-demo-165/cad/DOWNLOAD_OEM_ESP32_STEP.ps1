$ErrorActionPreference = 'Stop'
$uri = 'https://www.espressif.com/sites/default/files/3dmodel/ESP32-S3-WROOM-1%203D%20Model.STEP'
$targetDir = Join-Path $PSScriptRoot 'source\oem'
$target = Join-Path $targetDir 'ESP32-S3-WROOM-1_OEM.step'
New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
if (Test-Path $target) { throw "No se sobrescribe el STEP OEM existente: $target. Revísalo primero." }
Invoke-WebRequest -Uri $uri -OutFile $target
if (-not (Test-Path $target) -or (Get-Item $target).Length -lt 1000) { throw 'La descarga no se completó o el archivo es demasiado pequeño.' }
$hash = Get-FileHash -Algorithm SHA256 -Path $target
[pscustomobject]@{ File=$target; Bytes=(Get-Item $target).Length; SHA256=$hash.Hash; Source=$uri; Status='OEM_SOURCE_DOWNLOADED_REQUIRES_REVISION_AND_LICENSE_REVIEW' } | Format-List
