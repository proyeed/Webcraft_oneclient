param($tag,$html)
# T39: let LATCH1 go first (brief): wait while a LATCH1 memgate/locked.py process exists or any browser lock is held.
$L='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
while($true){
  $w=@(Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'LATCH1' -and $_.CommandLine -match 'memgate\.py|locked\.py|p4-run\.py' -and $_.Name -match 'python' })
  $n=(dir $L\browser*.lock -ea 0).Count
  if($w.Count -eq 0 -and $n -eq 0){break}
  "latch-wait $(Get-Date -f HH:mm:ss) latch1procs=$($w.Count) locks=$n free=$([math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,2))"; Start-Sleep 20 }
"latch-wait done $(Get-Date -f HH:mm:ss)"
$H='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $T="$H\T40R-b93-40-test\tools"
& powershell -NoProfile -File "$T\gate.ps1" -tag $tag -html $html -extra "$H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar" -max 3600 -steps "until:$T\probe-ready.js:900|startup:first|probe:$T\probe-records2.js|probe:$T\probe-screen.js|shot:lobby0|repl:$H\T40R-b93-40-test\logs\$tag.repl.txt"
