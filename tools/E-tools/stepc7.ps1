$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# E-c4, 140 jars, V8 --trace-gc (test-only flag) to tell whether the renderer is garbage-collecting at its heap limit
# during the stop after 'Unable to play empty soundEvent' (renderer at ~4 GB and busy while no JS runs, E-fp1c).
$S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
$env:E_JSFLAGS='--trace-gc'; $env:DEBUG='pw:browser'
$env:SHOT_PREFIX="E-fg1-s$S"; $env:CONSOLE_LOG="$E\E-fg1-s$S-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c4.html" 'wait:WebModErrorsScreen:150' 'shot:a' 'records' 'click:858,641' 'sleep:3' 'wait:TitleScreen:40' 'click:500,285' 'sleep:12' 'click:500,135' 'sleep:1' 'click:341,595' 'wait:WebModErrorsScreen:200' 'shot:b' 2>&1 | % { "$_" } | Out-File -Encoding utf8 "$E\E-fg1-s$S.full.log"
