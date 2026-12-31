# Heavy step w2d2-nodfc: step 6 bisect: W2-d2 = W2-d without the two C2ME DFC entries and create the seed world with the 6 worldgen jars.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2d2-nodfc "$H\logs\heavy-d2.log" powershell -NoProfile -File "$H\tools\build-and-drive-e.ps1" d2 "$H\subsets\worldgen.json" "$H\logs\drive-d2.cmd" "$H\logs\drive-d2.out"


