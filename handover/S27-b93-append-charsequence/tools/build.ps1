# S27 build: B30's b93-30 recipe line + S27\recipes (580). usage: build.ps1 -kind lithium|plain
param([string]$kind = 'lithium')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B30-b93-30-build'; $S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S27-b93-append-charsequence'
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$D\r500;$D\r510;$D\r520;$D\r530;$D\r540;$D\r550;$D\r560;$S\recipes"
$env:SRC3_TAG = 'S27'; $env:SRC3_OUT = "$S\build\webcraft-v31-preview-b93-30-s27%s.html"
$t0 = Get-Date
Push-Location $H; python SRC3-b93-source-190\tools\build22.py $kind > "$S\logs\build-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"

