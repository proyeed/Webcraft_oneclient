# Heavy step w2d7: one test, C2ME without opts-scheduling (bisect of the world-gen stall). Waits for the world-loading
# task's first turn after the restart (its E lock line or 11:55 AM), per conductor note 2026-12-25 11:40.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
while ((Get-Date) -lt [datetime]'2026-12-25T11:55:00') { Start-Sleep 10 }
& "$H\tools\heavy.ps1" w2d7-nosched "$H\logs\heavy-d7.log" powershell -NoProfile -File "$H\tools\d7-inner.ps1"
