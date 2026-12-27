# Task W: run one heavy step (repack or browser test) under one of the three shared test slots (conductor 17:45:
# browser.lock / browser2.lock / browser3.lock, any run in any free slot at >= 7 GB RAM free, no commit floor; lock.py
# does the take: earlier waiters first across all slots, 2-minute gap, pid= line), release it, report any headless
# Chrome left behind, then keep off the locks for 10 minutes (conductor rule, 23:05). One W run at a time: one heavy.ps1
# takes one slot, never more.
# The inner command gets env W_SLOT (1, 2 or 3) and W_SFX ('' for slot 1, '-slot2' / '-slot3') so a run in slot 2 or 3
# writes its own output names. Each run's Chrome is a fresh Playwright launch, so it gets its own temporary profile dir.
# Usage: heavy.ps1 -Tag <t> -Log <file> -- <command...>   e.g. heavy.ps1 t1 C:\...\x.log python repack.py pack out.html
param([string]$Tag, [string]$Log, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Cmd)
$T = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\tools'
$G = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
$env:LOCK_WAIT = '3000'
$env:HOLDER_PID = "$PID"   # lock line ends with pid=<this powershell>, which releases the lock when the step ends
if (-not $env:LOCK_SLOTS) { $env:LOCK_SLOTS = '1,2,3' }
$env:SLOT_FILE = "$Log.slot"
Remove-Item $env:SLOT_FILE -ErrorAction SilentlyContinue
python "$T\lock.py" take $Tag
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
$slot = [int](Get-Content $env:SLOT_FILE)
$env:W_SLOT = "$slot"
$env:W_SFX = if ($slot -gt 1) { "-slot$slot" } else { '' }
if ($slot -gt 1) { $Log = [IO.Path]::Combine([IO.Path]::GetDirectoryName($Log), [IO.Path]::GetFileNameWithoutExtension($Log) + "-slot$slot" + [IO.Path]::GetExtension($Log)) }
"slot $slot, log $Log"
$takenAt = Get-Date
$before = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -match 'headless' } | ForEach-Object ProcessId)
$sw = [Diagnostics.Stopwatch]::StartNew()

# true when another slot's run started after ours (by the time stamp in its lock line), so it stops first
function Test-NewerRun {
  foreach ($f in 'browser.lock', 'browser2.lock', 'browser3.lock') {
    $l = Get-Content "$G\$f" -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $l -or $l -match " pid=$PID$") { continue }
    if ($l -match '(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:\d\d)') {
      if ([datetime]"$($Matches[1])T$($Matches[2])" -gt $takenAt) { return $true }
    }
  }
  return $false
}

try {
  # conductor 17:45: check RAM every 30 s. Below 1.5 GB free on two checks in a row, the run that started most
  # recently stops first (this run waits while a newer run exists); a slot-1 run stops only below 1 GB. A stopped run
  # is void: close its browser (the whole process tree) and release.
  $exe = $Cmd[0]; $rest = @($Cmd | Select-Object -Skip 1)
  $argLine = ($rest | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join ' '
  $p = Start-Process $exe -ArgumentList $argLine -RedirectStandardOutput $Log -RedirectStandardError "$Log.err" -WindowStyle Hidden -PassThru
  $floor = if ($slot -eq 1) { 1.0 } else { 1.5 }
  $low = 0
  while (-not $p.WaitForExit(30000)) {
    $ram = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
    if ($ram -lt $floor) { $low++ } else { $low = 0 }
    if ($low -ge 2 -and -not (Test-NewerRun)) {
      "VOID: slot $slot, RAM $([math]::Round($ram,2)) GB free on $low checks in a row (< $floor GB), stopping run $Tag" | Tee-Object -FilePath "$Log.void" -Append
      $kill = { param($id) Get-CimInstance Win32_Process -Filter "ParentProcessId=$id" | ForEach-Object { & $kill $_.ProcessId }; Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }
      & $kill $p.Id
      break
    }
  }
} finally {
  python "$T\lock.py" release
}
"heavy step $Tag took $([int]$sw.Elapsed.TotalSeconds)s, log $Log"
$left = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -match 'headless' } | ForEach-Object ProcessId) | Where-Object { $before -notcontains $_ }
if ($left) {
  # report only: with several slots another task's headless Chrome can start during this step, so nothing outside
  # this step's own process tree (killed above on a void stop) is closed here
  "WARNING headless chrome started during this step and still running (may be another task's slot): $left"
}
# conductor 23:05: after each release wait 10 minutes before this task may take a lock again; one test per hold
Start-Sleep -Seconds 600
