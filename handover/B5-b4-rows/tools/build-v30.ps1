# Task B5: build the v30-based HTML the way B4-v4 was built, plus B5's recipe and entries.
# reapply.py on stock beta.70 with, in order: D 010 + 020, B3 030, B4 045-047, C2 040 + 041 (read-only), B5 048;
# ports: B5's entries (entries-build\b5-entries.json) first, then B4's (entries-b4), then D's; D's GPU relocations.
# Heavy step: runs under the shared lock (tools\lock.py, two slots). Usage: build-v30.ps1 <tag>
#   -> outputs\B5-<tag>.html, logs\B5-<tag>-reapply.log
param([string]$Tag)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows'
$H3 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B3-last-mods'
$H4 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers'
$C2 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C2-polydium-rest'
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
if (-not $env:LOCK_WAIT) { $env:LOCK_WAIT = '3000' }
python "$H\tools\lock.py" take "v30-B5-$Tag"
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  $r = @("$D\recipes\010-v29-hooks.json", "$D\recipes\020-updater-off.json", "$H3\recipes\030-b3-hooks.json",
         "$H4\recipes\045-b4-asynclogger.json", "$H4\recipes\046-b4-cwb-query.json", "$H4\recipes\047-b4-zip-engine.json",
         "$C2\recipes\040-ctor-wrapop.json", "$C2\recipes\041-gameconfig-gamedata.json") + @(Get-ChildItem "$H\recipes" -Filter '04*.json' | Sort-Object Name | ForEach-Object FullName)
  $args2 = @("$D\tools\reapply.py", "$O\D-webcraft-26.3.3-beta.70.html", "$O\B5-$Tag.html")
  foreach ($x in $r) { $args2 += @('--recipes', $x) }
  $args2 += @('--ports', "$H\entries-build", '--ports', "$H4\entries-b4", '--ports', "$D\ports", '--gpu', "$D\gpu-relocations.json", '--tag', "v30b5-$Tag")
  $env:NODE = 'C:\Program Files\KiroCrew\KiroCrew.exe'; $env:ELECTRON_RUN_AS_NODE = '1'
  $out = python @args2 2>&1
  [IO.File]::WriteAllLines("$H\logs\B5-$Tag-reapply.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  $out | Select-Object -Last 14
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
