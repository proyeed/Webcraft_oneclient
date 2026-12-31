# S30 build: B31's b93-31 line (B30 line + r570 + r590 + r580) + S30\recipes (600b). usage: build.ps1 -kind lithium|plain
param([string]$kind = 'lithium')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $B30 = "$H\B30-b93-30-build"; $B31 = "$H\B31-b93-31-build"; $S30dir = "$H\S31-b93-typed-native-returns"
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$B30\r500;$B30\r510;$B30\r520;$B30\r530;$B30\r540;$B30\r550;$B30\r560;$B31\r570;$B31\r590;$B31\r580;$H\S30-b93-600-walltime\recipes;$S30dir\recipes"
$env:SRC3_TAG = 'S31'; $env:SRC3_OUT = "$S30dir\build\webcraft-v31-preview-b93-31-s31%s.html"
New-Item -ItemType Directory -Force "$S30dir\build" | Out-Null
$t0 = Get-Date
Push-Location $H; python SRC3-b93-source-190\tools\build22.py $kind > "$S30dir\logs\build-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"$kind exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"
