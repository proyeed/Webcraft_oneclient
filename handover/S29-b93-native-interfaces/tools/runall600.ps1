# S29 offline proof: old (b93-30 + 570 + 590, dumped from S28's lithium page) vs new (+ 600) and the mutations.
# Probe: S29Probe (S28Probe + mode 6, the CharSequence receiver kinds). Writes scratch\p-*.txt and logs\offline-<tag>.txt.
param([string]$new = 'scratch\translator-600.js', [string]$tag = '600')
$S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S29-b93-native-interfaces'
Set-Location $S
$env:ELECTRON_RUN_AS_NODE = '1'; $K = 'C:\Program Files\KiroCrew\KiroCrew.exe'
$env:S29_PROBE = "$S\scratch\s29probe.jar"; $env:S29_PCLS = 'S29Probe'; $env:S26_SAMPLE = ''
$D = '..\S26-b93-lucene-bg-compiled\scratch\docs.txt'; $old = 'src\s28L\jvm_js_translator.js'
$L = "$S\logs\offline-$tag.txt"; Set-Content $L '' -Encoding ascii
function run($tr, $mode, $out, $pm, $max) {
  $r = & $K tools\h600.js $tr $mode $D $out $pm $max 2>&1 | Where-Object { "$_" -like '{*' }
  Add-Content $L "$out :: $r"
}
function cmp($a, $b) { $r = python ..\S26-b93-lucene-bg-compiled\tools\cmp.py $a $b; Add-Content $L "CMP $a $b :: $($r -join ' / ')" }
run $old bg scratch\p-old-bg.txt 0 ''
run $new bg "scratch\p-$tag-bg.txt" 0 ''
run $old main scratch\p-old-main.txt 0 ''
run $new main "scratch\p-$tag-main.txt" 0 ''
cmp scratch\p-old-bg.txt "scratch\p-$tag-bg.txt"
cmp scratch\p-old-main.txt "scratch\p-$tag-main.txt"
cmp scratch\p-old-bg.txt scratch\p-old-main.txt
cmp scratch\p-old-bg.txt ..\S28-b93-tokenizer-bound\scratch\o-590-bg.txt
foreach ($pm in 1, 3, 5) {
  run $old bg "scratch\p-old-bg-m$pm.txt" $pm 300
  run $new bg "scratch\p-$tag-bg-m$pm.txt" $pm 300
  run $old main "scratch\p-old-main-m$pm.txt" $pm 300
  cmp "scratch\p-old-bg-m$pm.txt" "scratch\p-$tag-bg-m$pm.txt"
  cmp "scratch\p-old-bg-m$pm.txt" "scratch\p-old-main-m$pm.txt"
}
run $old bg scratch\p-old-bg-m6.txt 6 1100
run $new bg "scratch\p-$tag-bg-m6.txt" 6 1100
run $old main scratch\p-old-main-m6.txt 6 1100
run $new main "scratch\p-$tag-main-m6.txt" 6 1100
cmp scratch\p-old-bg-m6.txt "scratch\p-$tag-bg-m6.txt"
cmp scratch\p-old-main-m6.txt "scratch\p-$tag-main-m6.txt"
cmp scratch\p-old-bg-m6.txt scratch\p-old-main-m6.txt
if ($tag -eq '600') {
  # mutation checks (must be caught): flip = a 600-bound call returning int returns it ^ 1;
  # anyrecv = a bound receiver's target accepted without proof; nosig = lambda / Proxy / own-function objects bound by their __cls
  run scratch\translator-600-mut-flip.js bg scratch\p-mut-flip-bg.txt 0 ''
  cmp scratch\p-old-bg.txt scratch\p-mut-flip-bg.txt
  run scratch\translator-600-mut-anyrecv.js bg scratch\p-mut-anyrecv-bg-m6.txt 6 1100
  cmp scratch\p-old-bg-m6.txt scratch\p-mut-anyrecv-bg-m6.txt
  run scratch\translator-600-mut-nosig.js bg scratch\p-mut-nosig-bg-m6.txt 6 1100
  cmp scratch\p-old-bg-m6.txt scratch\p-mut-nosig-bg-m6.txt
}
"done" | Add-Content $L
