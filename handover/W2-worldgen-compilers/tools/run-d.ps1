# Heavy step w2d-6jars: step 6: build W2-d (all W2 + W entries, D + E recipes) and create the seed world with the 6 worldgen jars.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2d-6jars "$H\logs\heavy-d.log" powershell -NoProfile -File "$H\tools\build-and-drive-e.ps1" d "$H\subsets\worldgen.json" "$H\logs\drive-d.cmd" "$H\logs\drive-d.out"

