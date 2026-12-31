$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$A2P='\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2'
# E7 test: E-c14 (070 + 034, no 071), Mixin's own PolyCompose config state for GuiRenderer (probe-kept4).
$H='E-c14.html'; $P="$ET\prof-e6"; $R="$env:E_TAG"; $env:SHOT_PREFIX="E7-$R"; $env:CONSOLE_LOG="$ET\E7-$R-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\$H" 'wait:Screen:300' "untiljs:$A2P\probe-ready.js:300" 'sleep:10' 'shot:lobby' "evalf:$ET\probe-kept4.js" "evalf:$A2P\probe-kept.js" 'sleep:5' 'shot:after'

