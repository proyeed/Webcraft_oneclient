# Heavy step w2c-zmc: build W2-c (zmatcomp port) and create the seed world with zfastnoise + zfastsurface + zmatcomp + zconfig.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2c-zmc "$H\logs\heavy-c.log" powershell -NoProfile -File "$H\tools\build-and-drive.ps1" c "$H\subsets\zmatcomp.json" "$H\logs\drive-c.cmd" "$H\logs\drive-c.out"
