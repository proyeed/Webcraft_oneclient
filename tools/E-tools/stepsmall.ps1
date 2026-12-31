$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$TAG=$env:E_TAG
& python "$E\tools\reapply.py" "$O\D-webcraft-26.3.3-beta.70.html" "$O\E-$TAG.html" --recipes "$E\recipes\010-v29-hooks.json" --recipes "$E\recipes\020-updater-off.json" --recipes "$E\recipes\030-accessor-ifaces.json" --recipes "$E\recipes\031-jso-null-functor.json" --ports "$E\ports" --ports "$ET\ports-extra" --gpu "$E\gpu-relocations.json" --tag $TAG
if($LASTEXITCODE -ne 0){ exit 1 }
$P="$ET\prof-$TAG"; Remove-Item -Recurse -Force $P -ErrorAction SilentlyContinue
$env:SHOT_PREFIX="E-s$TAG"; $env:CONSOLE_LOG="$E\E-s$TAG-console.log"
& python "$E\tools\kiro-D-run.py" "$O\E-$TAG.html" $env:E_SET --profile $P 'wait:TitleScreen:400' 'sleep:15' 'clickif:WebModErrorsScreen:858,641' 'sleep:3' 'click:500,285' 'sleep:10' 'clickif:SelectWorldScreen:657,595' 'sleep:6' 'shot:create' 'clickif:CreateWorldScreen:341,647' 'sleep:5' 'mark' 'shots:6:20' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'tail:30'
