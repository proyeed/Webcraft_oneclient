# S20 build: S19's line (S17 + S18 recipe 510) + extra dirs (full paths).  usage: build.ps1 -name <out-name> -kind lithium|plain -dirs "<dir>;<dir>"
param([string]$name, [string]$kind = 'lithium', [string]$dirs = '')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $S19 = "$H\S24-b93-smartsearch-index"
$os = Get-CimInstance Win32_OperatingSystem; "free GB " + [math]::Round($os.FreePhysicalMemory / 1MB, 2)
$extra = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$H\S17-b93-25-lobby-build-freeze\recipes;$H\S18-b93-25-vfs-lookups\recipes;$H\S19-engine-fskind-modjar\recipes"
foreach ($d in ($dirs -split ';' | Where-Object { $_ })) { $extra += ";$d" }
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"; $env:SRC3_EXTRA_DIRS = $extra
$env:SRC3_TAG = 'S24'; $env:SRC3_OUT = "$S19\build\$name%s.html"
$t0 = Get-Date
Push-Location $H; python SRC3-b93-source-190\tools\build22.py $kind > "$S19\build\$name-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"; Get-Content "$S19\build\$name-$kind.log" | Select-String -Pattern "S18-|S19-|S20-|S21-|S22-|S23-|FAIL|syntax check|wrote"

