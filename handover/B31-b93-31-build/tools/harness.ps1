# B31 offline harnesses on the built b93-31 translator + bridge (dumped to src\b31L / src\b31P by pagediff.py).
# S27 probe (h580.js) vs S27's PC reference; S28/S26 Lucene probe (h590.js) vs S26's PC reference and S28's outputs.
$B = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B31-b93-31-build'; $H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
Set-Location $B
$env:ELECTRON_RUN_AS_NODE = '1'; $K = 'C:\Program Files\KiroCrew\KiroCrew.exe'
$L = "$B\logs\harness.txt"; Set-Content $L '' -Encoding ascii
$docs = "$H\S26-b93-lucene-bg-compiled\scratch\docs.txt"
foreach ($p in 'b31L', 'b31P') {
  foreach ($m in 'main', 'bg') {
    $o = "out\s27-$p-$m.txt"
    $r = & $K tools\h580.js "src\$p\jvm_js_translator.js" "src\$p\jvm_js_bridge.js" $m $o 2>&1 | Where-Object { "$_" -like '{*' }
    $c = python tools\cmp27.py "$H\S27-b93-append-charsequence\scratch\ref-jvm.txt" $o 0
    Add-Content $L "S27 $p $m :: $c :: $r"
  }
  $env:S28_SRC = $p
  foreach ($m in 'main', 'bg') {
    $o = "out\lu-$p-$m.txt"
    $r = & $K tools\h590.js "src\$p\jvm_js_translator.js" $m $docs $o 0 '' 2>&1 | Where-Object { "$_" -like '{*' }
    $c = python tools\cmp26.py "$H\S26-b93-lucene-bg-compiled\scratch\ref-jvm.txt" $o
    Add-Content $L "LU m0 $p $m :: $($c -join ' / ') :: $r"
  }
}
$env:S28_SRC = 'b31L'
foreach ($pm in 1, 3, 5) {
  $o = "out\lu-b31L-bg-m$pm.txt"
  $r = & $K tools\h590.js 'src\b31L\jvm_js_translator.js' bg $docs $o $pm 300 2>&1 | Where-Object { "$_" -like '{*' }
  $c = python tools\cmp26.py "$H\S28-b93-tokenizer-bound\scratch\o-590-bg-m$pm.txt" $o
  Add-Content $L "LU m$pm b31L bg vs S28 o-590-bg-m$pm :: $($c -join ' / ') :: $r"
}
'done' | Add-Content $L
