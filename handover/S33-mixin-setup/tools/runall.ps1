# S33: equality runs. JVM reference, then the real b93-32 translator (old), + recipe 633 (new), and two mutants.
# Harness setup: no bridge (game-class stand-ins not needed for ASM), translator ASM fallback classes removed so the
# real ASM in mixinrt.jar runs, as on the page (see HANDOVER section 4).
$S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup'
Set-Location $S
$env:ELECTRON_RUN_AS_NODE = '1'; $env:S33_NO_BRIDGE = '1'; Remove-Item Env:S33_BRIDGE_FIRST -ErrorAction SilentlyContinue
java -cp "probe\mixinrt.jar;probe\cls;probe\refcls" S33Ref logs\corpus.bin logs\eq-ref.txt
foreach ($v in 'old', 'new', 'mutK', 'mutV') {
  & 'C:\Program Files\KiroCrew\KiroCrew.exe' tools\h633.js "scratch\$v.js" "logs\eq-$v.txt" 0 2>$null | Select-Object -Last 1 | Tee-Object -Append logs\eq-runs.txt
}
python tools\cmp.py logs\eq-ref.txt logs\eq-old.txt logs\eq-new.txt logs\eq-mutK.txt logs\eq-mutV.txt | Tee-Object logs\eq-cmp.txt
