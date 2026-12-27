param([string]$Tag, [string]$Html, [string]$Since)
# Conductor's 5:41 order: R010 runs only after LO1's lo5 and C8's run, one at a time, at >= 7 GB free.
# Waits for a 'C released' line in lock-events.log after $Since, for no test lock held, and 7 GB free; then runs.
$K = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
$since = [datetime]$Since
while ($true) {
  $cDone = Get-Content "$K\lock-events.log" | Where-Object { $_ -match '^(\S+) C released' -and [datetime]$Matches[1] -gt $since }
  $locks = @(Get-ChildItem "$K\browser*.lock" -ErrorAction SilentlyContinue)
  $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
  if ($cDone -and $locks.Count -eq 0 -and $free -ge 7) { break }
  Write-Output ("{0} waiting: c8done={1} locks={2} free={3:N1}" -f (Get-Date -Format T), [bool]$cDone, $locks.Count, $free)
  Start-Sleep 60
}
& powershell -File 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\R010-v29-switchoffs\tools\run.ps1' $Tag $Html
