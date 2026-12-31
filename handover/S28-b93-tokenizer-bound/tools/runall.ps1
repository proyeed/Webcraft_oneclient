# S28 offline proof: old (b93-30 + 570, dumped from S26's lithium page) vs new (+ 590) and the mutations.
# Writes scratch\o-*.txt and logs\offline.txt (one JSON line per run + cmp.py lines).
param([string]$new = 'scratch\translator-590.js', [string]$tag = '590')
$S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S28-b93-tokenizer-bound'
Set-Location $S
$env:ELECTRON_RUN_AS_NODE = '1'; $K = 'C:\Program Files\KiroCrew\KiroCrew.exe'
$D = '..\S26-b93-lucene-bg-compiled\scratch\docs.txt'; $old = 'src\s26L\jvm_js_translator.js'
$L = "$S\logs\offline-$tag.txt"; Set-Content $L '' -Encoding ascii
function run($tr, $mode, $out, $pm, $max) {
  $r = & $K tools\h590.js $tr $mode $D $out $pm $max 2>&1 | Where-Object { "$_" -like '{*' }
  Add-Content $L "$out :: $r"
}
function cmp($a, $b) { $r = python ..\S26-b93-lucene-bg-compiled\tools\cmp.py $a $b; Add-Content $L "CMP $a $b :: $($r -join ' / ')" }
run $old bg scratch\o-old-bg.txt 0 ''
run $new bg "scratch\o-$tag-bg.txt" 0 ''
run $old main scratch\o-old-main.txt 0 ''
run $new main "scratch\o-$tag-main.txt" 0 ''
cmp scratch\o-old-bg.txt "scratch\o-$tag-bg.txt"
cmp scratch\o-old-main.txt "scratch\o-$tag-main.txt"
cmp scratch\o-old-bg.txt scratch\o-old-main.txt
cmp scratch\o-old-bg.txt ..\S26-b93-lucene-bg-compiled\scratch\o-built-bg.txt
foreach ($pm in 1, 3, 5) {
  run $old bg "scratch\o-old-bg-m$pm.txt" $pm 300
  run $new bg "scratch\o-$tag-bg-m$pm.txt" $pm 300
  run $old main "scratch\o-old-main-m$pm.txt" $pm 300
  cmp "scratch\o-old-bg-m$pm.txt" "scratch\o-$tag-bg-m$pm.txt"
  cmp "scratch\o-old-bg-m$pm.txt" "scratch\o-old-main-m$pm.txt"
}
if ($tag -eq '590') {
  # mutation checks (must be caught): nocheck = bound Reader target accepted unchecked; flip = bound call returns type ^ 1
  foreach ($pm in 1, 5) { run scratch\translator-590-mut-nocheck.js bg "scratch\o-mut-nocheck-bg-m$pm.txt" $pm 300; cmp "scratch\o-old-bg-m$pm.txt" "scratch\o-mut-nocheck-bg-m$pm.txt" }
  run scratch\translator-590-mut-flip.js bg scratch\o-mut-flip-bg.txt 0 ''
  cmp scratch\o-old-bg.txt scratch\o-mut-flip-bg.txt
}
"done" | Add-Content $L
