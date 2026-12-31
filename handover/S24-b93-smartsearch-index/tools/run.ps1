# S20 run: gate (>=7 GB free, at most two other test browser), then nocdp.py (or prof.py) under the shared slot lock.
# usage: run.ps1 -tag T -html P [-secs 240] [-script nocdp|prof] [-extra "args"]
param([string]$tag, [string]$html, [int]$secs = 240, [string]$script = 'nocdp', [string]$extra = '')
$S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S24-b93-smartsearch-index'
function others { @(Get-CimInstance Win32_Process -Filter "name='chrome.exe'" | Where-Object { $_.CommandLine -match 'webcraft-goal' -and $_.CommandLine -notmatch '--type=' }).Count }
function free { [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 2) }
$f = free; $o = others; "gate: free $f GB, other test browsers $o"
if ($f -lt 7 -or $o -gt 2) { "gate: not started"; exit 3 }
Push-Location $S
if ($script -eq 'prof') { $a = @($tag, $html) + ($extra -split ' ' | Where-Object { $_ }) } else { $a = @($tag, $html, $secs) }
python tools\locked.py python "tools\$script.py" @a > "logs\$tag.stdout" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"exit $rc"; Push-Location $S; python tools\lobbytime.py $tag; Pop-Location
