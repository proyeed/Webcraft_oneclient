# C12: full offline bit-exact run. Java side (26.3 classes on the desktop JVM, SIMD hooks null) for three class sets,
# then the wasm kernels on each case file. Seeds and counts as in the hand-over.
$C = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C12-c2me-natives'
$E90 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\eng90\engine-classes'
$E93 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93\eng93\engine-classes'
$libs = Get-Content "$C\test\libs.txt"
$srv = "$C\test\server-26.3-unsigned.jar"
$seeds = '0', '1', '42', '-123456789', '8675309'
$sets = [ordered]@{
  'b90' = "$C\test\cls;$E90\port;$E90;$srv;$libs"
  'b93' = "$C\test\cls;$E93\port;$E93;$srv;$libs"
  'mojang' = "$C\test\cls;$srv;$libs"
}
foreach ($k in $sets.Keys) {
  $bin = "$C\test\cases-$k.bin"
  java --enable-native-access=ALL-UNNAMED -cp $sets[$k] Oracle263 $bin 20000 300 3000 @seeds 2>&1 | Select-String 'STDOUT' | % { $_.Line } | Out-File "$C\test\oracle-$k.log" -Encoding utf8
  $env:ELECTRON_RUN_AS_NODE = 1
  & 'C:\Program Files\KiroCrew\KiroCrew.exe' "$C\test\run-wasm.mjs" "$C\natives\wasm\c2me-opts-natives-math-263.wasm" $bin "$C\test\result-$k.json" | Out-Null
  "$k rc=$LASTEXITCODE"
  Get-Content "$C\test\result-$k.json" | Select-String '"(stackPoints|stackPointMismatch|volumes|volumeValues|volumeMismatch|endPoints|endMismatch|mismatches)"'
}
