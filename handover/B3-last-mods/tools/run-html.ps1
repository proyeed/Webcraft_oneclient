# Task B3: run an existing build (no repack) on a subset under the shared lock, like run-subset.ps1.
# Usage: run-html.ps1 <html path> <subset.json> <log name> [-Steps "..."]
param([string]$Html, [string]$Subset, [string]$Name, [string]$Steps = 'wait:TitleScreen:300,sleep:8,shot:title,records,tail:40')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods'
$env:LOCK_WAIT = '3000'
$env:VERBOSE = '1'
$env:OUTDIR = "$H\logs\shots"; New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
$env:SHOT_PREFIX = $Name
$env:RECORDS_JSON = "$H\logs\$Name-records.json"
python "$H\tools\lock.py" take $Name
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  $out = python "$H\tools\kiro-D-run.py" $Html $Subset @($Steps -split ',') 2>&1
  [IO.File]::WriteAllLines("$H\logs\$Name.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  "log $H\logs\$Name.log"
  python 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\kiro-gui-check.py' "$env:OUTDIR\$Name-title.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
