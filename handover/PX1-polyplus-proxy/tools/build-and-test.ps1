# PX1: compile PX1Ws (+ NET1's NET1Http from NET1's source, read only), write the ported CIOEngine with ASM, then run
# PolyPlus's own Ktor WebSocket client on this PC's JVM with the ported engine first on the class path and the
# BrowserWs JVM double talking to the PX1 Worker in local workerd (mock upstream, then the real Polyfrost host).
$ErrorActionPreference = 'Continue'
$P  = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PX1-polyplus-proxy'
$N1 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET1-polyplus-connection'
$pp = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar'
$A  = 'C:\Users\JJ\FabricServer\backend\libraries\org\ow2\asm'
$acp = "$A\asm\9.11\asm-9.11.jar;$A\asm-tree\9.11\asm-tree-9.11.jar;$A\asm-analysis\9.11\asm-analysis-9.11.jar;$A\asm-commons\9.11\asm-commons-9.11.jar;$A\asm-util\9.11\asm-util-9.11.jar"
$libs = ((Get-ChildItem "$N1\lib\*.jar" | ForEach-Object FullName) + 'C:\Users\JJ\FabricServer\backend\libraries\org\slf4j\slf4j-api\2.0.17\slf4j-api-2.0.17.jar') -join ';'
Set-Location $P
Remove-Item -Recurse -Force build, work\out, test\bin -ErrorAction SilentlyContinue
javac --release 8 -nowarn -d build -cp "$pp;$libs" "$N1\src\webcraft\net\BrowserFetch.java" "$N1\src\webcraft\compat\NET1Http.java" src\webcraft\net\BrowserWs.java src\webcraft\compat\PX1Ws.java
javac -nowarn -d tools\bin -cp $acp tools\PX1Port.java 2>$null
java -cp "tools\bin;$acp" PX1Port $pp build\webcraft\compat\NET1Http.class build\webcraft\compat\PX1Ws.class work\out | Tee-Object work\px1port.txt
javac -nowarn -d test\bin -cp "$pp;$libs" "$N1\test\jvm\webcraft\net\BrowserFetch.java" test\jvm\webcraft\net\BrowserWs.java test\jvm\PX1Test.java
$W = "$P\local\package\bin\workerd.exe"
foreach ($mode in 'mock', 'real') { $m = @($mode, $(if ($mode -eq 'mock') { 8791 } else { 8790 }))
  python "$P\local\mkconfig.py" "$P\worker\src\index.js" $m[1] $m[0] "$P\local\$($m[0]).capnp" | Out-Null
  $proc = Start-Process -FilePath $W -ArgumentList @('serve', "$P\local\$($m[0]).capnp", '--experimental') -PassThru -WindowStyle Hidden -RedirectStandardError "$P\work\workerd-jvm-$($m[0]).err.txt"
  Start-Sleep -Seconds 2
  java "-Dpx1.base=ws://127.0.0.1:$($m[1])" "-Dpx1.key=px1-local-test-key-0123456789abcdef" -cp "work\out;test\bin;$pp;$libs" PX1Test $m[0] 2>&1 | Where-Object { "$_" -notmatch 'SLF4J' } | Tee-Object "work\jvm-px1-$($m[0]).txt"
  Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue
}
