# Task B5: run all 140 jars (then Done, title, normal keys and F3+T) on an existing build (no repack) under the shared lock to the mod-errors screen, VERBOSE log,
# shot + records + kiro-gui-check, then the per-config mixin counts (tools\mixcount.js, read-only).
# Usage: run-full-html.ps1 <html path> <name>  -> logs\<name>.log, logs\<name>-records.json, logs\shots\<name>-errors.png
param([string]$Html, [string]$Name)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows'
if (-not $env:LOCK_WAIT) { $env:LOCK_WAIT = '5400' }
$env:VERBOSE = '1'
$env:OUTDIR = "$H\logs\shots"; New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
$env:SHOT_PREFIX = $Name
$env:RECORDS_JSON = "$H\logs\$Name-records.json"
python "$H\tools\lock.py" take $Name
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
$ProfArgs = @()
$slot = Get-Content "$H\logs\slot-$PID.txt" -ea 0
if ($slot -and $slot -ne '1') {
  # slot-2 run: its own output names and its own browser profile dir (conductor rules, 5:00 and 5:45 PM)
  $Name = "$Name-s$slot"; $env:SHOT_PREFIX = $Name; $env:RECORDS_JSON = "$H\logs\$Name-records.json"
  $ProfArgs = @('--profile', "$H\profiles\$Name")
}
"slot $(Get-Content "$H\logs\slot-$PID.txt" -ea 0), name $Name"
try {
  Remove-Item "$H\logs\VOID" -ea 0
  $w = Start-Process python -ArgumentList "$H\tools\lock.py",'watch',$PID -NoNewWindow -PassThru
  $log = "$H\logs\$Name.log"; [IO.File]::WriteAllText($log, '')
  python "$H\tools\kiro-D-run.py" $Html --all @ProfArgs 'wait:WebModErrorsScreen:600' 'sleep:10' 'shot:errors' 'records' "evalfile:$H\tools\asynccheck.js" "evalfile:$H\tools\mixcount.js" "evalfile:$H\tools\monprobe.js" 'click:740,641' 'wait:TitleScreen:180' 'sleep:8' 'shot:title' 'key:Tab' 'key:Tab' 'key:ArrowDown' 'key:a' 'chord:F3,T' 'sleep:45' 'shot:f3t' "evalfile:$H\tools\monprobe.js" 'tail:200' 2>&1 | ForEach-Object { [IO.File]::AppendAllText($log, "$_`r`n") }
  Stop-Process -Id $w.Id -ea 0
  if (Test-Path "$H\logs\VOID") { [IO.File]::AppendAllText($log, 'RUN VOID: ' + (Get-Content "$H\logs\VOID") + "`r`n") }
  "log $H\logs\$Name.log"
  python 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\kiro-gui-check.py' "$env:OUTDIR\$Name-errors.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
