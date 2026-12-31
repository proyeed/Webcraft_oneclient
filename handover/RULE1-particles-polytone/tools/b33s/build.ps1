# B33S build: B32's b93-32 line + page-side fixes since. usage: build.ps1 -kind lithium|plain
param([string]$kind = 'lithium')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $B30 = "$H\B30-b93-30-build"; $B31 = "$H\B31-b93-31-build"; $B32 = "$H\B32-b93-32-build"; $D = "$H\B33S-b93-33-stage"
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$B30\r500;$B30\r510;$B30\r520;$B30\r530;$B30\r540;$B30\r550;$B30\r560;$B31\r570;$B31\r590;$B31\r580;$B32\r600b;$D\r620;$D\r625;$D\r633;$D\r645;$D\r646;$D\r650;$D\r700;$D\r710;$D\r720;$D\r721"
$env:SRC3_TAG = 'B93-33S'; $env:SRC3_OUT = "$D\build\webcraft-v31-preview-b93-33s%s.html"
$t0 = Get-Date
Push-Location $H; python B33S-b93-33-stage\tools\build22-b33s.py $kind > "$D\logs\build-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"$kind exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"
