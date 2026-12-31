$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$A2='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2'
# E-c7 = E-c6 (030-033) + the OneClient task's recipes 040-080 and its port folder (read-only), with the 19:46 stand-in jar's
# STB + webcraft/compat classes (ET\mkstb2.py). 040 fixes the ConcurrentLinkedQueue iterator.remove that makes PolyCompose's
# HostEvents.afterFrames tasks re-run (GpuWarmup index past the list), 080 the reload/Resource Packs NPEs. Then the 140-jar world run.
$TAG='c9'; $S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
if (-not (Test-Path "$O\E-$TAG.html")) {
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes-test\030-e5-draft-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --recipes "$E\recipes\032-engine-mixin-field-inits.json" --recipes "$E\recipes\033-bg-threads-progress.json" --recipes "$A2\recipes\040-A2-queue-iterator-remove.json" --recipes "$A2\recipes\050-A2-narrator-speech.json" --recipes "$A2\recipes\060-A2-native-nbt-alloc-mixins.json" --recipes "$A2\recipes\070-A2-plugin-mixins-targeting.json" --recipes "$A2\recipes\080-A2-collections-sequenced.json" --ports "$E\ports" --ports "$ET\ports-extra" --ports "$A2\ports" --gpu "$E\gpu-relocations.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 } }
$O2='E-c9.html'
$P="$ET\prof1-s3"; $R="$env:E_TAG"; $H=$O2; $env:SHOT_PREFIX="E-mp-$R"; $env:CONSOLE_LOG="$E\E-mp-$R-console.log"
$env:E_RELAY='ws://127.0.0.1:8765/socket/'; $env:E_NAME='KiroE5'
$ui=@('click:418,418','sleep:4','shot:o1'); for($i=0;$i -lt 9;$i++){ $ui+=@('click:758,546','sleep:3.5') }; $ui+=@('shot:p11','click:317,272','sleep:2','click:758,546','sleep:4','click:758,546','sleep:8','shot:title','clickif:WebModErrorsScreen:858,641','sleep:6','shot:title2','click:500,333','sleep:5','shot:mp','click:500,576','sleep:3','shot:direct','click:500,252','sleep:1','type:127.0.0.1:25599','sleep:1','shot:typed','click:500,406','sleep:3'); $st=@(); for($i=0;$i -lt 9;$i++){ $st+=@("evalf:$ET\status-mc.js",'sleep:15') }; $st+=@('shot:w60')
for($i=0;$i -lt 4;$i++){ $st+=@("evalf:$ET\status-mc.js",'sleep:15') }
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\$H" 'wait:WebModErrorsScreen:40' 'clickif:WebModErrorsScreen:858,641' 'sleep:4' 'clickif:TitleScreen:500,285' 'sleep:10' 'clickif:SelectWorldScreen:500,135' 'sleep:1' 'clickif:SelectWorldScreen:341,595' 'wait:Screen:300' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:300" 'sleep:5' 'shot:lobby' "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" @ui 'shot:connect' 'wait:-:300' 'shot:in0' 'mark' @st 'shot:end' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'tail:40'


