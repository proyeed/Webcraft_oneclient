# Task B3: check that B3's recipes and entries apply to v30 (stock beta.70 + Task D's recipes and ports), under the shared
# lock (it is a heavy step: the whole HTML is unpacked). Writes logs\B3-v30-reapply.log. Usage: check-v30.ps1 [-Write]
param([switch]$Write)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:LOCK_WAIT = '3000'
python "$H\tools\lock.py" take 'v30-reapply'
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  # B3 entries first: B3 replaces two v29 entries of the same original class (Async Logger, ModernFix early config);
  # reapply keeps the first entry it reads for an original, so the B3 folder goes before Task D's 000-v29-ports.json.
  $args2 = @("$D\tools\reapply.py", "$O\D-webcraft-26.3.3-beta.70.html", "$O\B3-v30-reapply.html",
             '--recipes', "$D\recipes\010-v29-hooks.json", '--recipes', "$D\recipes\020-updater-off.json", '--recipes', "$H\recipes\030-b3-hooks.json",
             '--ports', "$H\entries-b3", '--ports', "$D\ports", '--gpu', "$D\gpu-relocations.json", '--tag', 'v30b3')
  if (-not $Write) { $args2 += '--dry-run' }
  $env:NODE = 'C:\Program Files\KiroCrew\KiroCrew.exe'; $env:ELECTRON_RUN_AS_NODE = '1'
  $out = python @args2 2>&1
  [IO.File]::WriteAllLines("$H\logs\B3-v30-reapply.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  $out | Select-Object -Last 20
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
