# Heavy step w2d10: one test, C2ME without fixes-general-threading and notickvd. Not before 10 minutes after the previous release.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$last = (Get-Content 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\lock-events.log' | Select-String ' W released own lock' | Select-Object -Last 1).Line.Substring(0, 19)
$notBefore = ([datetime]$last).AddMinutes(10).AddSeconds(10)
while ((Get-Date) -lt $notBefore) { Start-Sleep 10 }
& "$H\tools\heavy.ps1" w2d11-nogen "$H\logs\heavy-d11.log" powershell -NoProfile -File "$H\tools\d11-inner.ps1"

