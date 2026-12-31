$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$A2='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2'
# E7: E-c15 = E-c14 with the Polydium task's backend relocations (webcraft-C\gpu-relocations-C.json, read-only; a superset of ours) so PolyCompose's GlDeviceAccessor finds 26.3's GlDevice and Mixin prepares the rest of the required config.
# was: E-c7 = E-c6 (030-033) + the OneClient task's recipes 040-080 and its port folder (read-only), with the 19:46 stand-in jar's
# STB + webcraft/compat classes (ET\mkstb2.py). 040 fixes the ConcurrentLinkedQueue iterator.remove that makes PolyCompose's
# HostEvents.afterFrames tasks re-run (GpuWarmup index past the list), 080 the reload/Resource Packs NPEs. Then the 140-jar world run.
$TAG='c15'; $S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
if (-not (Test-Path "$O\E-$TAG.html")) {
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes\030-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --recipes "$E\recipes\032-engine-mixin-field-inits.json" --recipes "$E\recipes\033-bg-threads-progress.json" --recipes "$E\recipes\034-early-class-inject-watches.json" --recipes "$A2\recipes\040-A2-queue-iterator-remove.json" --recipes "$A2\recipes\050-A2-narrator-speech.json" --recipes "$A2\recipes\060-A2-native-nbt-alloc-mixins.json" --recipes "$E\recipes\070-plugin-mixins-config.json" --recipes "$A2\recipes\080-A2-collections-sequenced.json" --ports "$E\ports" --ports "$ET\ports-extra" --ports "$A2\ports" --gpu "C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\gpu-relocations-C.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 } }
$H='E-c15.html'; $P="$ET\prof-e6"; $R="$env:E_TAG"; $env:SHOT_PREFIX="E7-$R"; $env:CONSOLE_LOG="$ET\E7-$R-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\$H" 'wait:Screen:300' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:300" 'sleep:10' 'shot:lobby' "evalf:$ET\probe-kept4.js" "evalf:$ET\probe-kept2.js" "evalf:$ET\probe-kept3.js" "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" 'sleep:15' "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" 'shot:lobby2'





