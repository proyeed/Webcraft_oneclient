$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# 140 jars, join the multiplayer task's local server 127.0.0.1:25599 through its relay ws://127.0.0.1:8765/socket/ (read-only use:
# never stopped or changed), player name KiroE5. Build = $env:E_HTML (e.g. E-c7.html), A's full stand-in jar, profile ET\prof1-s3.
# After the PolyPlus lobby is ready, join-m1.js does what Join Server does; then status every 15 s for 2 min in the world.
$P="$ET\prof1-s3"; $R="$env:E_TAG"; $H="$env:E_HTML"; $env:SHOT_PREFIX="E-mp-$R"; $env:CONSOLE_LOG="$E\E-mp-$R-console.log"
$env:E_RELAY='ws://127.0.0.1:8765/socket/'; $env:E_NAME='KiroE5'
$ui=@('click:418,418','sleep:4','shot:o1'); for($i=0;$i -lt 9;$i++){ $ui+=@('click:758,546','sleep:3.5') }; $ui+=@('shot:p11','click:317,272','sleep:2','click:758,546','sleep:4','click:758,546','sleep:8','shot:title','clickif:WebModErrorsScreen:858,641','sleep:6','shot:title2','click:500,333','sleep:5','shot:mp','click:500,576','sleep:3','shot:direct','click:500,252','sleep:1','type:127.0.0.1:25599','sleep:1','shot:typed','click:500,406','sleep:3'); $st=@(); for($i=0;$i -lt 9;$i++){ $st+=@("evalf:$ET\status-mc.js",'sleep:15') }; $st+=@('shot:w60')
for($i=0;$i -lt 4;$i++){ $st+=@("evalf:$ET\status-mc.js",'sleep:15') }
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\$H" 'wait:WebModErrorsScreen:40' 'clickif:WebModErrorsScreen:858,641' 'sleep:4' 'clickif:TitleScreen:500,285' 'sleep:10' 'clickif:SelectWorldScreen:500,135' 'sleep:1' 'clickif:SelectWorldScreen:341,595' 'wait:Screen:300' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:300" 'sleep:5' 'shot:lobby' @ui 'shot:connect' 'wait:-:300' 'shot:in0' 'mark' @st 'shot:end' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'tail:40'

