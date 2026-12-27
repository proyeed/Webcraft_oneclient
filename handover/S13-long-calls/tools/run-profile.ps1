# S13: one 140-jar first start of a b93 preview under the CPU profiler. For the conductor, ONLY when JJ is offline.
# Slot rules: locked.py takes a test slot (7 GB or more free RAM; stops the run below 1-1.5 GB) and logs take/release in
# webcraft-goal\locks\lock-events.log. The run uses its own clean Chrome profile (S13-long-calls\prof-s<slot>, deleted
# before and after), so JJ's Chrome and other tests are not touched. It closes only the browser it started.
# Usage (from any folder):  powershell -File run-profile.ps1 [-Html <preview.html>] [-Tag s13p1]
param(
  [string]$Html = "C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-14.html",
  [string]$Tag = "s13p1"
)
$T = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S13-long-calls\tools"
$env:EXTRA_JARS = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar"  # as CHK-b90-4/5
$env:P4_TAG = $Tag
Set-Location $T
# Profile 1 "ctor": from the end of the client Mixin weave to "Minecraft constructed" (chk1: 36 -> 82 s).
# Profile 2 "menu": from there to the title's boot line (chk1: 82 -> 194 s), which holds the ~96 s menu-frame call.
# 1000 us sampling: about 160k samples, a .cpuprofile of roughly 50-150 MB in logs\.
python locked.py python p13-run.py $Html --all $Tag `
  "waitline:[mods] client mixin timing::900" "profstart:1000" `
  "waitline:Minecraft constructed in:900" "profstop:ctor" "profstart:1000" `
  "waitline:[minecraft-web] boot: assets:1500" "profstop:menu" `
  "until:$T\probe-ready.js:900" "startup:first"
# Then:  python prof_top.py ..\logs\$Tag-ctor.cpuprofile 40 > ..\logs\$Tag-ctor-top.txt
#        python prof_top.py ..\logs\$Tag-menu.cpuprofile 40 > ..\logs\$Tag-menu-top.txt
# and read the [S13] / [S11] lines in ..\logs\$Tag.console.log (they need a build with recipe 295 / 290).
