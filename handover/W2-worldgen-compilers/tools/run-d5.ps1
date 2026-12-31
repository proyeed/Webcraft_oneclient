# Heavy step w2d5: one test, C2ME without rewrites-chunk-system (bisect of the world-gen stall). Starts no earlier
# than 10 minutes after this task's last release (conductor rule 23:05).
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
while ((Get-Date) -lt [datetime]'2026-12-24T23:17:00') { Start-Sleep 10 }
& "$H\tools\heavy.ps1" w2d5-nochunksys "$H\logs\heavy-d5.log" powershell -NoProfile -File "$H\tools\d5-inner.ps1"
