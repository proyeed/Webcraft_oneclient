$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# The OneClient task's A2-all15.html (read-only) on my profile ET\prof1-s3 with A's full stand-in jar (AWT + java.text + STB),
# seeded under my jar's name so it replaces my STB-only copy: does this pass the OneClient LoadingOverlay that E-c7 holds at 52%?
$P="$ET\prof1-s3"; $R="$env:E_TAG"; $env:SHOT_PREFIX="E-fa15-$R"; $env:CONSOLE_LOG="$E\E-fa15-$R-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\A2-all15.html" 'wait:WebModErrorsScreen:40' 'clickif:WebModErrorsScreen:858,641' 'sleep:4' 'clickif:TitleScreen:500,285' 'sleep:10' 'clickif:SelectWorldScreen:500,135' 'sleep:1' 'clickif:SelectWorldScreen:341,595' 'wait:Screen:300' 'shots:4:60' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:120" 'shot:end'
