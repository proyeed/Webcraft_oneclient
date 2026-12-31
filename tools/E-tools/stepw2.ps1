$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# Small isolation (fabric-api + WalksyLib + the 15:53 STB stand-in classes) on E-c2: does the 'Loading Minecraft' hang of E-fc2/E-fc1c
# show up, and where is the game thread when it does (wstack = every worker's JS stack). Own profile and names per slot.
$S=$env:E_SLOT; $env:SHOT_PREFIX="E-fw2-s$S"; $env:CONSOLE_LOG="$E\E-fw2-s$S-console.log"
& python "$E\tools\kiro-D-run.py" - "$ET\walksy.json" --profile "$ET\prof-w2-s$S" "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c2.html" 'wait:WebModErrorsScreen:600' 'sleep:5' 'records' 'shot:errs' 'click:858,641' 'sleep:3' 'wait:TitleScreen:240' 'shot:a' 'wstack' 'sleep:30' 'wstack' 'shot:b' 'eval:JSON.stringify([globalThis.__minecraftLastModCulprit,String(globalThis.__minecraftLastModError)])' 'tail:40'
