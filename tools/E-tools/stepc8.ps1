$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# Build E-c5 = E-c4 with the corrected precompilePipeline port (030, 18:50: getCompiledPipelineNullable, no throw on a failed
# compile, as 26.2), then the 140-jar world run. E_GLSL=1 (test-only harness init script) logs every WebGL shader that fails
# to compile with its source lines, for WalksyLib's walksylib:program/blur ("ERROR: 0:28: '.' : syntax error" in E-fg1).
# The click path runs twice: a profile whose last boot was interrupted first boots without mods and loads them from the world list.
$TAG='c5'; $S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
if (-not (Test-Path "$O\E-$TAG.html")) {
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes\030-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --recipes "$E\recipes\032-engine-mixin-field-inits.json" --ports "$E\ports" --ports "$ET\ports-extra" --gpu "$E\gpu-relocations.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 } }
$env:E_GLSL='1'; $env:SHOT_PREFIX="E-f$TAG-s$S"; $env:CONSOLE_LOG="$E\E-f$TAG-s$S-console.log"
$path=@('records','click:858,641','sleep:3','wait:TitleScreen:60','click:500,285','sleep:12','click:500,135','sleep:1','click:341,595')
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-$TAG.html" 'wait:WebModErrorsScreen:220' 'shot:a' @path 'wait:WebModErrorsScreen:240' 'shot:b' @path 'mark' 'sleep:5' 'shots:1:25' 'recdiff' 'shots:10:15' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'recdiff' 'tail:40'
