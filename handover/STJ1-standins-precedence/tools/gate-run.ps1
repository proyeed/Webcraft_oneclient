# STJ1: start a p4go run only when >= 7 GB RAM is free AND at most one other test browser lock is held (conductor 6:54 PM rule).
param([string]$Tag)
$H = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover"; $S = "$H\STJ1-standins-precedence"; $T = "$S\tools"
$K = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks"
while ($true) {
  $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
  $held = @(Get-ChildItem "$K\browser*.lock" -EA 0).Count
  "{0} gate: free {1:N2} GB, locks held {2}" -f (Get-Date -Format HH:mm:ss), $free, $held
  if ($free -ge 7 -and $held -le 1) { break }
  Start-Sleep 30
}
Remove-Item Env:E_LOCK_FIRST -EA 0
$env:EXTRA_JARS = "$H\P1-preview\webcraft-awt-standins.jar"; $env:T21_HEADED = "1"; $env:P4_MAX = "1500"
python "$T\p4go.py" $Tag "$S\build\webcraft-v31-preview-b93-22s-lithium.html" --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" shot:lobby0 stay:120 "probe:$T\probe-screen.js" shot:lobby1
"rc=$LASTEXITCODE"
