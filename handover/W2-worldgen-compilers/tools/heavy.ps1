# Task W: run one heavy step (repack or browser test) under the shared lock (lock.py waits for 4.5 GB free),
# release it, report any headless Chrome left behind, then keep the lock free for 10 minutes (conductor rule, 23:05).
# Usage: heavy.ps1 -Tag <t> -Log <file> -- <command...>   e.g. heavy.ps1 t1 C:\...\x.log python repack.py pack out.html
param([string]$Tag, [string]$Log, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Cmd)
$T = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\tools'
$env:LOCK_WAIT = '3000'
$env:HOLDER_PID = "$PID"   # lock line ends with pid=<this powershell>, which releases the lock when the step ends
python "$T\lock.py" take $Tag
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
$before = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -match 'headless' } | ForEach-Object ProcessId)
$sw = [Diagnostics.Stopwatch]::StartNew()
try {
  # conductor 23:36: while holding the lock, check commit free every 2 minutes; below 2 GB stop the run (void),
  # close its browser (the whole process tree) and release.
  $exe = $Cmd[0]; $rest = @($Cmd | Select-Object -Skip 1)
  $argLine = ($rest | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join ' '
  $p = Start-Process $exe -ArgumentList $argLine -RedirectStandardOutput $Log -RedirectStandardError "$Log.err" -WindowStyle Hidden -PassThru
  while (-not $p.WaitForExit(120000)) {
    $commit = (Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB
    if ($commit -lt 2) {
      "VOID: commit free $([math]::Round($commit,1)) GB < 2 GB, stopping run $Tag" | Tee-Object -FilePath "$Log.void" -Append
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
if ($left) { "WARNING leftover headless chrome: $left" }
# conductor 23:05: after each release wait 10 minutes before this task may take the lock again; one test per hold
Start-Sleep -Seconds 600

