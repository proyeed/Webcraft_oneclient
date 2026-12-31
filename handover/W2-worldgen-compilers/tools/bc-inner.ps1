$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& powershell -NoProfile -File "$H\tools\build-and-drive.ps1" b "$H\subsets\zfastsurface.json" "$H\logs\drive-b.cmd" "$H\logs\drive-b.out"
& powershell -NoProfile -File "$H\tools\build-and-drive.ps1" c "$H\subsets\zmatcomp.json" "$H\logs\drive-c.cmd" "$H\logs\drive-c.out"
