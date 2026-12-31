$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$A2='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2'
# E-c7 = E-c6 (030-033) + the OneClient task's recipes 040-080 and its port folder (read-only), with the 19:46 stand-in jar's
# STB + webcraft/compat classes (ET\mkstb2.py). 040 fixes the ConcurrentLinkedQueue iterator.remove that makes PolyCompose's
# HostEvents.afterFrames tasks re-run (GpuWarmup index past the list), 080 the reload/Resource Packs NPEs. Then the 140-jar world run.
$TAG='p3'; $S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
if (-not (Test-Path "$O\E-$TAG.html")) {
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes-test\030-e4-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --recipes "$E\recipes\032-engine-mixin-field-inits.json" --recipes "$E\recipes\033-bg-threads-progress.json" --recipes "$A2\recipes\040-A2-queue-iterator-remove.json" --recipes "$A2\recipes\050-A2-narrator-speech.json" --recipes "$A2\recipes\060-A2-native-nbt-alloc-mixins.json" --recipes "$A2\recipes\070-A2-plugin-mixins-targeting.json" --recipes "$A2\recipes\080-A2-collections-sequenced.json" --recipes "$E\recipes-test\900-TEST-wait-probe.json" --ports "$E\ports" --ports "$ET\ports-extra" --ports "$A2\ports" --gpu "$E\gpu-relocations.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 } }
$R="$env:E_TAG"; $env:E_PROBE='1'; $env:SHOT_PREFIX="E-f$TAG-s$S-$R"; $env:CONSOLE_LOG="$E\E-f$TAG-s$S-$R-console.log"
# TEST build E-p3 = E-c7 + probe 900: fiber dumps every 20 s (after 90 s) while the OneClient LoadingOverlay holds at 52%.
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb2\webcraft-stb-standin.jar" "goto:$O\E-$TAG.html" 'wait:WebModErrorsScreen:40' 'clickif:WebModErrorsScreen:858,641' 'sleep:4' 'clickif:TitleScreen:500,285' 'sleep:10' 'clickif:SelectWorldScreen:500,135' 'sleep:1' 'clickif:SelectWorldScreen:341,595' 'wait:Screen:300' 'shots:4:60' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:20"

