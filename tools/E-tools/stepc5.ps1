$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# E-c4 again (no rebuild): where is the game when it stops after 'Lazy shader warmup complete' (E-fc4 130 s)? Page-thread (jsstack)
# and worker (wstack) JS stacks during the stop, then the normal world path in case it does not stop.
$S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3"; if (-not (Test-Path $P)) { robocopy "$ET\prof1-s2" $P /E /NFL /NDL /NJH /NJS | Out-Null } }
$env:SHOT_PREFIX="E-fc5-s$S"; $env:CONSOLE_LOG="$E\E-fc5-s$S-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c4.html" 'wait:WebModErrorsScreen:200' 'shot:stop' 'jsstack' 'wstack' 'sleep:15' 'jsstack' 'wait:WebModErrorsScreen:60' 'records' 'click:858,641' 'sleep:3' 'wait:TitleScreen:60' 'click:500,285' 'sleep:12' 'click:500,135' 'sleep:1' 'click:341,595' 'mark' 'sleep:5' 'shots:1:25' 'shots:8:15' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'tail:30'
