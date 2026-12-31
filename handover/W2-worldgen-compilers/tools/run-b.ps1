# Heavy step w2b-zfs: build W2-b (zfastsurface port) and create the seed world with zfastnoise + zfastsurface + zconfig.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2b-zfs "$H\logs\heavy-b.log" powershell -NoProfile -File "$H\tools\build-and-drive.ps1" b "$H\subsets\zfastsurface.json" "$H\logs\drive-b.cmd" "$H\logs\drive-b.out"
