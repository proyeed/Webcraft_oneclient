$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# E-c5, 140 jars, Chrome startup trace (test-only) covering the stop after the menu-music line: which task the page thread is in
# (V8 GC, a native call, a sync GPU call) while CDP cannot pause it.
$S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
$env:E_TRACE="$E\E-ft1-s$S.trace.json;230"; $env:SHOT_PREFIX="E-ft1-s$S"; $env:CONSOLE_LOG="$E\E-ft1-s$S-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c5.html" 'wait:WebModErrorsScreen:250' 'shot:a' 'sleep:30'
