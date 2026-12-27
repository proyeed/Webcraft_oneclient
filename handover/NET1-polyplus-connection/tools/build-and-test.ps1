# NET1: compile NET1Http, write the ported CIOEngine with ASM, then run PolyPlus's own Ktor client on this PC's JVM
# with the ported engine first on the class path (JVM BrowserFetch test double instead of the browser).
$ErrorActionPreference = 'Continue'
$N  = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET1-polyplus-connection'
$pp = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar'
$A  = 'C:\Users\JJ\FabricServer\backend\libraries\org\ow2\asm'
$acp = "$A\asm\9.11\asm-9.11.jar;$A\asm-tree\9.11\asm-tree-9.11.jar;$A\asm-analysis\9.11\asm-analysis-9.11.jar;$A\asm-commons\9.11\asm-commons-9.11.jar;$A\asm-util\9.11\asm-util-9.11.jar"
$libs = ((Get-ChildItem "$N\lib\*.jar" | ForEach-Object FullName) + 'C:\Users\JJ\FabricServer\backend\libraries\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar') -join ';'
Set-Location $N
Remove-Item -Recurse -Force build, work\out, test\bin -ErrorAction SilentlyContinue
javac --release 8 -nowarn -d build -cp "$pp;$N\lib\kotlin-stdlib-2.4.21.jar" src\webcraft\net\BrowserFetch.java src\webcraft\compat\NET1Http.java
javac -nowarn -d tools\bin -cp $acp tools\NET1Port.java 2>$null
java -cp "tools\bin;$acp" NET1Port $pp build\webcraft\compat\NET1Http.class work\out | Tee-Object work\net1port.txt
javac -nowarn -d test\bin -cp "$pp;$libs" test\jvm\webcraft\net\BrowserFetch.java test\jvm\NET1Test.java 2>$null
"--- run A: NET1-ported CIOEngine first on the class path" | Tee-Object work\jvm-test-ported.txt
java -cp "work\out;test\bin;$pp;$libs" NET1Test 2>&1 | Where-Object { "$_" -notmatch 'SLF4J' } | Tee-Object -Append work\jvm-test-ported.txt
"--- run B: the jar's own CIOEngine (control)" | Tee-Object work\jvm-test-control.txt
java -cp "test\bin;$pp;$libs" NET1Test 2>&1 | Where-Object { "$_" -notmatch 'SLF4J' } | Tee-Object -Append work\jvm-test-control.txt
