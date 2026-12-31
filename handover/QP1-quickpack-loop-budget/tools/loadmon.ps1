# QP1: every 10 s, log which browser locks are held and how many other webcraft test Chromes run, until the run's stdout says the slot is released.
param([string]$Tag)
$S = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\QP1-quickpack-loop-budget"; $K = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks"
$out = "$S\logs\$Tag.load.tsv"; "time`tfreeGB`tother_test_chromes`tlocks" | Set-Content $out
for ($i = 0; $i -lt 200; $i++) {
  $locks = (@(Get-ChildItem "$K\browser*.lock" -EA 0) | % { (Get-Content $_.FullName -Raw).Trim() }) -join ' | '
  $others = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | ? { $_.CommandLine -match 'user-data-dir=\S*webcraft-goal' -and $_.CommandLine -notmatch '--type=' -and $_.CommandLine -notmatch "prof-$Tag" }).Count
  $free = "{0:N2}" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB)
  "$(Get-Date -Format HH:mm:ss)`t$free`t$others`t$locks" | Add-Content $out
  if ((Test-Path "$S\logs\$Tag.stdout") -and (Select-String "$S\logs\$Tag.stdout" -Pattern 'released slot' -Quiet)) { break }
  Start-Sleep 10
}
