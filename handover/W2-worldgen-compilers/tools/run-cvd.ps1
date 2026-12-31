# One heavy step: (1) W2-c with the zmatcomp cache fix, (2) a second vanilla reopen of the b world,
# (3) step 6: W2-d with the 6 worldgen jars.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
& "$H\tools\heavy.ps1" w2cvd "$H\logs\heavy-cvd.log" powershell -NoProfile -File "$H\tools\cvd-inner.ps1"

