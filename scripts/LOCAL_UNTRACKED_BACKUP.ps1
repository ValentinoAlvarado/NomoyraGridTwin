# Safe, non-destructive backup of the six reported untracked local paths.
# Run from the repository root:
#   powershell -ExecutionPolicy Bypass -File .\scripts\LOCAL_UNTRACKED_BACKUP.ps1
# This script does not run Git add/clean/reset/stash/checkout/restore commands.

$ErrorActionPreference = "Stop"

$repoRoot = (Get-Location).Path
$repoLeaf = Split-Path $repoRoot -Leaf

if ($repoLeaf -ne "NomoyraGridTwin" -or -not (Test-Path -LiteralPath (Join-Path $repoRoot ".git"))) {
    throw "Run this script from the root of C:\Projects\NomoyraGridTwin (the folder must contain .git)."
}

$targets = @(
    "apps/omniverse-streaming/public",
    "apps/platform-web/package-lock.json",
    "database/sql",
    "diagrams/architecture/NG_Data_And_Command_Planes.svg",
    "diagrams/architecture/NG_System_Context.svg",
    "diagrams/uml"
)

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$parent = Split-Path $repoRoot -Parent
$backupRoot = Join-Path $parent "NomoyraGridTwin_local_untracked_backup_$timestamp"

if (Test-Path -LiteralPath $backupRoot) {
    throw "Backup destination already exists; refusing to overwrite: $backupRoot"
}

New-Item -ItemType Directory -Path $backupRoot | Out-Null
$records = New-Object System.Collections.Generic.List[object]

foreach ($relative in $targets) {
    $source = Join-Path $repoRoot ($relative -replace "/", "\")
    $destination = Join-Path $backupRoot ($relative -replace "/", "\")

    if (-not (Test-Path -LiteralPath $source)) {
        $records.Add([pscustomobject]@{
            RelativePath = $relative
            Status = "NOT_FOUND"
            SourceFile = ""
            BackupFile = ""
            SourceSHA256 = ""
            BackupSHA256 = ""
            Match = $false
        })
        continue
    }

    $item = Get-Item -LiteralPath $source -Force

    if ($item.PSIsContainer) {
        $destinationParent = Split-Path $destination -Parent
        New-Item -ItemType Directory -Force -Path $destinationParent | Out-Null
        Copy-Item -LiteralPath $source -Destination $destination -Recurse -Force
        $sourceFiles = Get-ChildItem -LiteralPath $source -File -Force -Recurse
        foreach ($sourceFile in $sourceFiles) {
            $relativeFile = $sourceFile.FullName.Substring($repoRoot.Length).TrimStart("\")
            $backupFile = Join-Path $backupRoot $relativeFile
            $sourceHash = (Get-FileHash -LiteralPath $sourceFile.FullName -Algorithm SHA256).Hash
            $backupHash = (Get-FileHash -LiteralPath $backupFile -Algorithm SHA256).Hash
            $records.Add([pscustomobject]@{
                RelativePath = $relativeFile
                Status = "COPIED"
                SourceFile = $sourceFile.FullName
                BackupFile = $backupFile
                SourceSHA256 = $sourceHash
                BackupSHA256 = $backupHash
                Match = ($sourceHash -eq $backupHash)
            })
        }
        if ($sourceFiles.Count -eq 0) {
            $records.Add([pscustomobject]@{
                RelativePath = $relative
                Status = "EMPTY_DIRECTORY_COPIED"
                SourceFile = $source
                BackupFile = $destination
                SourceSHA256 = ""
                BackupSHA256 = ""
                Match = $true
            })
        }
    }
    else {
        $destinationParent = Split-Path $destination -Parent
        New-Item -ItemType Directory -Force -Path $destinationParent | Out-Null
        Copy-Item -LiteralPath $source -Destination $destination
        $sourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
        $backupHash = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash
        $records.Add([pscustomobject]@{
            RelativePath = $relative
            Status = "COPIED"
            SourceFile = $source
            BackupFile = $destination
            SourceSHA256 = $sourceHash
            BackupSHA256 = $backupHash
            Match = ($sourceHash -eq $backupHash)
        })
    }
}

$manifestPath = Join-Path $backupRoot "backup_manifest.csv"
$records | Export-Csv -LiteralPath $manifestPath -NoTypeInformation -Encoding UTF8

$failed = @($records | Where-Object { $_.Status -eq "COPIED" -and -not $_.Match })
Write-Host ""
Write-Host "Backup folder: $backupRoot"
Write-Host "Manifest:      $manifestPath"
Write-Host "Files copied:  $(@($records | Where-Object { $_.Status -eq 'COPIED' }).Count)"
Write-Host "Hash failures: $($failed.Count)"

if ($failed.Count -gt 0) {
    throw "Backup created, but one or more SHA-256 hashes do not match. Do not modify originals; inspect the manifest."
}

Write-Host "Backup completed. Original working-tree paths were not changed."
Write-Host "No Git staging, cleanup, reset, stash, checkout or restore was performed."
