$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# Build E-c4 = E-c2 + the 26.2 GpuDevice.precompilePipeline port in 030, then the 140-jar 60 s world run with the 16-class STB jar.
$TAG='c4'; $S=$env:E_SLOT; $P="$ET\prof1"; if ($S -eq '2') { $P="$ET\prof1-s2" }
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes\030-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --recipes "$E\recipes\032-engine-mixin-field-inits.json" --ports "$E\ports" --ports "$ET\ports-extra" --gpu "$E\gpu-relocations.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 }
$env:SHOT_PREFIX="E-f$TAG-s$S"; $env:CONSOLE_LOG="$E\E-f$TAG-s$S-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-$TAG.html" 'wait:WebModErrorsScreen:420' 'sleep:10' 'records' 'click:858,641' 'sleep:3' 'wait:TitleScreen:60' 'click:500,285' 'sleep:12' 'shot:worlds' 'click:500,135' 'sleep:1' 'click:341,595' 'mark' 'sleep:5' 'shots:1:25' 'recdiff' 'shots:16:20' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'recdiff' 'tail:40'
