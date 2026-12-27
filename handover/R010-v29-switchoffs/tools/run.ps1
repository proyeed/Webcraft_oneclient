param([string]$Tag, [string]$Html)
# R010 140-jar run: start -> lobby -> Right Shift (OneConfig) -> Escape -> F5 -> lobby -> Right Shift. Same steps as LO1's lo5b.
$R = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\R010-v29-switchoffs'
$T = "$R\tools"
$env:P4_MAX = '2400'
$env:EXTRA_JARS = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar'  # same 141st jar as LO1's runs
python "$T\p4go.py" $Tag $Html --all "until:$T\probe-ready.js:600" startup:first "probe:$T\probe-records2.js" "probe:$T\probe-r010.js" sleep:5 click:499,418 sleep:8 click:142,547 sleep:8 click:574,646 sleep:5 shot:lobby key:ShiftRight sleep:6 "probe:$T\probe-screen.js" shot:oc key:Escape sleep:4 "probe:$T\probe-screen.js" "probe:$T\probe-r010.js" sleep:5 reload "until:$T\probe-ready.js:600" startup:reload sleep:5 shot:l2a click:590,547 sleep:5 shot:l2c key:ShiftRight sleep:6 "probe:$T\probe-screen.js" shot:oc2 "probe:$T\probe-r010.js"
