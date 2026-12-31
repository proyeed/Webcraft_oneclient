# PX1 build: B32's b93-32 line + PX1\recipes (720, 721) + PX1\ports first. usage: build.ps1 -kind lithium|plain
param([string]$kind = 'lithium')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $B30 = "$H\B30-b93-30-build"; $B31 = "$H\B31-b93-31-build"; $B32 = "$H\B32-b93-32-build"; $X = "$H\PX1-polyplus-proxy"
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$B30\r500;$B30\r510;$B30\r520;$B30\r530;$B30\r540;$B30\r550;$B30\r560;$B31\r570;$B31\r590;$B31\r580;$B32\r600b;$X\recipes"
$env:SRC3_TAG = 'PX1'; $env:SRC3_OUT = "$X\build\webcraft-v31-preview-b93-32-px1%s.html"
$t0 = Get-Date
Push-Location $H; python PX1-polyplus-proxy\tools\build22px1.py $kind > "$X\logs\build-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"$kind exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"


