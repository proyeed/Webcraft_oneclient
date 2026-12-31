$ErrorActionPreference='Continue'
$env:LOCK_WAIT='9000'
while (Get-Process -Id 31648 -ea 0) { Start-Sleep 20 }
"full run done $(Get-Date -Format s)"
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\tools\build-v30.ps1" v4 -Extra "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C2-polydium-rest\recipes\040-ctor-wrapop.json,C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C2-polydium-rest\recipes\041-gameconfig-gamedata.json"
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\tools\run-html.ps1" "C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B4-v4.html" "C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\trio.json" B4-v4-trio -Steps "wait:WebModErrorsScreen:300|sleep:5|shot:errors|records|goto:C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B4-v4.html|sleep:60|wait:WebModErrorsScreen:300|sleep:10|click:858,641|sleep:3|click:858,641|wait:TitleScreen:120|sleep:10|shot:title|chord:F3,T|sleep:45|shot:f3t|tail:80"
"chain v4 done $(Get-Date -Format s)"