# Heavy step w2d8: one test, C2ME without threading-lighting (bisect of the world-gen stall). Not before 10 minutes
# after this task's last release (12:07:02).
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
while ((Get-Date) -lt [datetime]'2026-12-25T12:17:10') { Start-Sleep 10 }
& "$H\tools\heavy.ps1" w2d8-nolight "$H\logs\heavy-d8.log" powershell -NoProfile -File "$H\tools\d8-inner.ps1"
