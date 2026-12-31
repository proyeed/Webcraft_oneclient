# Scratch builds of b93-15's two lines + OPT1 recipes (never the Desktop). Run from anywhere.
$H='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; $O="$H\OPT1-empty-options"
Set-Location $H
$env:REAPPLY_TAG_MODE='jvm'; $env:B93_EXTRA_PORTS="$H\P1-pruned-injectors\ports;$H\NET1-polyplus-connection\ports"
$tail=@('S13-long-calls\recipes','S14-compile-cache\recipes','B93-15\recipes',"$O\recipes")
$mid=@('L3-b93-6\recipes','S9-b93-join-reload\recipes','B93-7\recipes','S10-countdown\recipes','B93-9-alttab\recipes','B93-10-lobby-render\recipes','P1-pruned-injectors\recipes','B93-12-lobby-avatar\recipes','NET1-polyplus-connection\recipes','B93-13\recipes','S11-startup-freezes\recipes')
$plain=@('S7-b93-startup\recipes','S8-b93-one-reload\recipes','L2-early-ctor-plain\recipes')+$mid+$tail
$lith=@('S7-b93-startup\recipes','L1-lithium-blockinfo\recipes','S8-b93-one-reload\recipes')+$mid+$tail
New-Item -ItemType Directory -Force "$O\scratch\o1","$O\scratch\o1L" | Out-Null
$env:B90_TAG='OPT1-o1'; python B93-11\tools\build93_11.py B93-3\recipes "$O\scratch\o1\webcraft-opt1-scratch.html" @plain *> "$O\scratch\o1\build.log"; "plain rc $LASTEXITCODE"
$env:B90_TAG='OPT1-o1L'; python B93-11\tools\build93_11.py B93-3\recipesL "$O\scratch\o1L\webcraft-opt1-scratch-lithium.html" @lith *> "$O\scratch\o1L\build.log"; "lith rc $LASTEXITCODE"
