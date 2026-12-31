$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# Small check: does E-c2 (+ new STB classes) get past "Loading Minecraft" with WalksyLib + Fabric API only? Stack dumps if not.
$env:SHOT_PREFIX="E-fw1"; $env:CONSOLE_LOG="$E\E-fw1-console.log"
& python "$E\tools\kiro-D-run.py" - "$ET\walksy.json" --profile "$ET\prof-w" "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c2.html" 'wait:TitleScreen:200' 'shot:a' 'jsstack' 'sleep:20' 'jsstack' 'shot:b' 'records' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])'
