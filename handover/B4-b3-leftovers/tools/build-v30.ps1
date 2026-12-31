# Task B4: build the v30-based HTML: stock beta.70 + Task D's recipes 010/020 + B3's 030 + B4's recipes (recipes\04*.json)
# + B4's entries (entries-b4, before Task D's ports: reapply keeps the first entry it reads for an original class)
# + Task D's GPU relocations. Heavy step (the whole HTML is unpacked), so it runs under the shared lock.
# Usage: build-v30.ps1 <tag> [-Extra <recipe json>...]   writes outputs\B4-<tag>.html and logs\B4-<tag>-reapply.log
param([string]$Tag, [string[]]$Extra = @())
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers'
$H3 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
if (-not $env:LOCK_WAIT) { $env:LOCK_WAIT = '3000' }
python "$H\tools\lock.py" take "v30-$Tag"
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  $args2 = @("$D\tools\reapply.py", "$O\D-webcraft-26.3.3-beta.70.html", "$O\B4-$Tag.html",
             '--recipes', "$D\recipes\010-v29-hooks.json", '--recipes', "$D\recipes\020-updater-off.json", '--recipes', "$H3\recipes\030-b3-hooks.json")
  foreach ($r in (Get-ChildItem "$H\recipes" -Filter '04*.json' | Sort-Object Name)) { $args2 += @('--recipes', $r.FullName) }
  foreach ($r in ($Extra -join ',' -split ',' | Where-Object { $_ })) { $args2 += @('--recipes', $r) }
  $args2 += @('--ports', "$H\entries-b4", '--ports', "$D\ports", '--gpu', "$D\gpu-relocations.json", '--tag', "v30b4-$Tag")
  $env:NODE = 'C:\Program Files\KiroCrew\KiroCrew.exe'; $env:ELECTRON_RUN_AS_NODE = '1'
  $out = python @args2 2>&1
  [IO.File]::WriteAllLines("$H\logs\B4-$Tag-reapply.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  $out | Select-Object -Last 12
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
