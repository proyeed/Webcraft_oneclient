# Task B3: repack webcraft-B/patched-js into outputs\B3-<tag>.html under the shared lock and run all 140 jars to the
# mod-errors screen (shot + records + kiro-gui-check), VERBOSE log. Usage: run-full.ps1 <tag>
param([string]$Tag)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods'
$B = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:LOCK_WAIT = '5400'
$env:VERBOSE = '1'
$env:OUTDIR = "$H\logs\shots"; New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
$env:RECORDS_JSON = "$H\logs\B3-$Tag-all-records.json"
python "$H\tools\lock.py" take "$Tag-all"
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  python "$B\repack.py" pack "$O\B3-$Tag.html" 2>&1 | Select-Object -Last 2
  $out = python "$H\tools\kiro-D-run.py" "$O\B3-$Tag.html" --all 'wait:WebModErrorsScreen:600' 'sleep:10' 'shot:errors' 'records' 'tail:60' 2>&1
  [IO.File]::WriteAllLines("$H\logs\B3-$Tag-all.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  "log $H\logs\B3-$Tag-all.log"
  python "$B\kiro-gui-check.py" "$env:OUTDIR\B3-$Tag-errors.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
