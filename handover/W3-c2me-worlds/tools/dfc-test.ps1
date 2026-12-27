# Compile and run ports\test\DfcTest.java (C2ME DFC core) on a desktop JVM against Webcraft v30's classes and the W2 port classes.
# Webcraft's engine-classes are trimmed, so classes BlockState's static init touches but the pack lacks get empty
# stubs (ports\test\stubs, test classpath only; StubGen), found by re-running until no NoClassDefFoundError is left.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds'
$E = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30'
$zm = (Get-ChildItem 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods' -Filter 'zmatcomp-*.jar')[0].FullName
$zc = (Get-ChildItem 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods' -Filter 'zconfig-*.jar')[0].FullName
$asm = 'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\ow2\asm\asm\9.9.1\asm-9.9.1.jar;C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\ow2\asm\asm-commons\9.9.1\asm-commons-9.9.1.jar'
$cp = @("$H\ports\classes", "$H\ports\widened", "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\ports\widened", "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\ports\classes", "C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\slf4j\slf4j-api\2.0.7\slf4j-api-2.0.7.jar", "$E\port", $E, $zm, $zc, $asm,
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\authlib\9.0.75\authlib-9.0.75.jar', 'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\logging\1.7.12\logging-1.7.12.jar', "$H\ports\test\stubs") -join ';'
New-Item -ItemType Directory -Force "$H\ports\test\out", "$H\ports\test\stubs" | Out-Null
javac --release 25 -proc:none -nowarn -cp $cp -d "$H\ports\test\out" "$H\ports\test\DfcTest.java" "$H\ports\test\TRoundType.java" "$H\ports\test\StubGen.java" 2>$null
if ($LASTEXITCODE -ne 0) { "javac failed"; exit 1 }
for ($i = 0; $i -lt 40; $i++) {
  $out = & java -cp "$H\ports\test\out;$cp" DfcTest 2>&1 | ForEach-Object { "$_" }
  $miss = $out | Select-String -Pattern 'NoClassDefFoundError: (\S+)' | Select-Object -First 1
  if (-not $miss) { $out; exit 0 }
  & java -cp "$H\ports\test\out;$asm" StubGen "$H\ports\test\stubs" $miss.Matches[0].Groups[1].Value
}
"too many missing classes"; $out | Select-Object -Last 15




