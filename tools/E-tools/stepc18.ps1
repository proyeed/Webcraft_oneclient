$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
# E-c7 unchanged, but with A's full stand-in jar (AWT + java.text + STB + compat) seeded under my jar's name: A2-all15 passed the
# OneClient LoadingOverlay on this profile with that jar (E-fa15-a1, overlay closed at 175 s) while E-c7 with the STB/compat-only jar holds at 52%.
$P="$ET\prof1-s3"; $R="$env:E_TAG"; $env:SHOT_PREFIX="E-fc7j-$R"; $env:CONSOLE_LOG="$E\E-fc7j-$R-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\E-c7.html" 'wait:WebModErrorsScreen:40' 'clickif:WebModErrorsScreen:858,641' 'sleep:4' 'clickif:TitleScreen:500,285' 'sleep:10' 'clickif:SelectWorldScreen:500,135' 'sleep:1' 'clickif:SelectWorldScreen:341,595' 'wait:Screen:300' 'shots:3:60' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:60" 'shot:end'
