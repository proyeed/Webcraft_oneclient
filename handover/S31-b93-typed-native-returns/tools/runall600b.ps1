# S30 offline proof (copy of S29 runall600.ps1): old = b93-31 translator + bridge (B31 src\b31L), new = + 600b, and 600 for reference.
# Modes 0 (2,315 docs), 1/3/5 (300 docs), 6 (1,100 docs); mutations flip / anyrecv / nosig of 600b. Writes scratch\p-*.txt, logs\offline-600b.txt.
$S30dir = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns'
Set-Location $S30dir
$env:ELECTRON_RUN_AS_NODE = '1'; $env:S30_LEAN = ''; $env:S30_FAST = ''; $env:S29_SRC = 'b31L'; $env:S26_SAMPLE = ''
$env:S29_PROBE = "$S30dir\scratch\s29probe.jar"; $env:S29_PCLS = 'S29Probe'
$docsFile = '..\S26-b93-lucene-bg-compiled\scratch\docs.txt'; $oldTr = 'src\b31L\jvm_js_translator.js'; $newTr = 'scratch\translator-600b.js'; $s29Tr = 'scratch\translator-600.js'
$logFile = "$S30dir\logs\offline-600b.txt"; Set-Content $logFile '' -Encoding ascii
function run($trFile, $mode, $outFile, $pm, $max) {
  $r = & 'C:\Program Files\KiroCrew\KiroCrew.exe' tools\h600.js $trFile $mode $docsFile $outFile $pm $max 2>&1 | Where-Object { "$_" -like '{*' }
  Add-Content $logFile "$outFile :: $r"
}
function cmp($fa, $fb) { $r = python ..\S26-b93-lucene-bg-compiled\tools\cmp.py $fa $fb; Add-Content $logFile "CMP $fa $fb :: $($r -join ' / ')" }
run $oldTr bg scratch\p-old-bg.txt 0 ''
run $newTr bg scratch\p-600b-bg.txt 0 ''
run $s29Tr bg scratch\p-600-bg.txt 0 ''
run $oldTr main scratch\p-old-main.txt 0 ''
run $newTr main scratch\p-600b-main.txt 0 ''
cmp scratch\p-old-bg.txt scratch\p-600b-bg.txt
cmp scratch\p-old-bg.txt scratch\p-600-bg.txt
cmp scratch\p-old-main.txt scratch\p-600b-main.txt
cmp scratch\p-old-bg.txt scratch\p-old-main.txt
cmp scratch\p-old-bg.txt ..\S26-b93-lucene-bg-compiled\scratch\ref-jvm.txt
foreach ($pm in 1, 3, 5) {
  run $oldTr bg "scratch\p-old-bg-m$pm.txt" $pm 300
  run $newTr bg "scratch\p-600b-bg-m$pm.txt" $pm 300
  run $oldTr main "scratch\p-old-main-m$pm.txt" $pm 300
  run $newTr main "scratch\p-600b-main-m$pm.txt" $pm 300
  cmp "scratch\p-old-bg-m$pm.txt" "scratch\p-600b-bg-m$pm.txt"
  cmp "scratch\p-old-main-m$pm.txt" "scratch\p-600b-main-m$pm.txt"
  cmp "scratch\p-old-bg-m$pm.txt" "scratch\p-old-main-m$pm.txt"
}
run $oldTr bg scratch\p-old-bg-m6.txt 6 1100
run $newTr bg scratch\p-600b-bg-m6.txt 6 1100
run $oldTr main scratch\p-old-main-m6.txt 6 1100
run $newTr main scratch\p-600b-main-m6.txt 6 1100
cmp scratch\p-old-bg-m6.txt scratch\p-600b-bg-m6.txt
cmp scratch\p-old-main-m6.txt scratch\p-600b-main-m6.txt
cmp scratch\p-old-bg-m6.txt scratch\p-old-main-m6.txt
run scratch\translator-600b-mut-flip.js bg scratch\p-mut-flip-bg.txt 0 ''
cmp scratch\p-old-bg.txt scratch\p-mut-flip-bg.txt
run scratch\translator-600b-mut-anyrecv.js bg scratch\p-mut-anyrecv-bg-m6.txt 6 1100
cmp scratch\p-old-bg-m6.txt scratch\p-mut-anyrecv-bg-m6.txt
run scratch\translator-600b-mut-nosig.js bg scratch\p-mut-nosig-bg-m6.txt 6 1100
cmp scratch\p-old-bg-m6.txt scratch\p-mut-nosig-bg-m6.txt
'done' | Add-Content $logFile
