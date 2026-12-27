# W3: run one heavy step under the lock. Waits (1) 10 minutes after W's last release, (2) for the world-loading task's
# first turn: an 'E' lock line seen, or NotBefore passed. Usage: run-heavy.ps1 <tag> <inner.ps1> [NotBefore ISO]
param([string]$Tag, [string]$Inner, [string]$NotBefore = '')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$G = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
$last = (Get-Content "$G\lock-events.log" | Select-String ' W released own lock' | Select-Object -Last 1).Line.Substring(0, 19)
$gap = ([datetime]$last).AddMinutes(10).AddSeconds(10)
while ((Get-Date) -lt $gap) { Start-Sleep 10 }
if ($NotBefore) {
  $nb = [datetime]$NotBefore
  while ((Get-Date) -lt $nb) {
    $l = Get-Content "$G\browser.lock" -ErrorAction SilentlyContinue
    if ($l -and $l -match '^E') { "saw E lock: $l"; break }
    Start-Sleep 10
  }
}
& "$H\tools\heavy.ps1" $Tag "$H\logs\heavy-$Tag.log" powershell -NoProfile -File $Inner
