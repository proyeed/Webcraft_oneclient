# QP1: start a p4go run only when >= 7 GB RAM is free AND at most one other test browser lock is held.
# usage: gate-run.ps1 -Tag qp1a [-Page <html>]   (records how many other locks were held at start)
param([string]$Tag, [string]$Page = "")
$H = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover"; $S = "$H\QP1-quickpack-loop-budget"; $T = "$S\tools"
if (-not $Page) { $Page = "$S\build\webcraft-v31-preview-b93-23-lithium-qp1.html" }
$K = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks"
while ($true) {
  $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
  $locks = @(Get-ChildItem "$K\browser*.lock" -EA 0)
  "{0} gate: free {1:N2} GB, locks held {2}: {3}" -f (Get-Date -Format HH:mm:ss), $free, $locks.Count, (($locks | % { (Get-Content $_.FullName -Raw).Trim() }) -join ' | ')
  if ($free -ge 7 -and $locks.Count -le 1) { break }
  Start-Sleep 30
}
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "$T\loadmon.ps1", '-Tag', $Tag
Remove-Item Env:E_LOCK_FIRST -EA 0
$env:EXTRA_JARS = "$H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar"; $env:T21_HEADED = "1"; $env:P4_MAX = "1500"
python "$T\p4go.py" $Tag $Page --all "until:$T\probe-ready.js:900" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-screen.js" shot:lobby0 stay:60 "probe:$T\probe-screen.js" shot:lobby1
"rc=$LASTEXITCODE"
$P = "$S\prof-$Tag"; if (Test-Path $P) { Remove-Item -Recurse -Force $P -EA 0 }; "profile deleted: " + (-not (Test-Path $P))
"{0} end; locks now: {1}" -f (Get-Date -Format HH:mm:ss), ((@(Get-ChildItem "$K\browser*.lock" -EA 0) | % { (Get-Content $_.FullName -Raw).Trim() }) -join ' | ')
