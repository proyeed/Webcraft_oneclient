# Task W: run one heavy step (repack or browser test) under the shared lock (lock.py waits for 4.5 GB free),
# release it, report any headless Chrome left behind, then keep the lock free for 2 minutes (conductor rule).
# Usage: heavy.ps1 -Tag <t> -Log <file> -- <command...>   e.g. heavy.ps1 t1 C:\...\x.log python repack.py pack out.html
param([string]$Tag, [string]$Log, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Cmd)
$T = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen\tools'
$env:LOCK_WAIT = '3000'
$env:HOLDER_PID = "$PID"   # lock line ends with pid=<this powershell>, which releases the lock when the step ends
python "$T\lock.py" take $Tag
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
$before = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -match 'headless' } | ForEach-Object ProcessId)
$sw = [Diagnostics.Stopwatch]::StartNew()
try {
  $exe = $Cmd[0]; $rest = @($Cmd | Select-Object -Skip 1)
  $out = & $exe @rest 2>&1 | ForEach-Object { "$_" }
  [IO.File]::WriteAllLines($Log, [string[]]$out, (New-Object Text.UTF8Encoding $false))
} finally {
  python "$T\lock.py" release
}
"heavy step $Tag took $([int]$sw.Elapsed.TotalSeconds)s, log $Log"
$left = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -match 'headless' } | ForEach-Object ProcessId) | Where-Object { $before -notcontains $_ }
if ($left) { "WARNING leftover headless chrome: $left" }
Start-Sleep -Seconds 120
