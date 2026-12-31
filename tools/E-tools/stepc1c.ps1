$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# Browser run only on E-c1.html (no 032), with the 15:53 STB classes now in standin-stb: isolates the E-fc2 "Loading Minecraft" hang (032 vs new STB).
$env:SHOT_PREFIX="E-fc1c"; $env:CONSOLE_LOG="$E\E-fc1c-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile "$ET\prof1" --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c1.html" 'wait:WebModErrorsScreen:900' 'sleep:10' 'records' 'click:858,641' 'sleep:3' 'wait:TitleScreen:30' 'click:500,285' 'sleep:12' 'shot:worlds' 'click:500,135' 'sleep:1' 'click:341,595' 'mark' 'sleep:5' 'shots:1:25' 'recdiff' 'shots:16:20' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'recdiff' 'tail:40'


