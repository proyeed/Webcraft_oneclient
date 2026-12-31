$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# TEST build E-p1 = E-c4 + the test-only wait probe (recipes-test\900, never in a build list), then the 140-jar run:
# if the client stops after the reload, the probe prints what each translator thread waits on ([E-wait] lines).
$TAG='p2'; $S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3"; if (-not (Test-Path $P)) { robocopy "$ET\prof1-s2" $P /E /NFL /NDL /NJH /NJS | Out-Null } }
if (-not (Test-Path "$O\E-$TAG.html")) {
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes\030-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --recipes "$E\recipes\032-engine-mixin-field-inits.json" --recipes "$E\recipes\033-bg-threads-progress.json" --recipes "$E\recipes-test\900-TEST-wait-probe.json" --ports "$E\ports" --ports "$ET\ports-extra" --gpu "$E\gpu-relocations.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 } }
$env:E_PROBE='1'; $env:SHOT_PREFIX="E-f$TAG-s$S-$env:E_TAG"; $env:CONSOLE_LOG="$E\E-f$TAG-s$S-$env:E_TAG-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-$TAG.html" 'wait:WebModErrorsScreen:260' 'shot:a' 'records' 'click:858,641' 'sleep:3' 'wait:TitleScreen:40' 'click:500,285' 'sleep:12' 'click:500,135' 'sleep:1' 'click:341,595' 'wait:WebModErrorsScreen:220' 'shot:b' 'records' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])'

