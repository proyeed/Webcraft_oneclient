# S18 build: S17's line (section 5 of S17 HANDOVER) + extra S18 dirs.  usage: build.ps1 -name <out-name> -kind lithium|plain -dirs "recipes;diag-lite"
param([string]$name, [string]$kind = 'lithium', [string]$dirs = '')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $S18 = "$H\S18-b93-25-vfs-lookups"
$os = Get-CimInstance Win32_OperatingSystem; "free GB " + [math]::Round($os.FreePhysicalMemory / 1MB, 2)
$extra = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$H\S17-b93-25-lobby-build-freeze\recipes"
foreach ($d in ($dirs -split ';' | Where-Object { $_ })) { $extra += ";$S18\$d" }
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"; $env:SRC3_EXTRA_DIRS = $extra
$env:SRC3_TAG = 'S18'; $env:SRC3_OUT = "$S18\build\$name%s.html"
Push-Location $H; python SRC3-b93-source-190\tools\build22.py $kind > "$S18\build\$name-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"exit $rc"; Get-Content "$S18\build\$name-$kind.log" | Select-String -Pattern "S18-|FAIL|syntax check|wrote"
