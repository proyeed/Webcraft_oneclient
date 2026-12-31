$E='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-E'
$O='C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$ET='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
$A2='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2'
# E7: E-c17 = c6a set (C6 ready file) with my 070 instead of 071 + my GlDeviceAccessor/RenderTargetFbo ports (ET\mkc17.py).
# was: E-c7 = E-c6 (030-033) + the OneClient task's recipes 040-080 and its port folder (read-only), with the 19:46 stand-in jar's
# STB + webcraft/compat classes (ET\mkstb2.py). 040 fixes the ConcurrentLinkedQueue iterator.remove that makes PolyCompose's
# HostEvents.afterFrames tasks re-run (GpuWarmup index past the list), 080 the reload/Resource Packs NPEs. Then the 140-jar world run.
$TAG='c16'; $S=$env:E_SLOT; $P="$ET\prof1"
if ($S -eq '2') { $P="$ET\prof1-s2" }
if ($S -eq '3') { $P="$ET\prof1-s3" }
$H='E-a6e2.html'; $P="$ET\prof-e9c"; $R="$env:E_TAG"; $env:SHOT_PREFIX="E9-$R"; $env:CONSOLE_LOG="$ET\E9-$R-console.log"
& python "$E\tools\kiro-D-run.py" - --noseed --profile $P --keep-profile "seedx:$ET\standin-full\webcraft-stb-standin.jar" "goto:$O\$H" 'wait:Screen:300' "untiljs:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-ready.js:300" 'sleep:10' 'shot:lobby' "evalf:$ET\probe-chain.js" 'sleep:5' "evalf:$ET\probe-chain.js" "evalf:$ET\probe-drawcount.js" 'sleep:5' "evalf:$ET\probe-drawcount.js" "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" 'sleep:15' "evalf:\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\probe-kept.js" 'shot:lobby2' 'sleep:30' 'shot:lobby3' "evalf:$ET\probe-glwatch.js"















