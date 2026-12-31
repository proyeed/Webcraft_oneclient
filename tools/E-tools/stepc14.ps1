$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$A2='\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2'
# E-c7, 140 jars: OneClient lobby path (the OneClient task's click path from webcraft-A2\steps-all14.json, read-only: its
# probe-ready.js waits for the PolyPlus screen; onboarding clicks; mod-errors Done), then Singleplayer -> New World -> Play
# and the 60 s in-world check: shots every 15 s from when the screen becomes '-' (no screen = in the world).
$S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
$R="$env:E_TAG"; $env:SHOT_PREFIX="E-fc7-s$S-$R"; $env:CONSOLE_LOG="$E\E-fc7-s$S-$R-console.log"
$onb=@('wait:WebModErrorsScreen:200','sleep:5','clickif:WebModErrorsScreen:858,641','sleep:5','clickif:TitleScreen:500,285','sleep:10','clickif:SelectWorldScreen:500,135','sleep:1','clickif:SelectWorldScreen:341,595',"untiljs:$A2\probe-ready.js:600",'sleep:10','shot:lobby','click:666,373','sleep:5')
for($i=0;$i -lt 9;$i++){ $onb+=@('click:758,546','sleep:3.5') }
$onb+=@('shot:p11','click:317,272','sleep:2','click:758,546','sleep:4','click:758,546','sleep:8','shot:title','click:858,641','sleep:6','shot:title2')
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb2\webcraft-stb-standin.jar" "goto:$O\E-c7.html" @onb 'click:500,285' 'sleep:12' 'shot:worlds' 'click:500,135' 'sleep:1' 'click:341,595' 'wait:LevelLoadingScreen:120' 'wait:-:420' 'shot:in0' 'mark' 'shots:6:15' 'recdiff' 'shots:2:15' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'recdiff' 'tail:40'

