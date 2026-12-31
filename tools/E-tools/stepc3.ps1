$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# 140-jar world run on E-c2 (030+031+032) with the STB stand-in jar named in $env:E_STB. Slot 1 uses profile prof1 (world "New World");
# slot 2 uses its own copy prof1-s2. 60 s in-world check: shots every 15 s for ~90 s after the world click.
$S=$env:E_SLOT; $T=$env:E_TAG; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2"; if (-not (Test-Path $P)) { robocopy "$ET\prof1" $P /E /NFL /NDL /NJH /NJS | Out-Null } }
$env:SHOT_PREFIX="E-$T-s$S"; $env:CONSOLE_LOG="$E\E-$T-s$S-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$env:E_STB" "goto:$O\E-c2.html" 'wait:WebModErrorsScreen:300' 'wstack' 'sleep:20' 'wstack' 'sleep:5' 'records' 'click:858,641' 'sleep:3' 'wait:TitleScreen:30' 'click:500,285' 'sleep:12' 'shot:worlds' 'click:500,135' 'sleep:1' 'click:341,595' 'mark' 'sleep:5' 'shots:1:25' 'recdiff' 'shots:16:15' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'recdiff' 'tail:40'
