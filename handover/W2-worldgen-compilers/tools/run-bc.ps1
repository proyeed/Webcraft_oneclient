# One heavy step for steps 3 and 4: build W2-b (zfastsurface port) and W2-c (+ zmatcomp port), then create the seed
# world with each (zfastnoise + zfastsurface + zconfig, then + zmatcomp) and dump it. One lock hold instead of two.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2bc-surface "$H\logs\heavy-bc.log" powershell -NoProfile -File "$H\tools\bc-inner.ps1"
