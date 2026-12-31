$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# E-c6 (with 033), 140 jars: CDP CPU profile (test-only harness step) during the stop after the menu-music line, to see what the
# page's 30 Hz 'run' timer executes while the game makes no progress. The click path covers a profile that first boots without mods.
$S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
$R="$env:E_TAG"; $env:SHOT_PREFIX="E-fc6-s$S-$R"; $env:CONSOLE_LOG="$E\E-fc6-s$S-$R-console.log"
$path=@('records','click:858,641','sleep:3','wait:TitleScreen:40','click:500,285','sleep:12','click:500,135','sleep:1','click:341,595')
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-stb\webcraft-stb-standin.jar" "goto:$O\E-c6.html" 'wait:WebModErrorsScreen:240' 'cpuprof:15' 'shot:a' @path 'wait:WebModErrorsScreen:220' 'cpuprof:15' 'shot:b'
