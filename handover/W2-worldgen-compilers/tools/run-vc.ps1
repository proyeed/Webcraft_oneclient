# One heavy step: (1) vanilla reference for the W2 seed (W2-a.html, no mods, reopens the b world without its chunks),
# (2) rebuild W2-c (zmatcomp port, with error logging around its world-gen entry points) and create the seed world.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2vc "$H\logs\heavy-vc.log" powershell -NoProfile -File "$H\tools\vc-inner.ps1"
