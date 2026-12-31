$ErrorActionPreference='Continue'
$env:LOCK_WAIT='6000'
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\build-v30.ps1" a1
powershell -NoProfile -File "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\run-html.ps1" "C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\B5-a1.html" "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\subsets\s1.json" B5-a1-s1 -Steps "wait:TitleScreen:240|sleep:10|shot:title|evalfile:C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\monprobe.js|key:F11|sleep:5|shot:f11|evalfile:C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\tools\monprobe.js|key:F11|sleep:3|records|tail:80"
"chain a1 done $(Get-Date -Format s)"