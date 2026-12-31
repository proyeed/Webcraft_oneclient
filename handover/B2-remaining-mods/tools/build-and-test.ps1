# Task B: take the shared lock, repack webcraft-B/patched-js into outputs\B-<tag>.html, run the subset test,
# write a UTF-8 log, release the lock. Usage: build-and-test.ps1 <tag> <subset.json|--all> [-NoPack]
param([string]$Tag, [string]$Subset, [switch]$NoPack)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods'
$B = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:LOCK_WAIT = '3000'
$env:POST_WAIT = '5'   # keep each test short (conductor rule)
python "$H\tools\lock.py" take $Tag
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  if (-not $NoPack) { python "$B\repack.py" pack "$O\B-$Tag.html" 2>&1 | Select-Object -Last 2 }
  $name = if ($Subset -eq '--all') { 'all' } else { [IO.Path]::GetFileNameWithoutExtension($Subset) }
  $log = "$H\logs\B-$Tag-$name.log"
  $out = python "$B\kiro-gui-test.py" "B-$Tag.html" $Subset 2>&1
  [IO.File]::WriteAllLines($log, [string[]]$out, (New-Object Text.UTF8Encoding $false))
  "log $log"
  python "$B\kiro-gui-check.py" "$B\B-$Tag-modtest.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes so other tasks get a turn (conductor rule)
}

