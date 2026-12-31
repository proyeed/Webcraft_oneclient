$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
# step 6 bisect (test jar only): W2-e (54 entries incl. the DFC root-record rebuild, D + E recipes) with C2ME without
# chunk-system, scheduling, threading-lighting, general-threading, notickvd (keeps IO modules and worldgen-threading), + zconfig
& powershell -NoProfile -File "$H\tools\build-and-drive-e.ps1" e "$H\subsets\c2me-noA.json" "$H\logs\drive-d12.cmd" "$H\logs\drive-d12.out"
