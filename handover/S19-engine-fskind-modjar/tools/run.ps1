# S19 run: gate (>=7 GB free, at most one other test browser), then nocdp under the shared slot lock.  usage: run.ps1 -tag T -html P [-secs 240]
param([string]$tag, [string]$html, [int]$secs = 240)
$S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S19-engine-fskind-modjar'
function others { @(Get-CimInstance Win32_Process -Filter "name='chrome.exe'" | Where-Object { $_.CommandLine -match 'webcraft-goal' -and $_.CommandLine -notmatch '--type=' }).Count }
function free { [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 2) }
$f = free; $o = others; "gate: free $f GB, other test browsers $o"
if ($f -lt 7 -or $o -gt 1) { "gate: not started"; exit 3 }
Push-Location $S; python tools\locked.py python tools\nocdp.py $tag $html $secs > "logs\$tag.stdout" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"exit $rc"; Push-Location $S; python tools\lobbytime.py $tag; Pop-Location

