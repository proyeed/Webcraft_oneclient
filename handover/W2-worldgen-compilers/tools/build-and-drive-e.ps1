# Step 6 variant (E recipes): build OUT\W2-<tag>.html from entries-build\<tag>, then drive it with a jar subset and a command file.
# Usage (through heavy.ps1): build-and-drive.ps1 <tag> <subset.json> <cmdfile> <outfile>
param([string]$Tag, [string]$Subset, [string]$CmdFile, [string]$OutFile)
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
$OUT = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
& powershell -NoProfile -File "$H\tools\build30e.ps1" $Tag "$H\entries-build\$Tag" *> "$H\logs\W2-$Tag-build.log"
if (-not (Select-String -Path "$H\logs\W2-$Tag-build.log" -Pattern 'syntax check: ok' -Quiet)) { "build failed, see logs\W2-$Tag-build.log"; exit 1 }
"built W2-$Tag.html"
$env:SHOT_PREFIX = "W2-$Tag"; $env:OUTDIR = "$H\logs\shots"
python "$H\tools\w-drive.py" "$OUT\W2-$Tag.html" $Subset $CmdFile $OutFile
"drive exit $LASTEXITCODE"

