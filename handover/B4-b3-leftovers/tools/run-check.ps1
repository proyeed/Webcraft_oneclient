# Task B3 functional check on an existing build (no repack), under the shared lock: title screen, Async Logger queue
# state, F11 fullscreen on/off through cwb + 26.3 Window + the browser Fullscreen API, ukulib button, records.
# Usage: run-check.ps1 <html> <subset.json> <name>
param([string]$Html, [string]$Subset, [string]$Name)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers'
$env:LOCK_WAIT = '5400'
$env:VERBOSE = '1'
$env:OUTDIR = "$H\logs\shots"; New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
$env:SHOT_PREFIX = $Name
$env:RECORDS_JSON = "$H\logs\$Name-records.json"
$q = "String(!!(globalThis.__webcraftAsyncLog&&globalThis.__webcraftAsyncLog.on))+' cap='+String(globalThis.__webcraftAsyncLog&&globalThis.__webcraftAsyncLog.cap)+' queued='+String(globalThis.__webcraftAsyncLog&&globalThis.__webcraftAsyncLog.q.length)"
$fs = "'fullscreen='+String(!!document.fullscreenElement)"
$steps = @('wait:TitleScreen:300', 'sleep:8', 'shot:title', "eval:$q", "eval:$fs", 'key:F11', 'sleep:5', "eval:$fs", 'shot:fullscreen',
           'key:F11', 'sleep:5', "eval:$fs", 'records', 'tail:30')
python "$H\tools\lock.py" take $Name
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  $out = python "$H\tools\kiro-D-run.py" $Html $Subset @steps 2>&1
  [IO.File]::WriteAllLines("$H\logs\$Name.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  "log $H\logs\$Name.log"
  python 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\kiro-gui-check.py' "$env:OUTDIR\$Name-title.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
