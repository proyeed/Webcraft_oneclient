# CMP1 check build: B32's b93-32 line + CMP1 recipe 645 (+ 646 with -with646), last. usage: build.ps1 -kind lithium|plain [-with646]
# Output goes to CMP1\build only (check builds; nothing is copied to the Desktop).
param([string]$kind = 'lithium', [switch]$with646)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $B30 = "$H\B30-b93-30-build"; $B31 = "$H\B31-b93-31-build"; $B32 = "$H\B32-b93-32-build"; $S = "$H\CMP1-startup-compile"
New-Item -ItemType Directory -Force "$S\build", "$S\r645", "$S\logs" | Out-Null
Copy-Item "$S\recipes\645-CMP1-inflate-wasm-cap.json" "$S\r645\" -Force; New-Item -ItemType Directory -Force "$S\r646" | Out-Null; Copy-Item "$S\recipes\646-CMP1-inflate-big-entry.json" "$S\r646\" -Force
$env:SRC3_STOCK = "$H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html"
$env:SRC3_EXTRA_DIRS = "$H\SRC3-b93-source-190\recipes;$H\B25-b93-25-build\recipes;$H\FPS1-b93-23-lobby-fps\recipes;$B30\r500;$B30\r510;$B30\r520;$B30\r530;$B30\r540;$B30\r550;$B30\r560;$B31\r570;$B31\r590;$B31\r580;$B32\r600b;$S\r645" + $(if ($with646) { ";$S\r646" } else { "" })
$env:SRC3_TAG = 'CMP1'; $sfx = $(if ($with646) { "cmp1b" } else { "cmp1" }); $env:SRC3_OUT = "$S\build\webcraft-v31-preview-b93-32-$sfx%s.html"
$t0 = Get-Date
Push-Location $H; python SRC3-b93-source-190\tools\build22.py $kind > "$S\logs\build-$sfx-$kind.log" 2>&1; $rc = $LASTEXITCODE; Pop-Location
"$kind exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"
