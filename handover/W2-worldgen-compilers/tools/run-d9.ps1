# Heavy step w2d9: one test, C2ME without fixes-worldgen-threading-issues. Not before 10 minutes after the 12:23:21 release.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
while ((Get-Date) -lt [datetime]'2026-12-25T12:33:30') { Start-Sleep 10 }
& "$H\tools\heavy.ps1" w2d9-nowgthr "$H\logs\heavy-d9.log" powershell -NoProfile -File "$H\tools\d9-inner.ps1"
