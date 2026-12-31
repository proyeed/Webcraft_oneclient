# Heavy step w2d5: one test, C2ME with only its worldgen modules (bisect of the world-gen stall). Starts no earlier
# than 10 minutes after this task's last release (conductor rule 23:05).
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
while ((Get-Date) -lt [datetime]'2026-12-24T23:31:30') { Start-Sleep 10 }
& "$H\tools\heavy.ps1" w2d6-worldgenonly "$H\logs\heavy-d6.log" powershell -NoProfile -File "$H\tools\d6-inner.ps1"

