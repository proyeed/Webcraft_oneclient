# Task B3: repack webcraft-B/patched-js into outputs\B3-<tag>.html under the shared lock, run a subset to the title screen
# with kiro-D-run (VERBOSE: every [mods] line and console error), screenshot + records, GUI check, release, 2-minute gap.
# Usage: run-subset.ps1 <tag> <subset.json> [-Steps "wait:TitleScreen:300,sleep:5,..."]
param([string]$Tag, [string]$Subset, [string]$Steps = 'wait:TitleScreen:300|sleep:8|shot:title|records|tail:40')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers'
$B = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:LOCK_WAIT = '3000'
$env:VERBOSE = '1'
$env:OUTDIR = "$H\logs\shots"; New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
$name = [IO.Path]::GetFileNameWithoutExtension($Subset)
$env:RECORDS_JSON = "$H\logs\B4-$Tag-$name-records.json"
python "$H\tools\lock.py" take "$Tag-$name"
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  python "$B\repack.py" pack "$O\B4-$Tag.html" 2>&1 | Select-Object -Last 2
  Remove-Item "$H\logs\VOID" -ea 0
  $w = Start-Process python -ArgumentList "$H\tools\lock.py",'watch',$PID -NoNewWindow -PassThru
  $out = python "$H\tools\kiro-D-run.py" "$O\B4-$Tag.html" $Subset @($Steps -split '\|') 2>&1
  Stop-Process -Id $w.Id -ea 0
  if (Test-Path "$H\logs\VOID") { $out += 'RUN VOID: ' + (Get-Content "$H\logs\VOID") }
  [IO.File]::WriteAllLines("$H\logs\B4-$Tag-$name.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  "log $H\logs\B4-$Tag-$name.log"
  python "$B\kiro-gui-check.py" "$env:OUTDIR\B4-$Tag-title.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
