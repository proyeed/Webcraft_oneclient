$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# E6 probe: E-c12 on a copy of a working profile; what the engine knows about early-class mixins (hook slots, dormant hooks).
$H=$env:E_HTML; if(-not $H){$H='E-c12.html'}; $P="$ET\prof-e6"; $R="$env:E_TAG"; $env:SHOT_PREFIX="E6-$R"; $env:CONSOLE_LOG="$E\E6-$R-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\$H" 'wait:Screen:300' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:300" 'sleep:10' 'shot:lobby' "evalf:$ET\probe-engmix.js" "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" 'sleep:15' "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" 'shot:lobby2'
