# C11: compile and run tools\DfcLayerTest.java on a desktop JVM against one engine (default beta.90) and C11's classes.
param([string]$Eng = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\eng90\engine-classes", [string]$Tag = "b90")
$H = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C11-c2me-dfc"
$J = "C:\Users\JJ\.vscode\extensions\redhat.java-1.59.0-win32-x64\jre\25.0.5.1-win32-x86_64\bin"
$C = "C:\Users\JJ\.kiro\crew\workspace\scratch-c8\c2me"
$cp = (@("$H\classes", "$Eng\port") + (Get-Content "$H\tools\testlibs.txt") + @($Eng, "$C\c2me-fabric-base-mc26.2-0.4.2-alpha.0.73-all.jar", "$C\c2me-fabric-opts-dfc-mc26.2-0.4.2-alpha.0.73.jar", "$H\tools\server-26.3-unsigned.jar")) -join ';'
$out = "$H\tools\test-$Tag"
Remove-Item -Recurse -Force $out -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force $out | Out-Null
& "$J\javac.exe" --release 25 -proc:none -nowarn -cp $cp -d $out "$H\tools\DfcLayerTest.java"
if ($LASTEXITCODE -ne 0) { "javac failed"; exit 1 }
& "$J\java.exe" -cp "$out;$cp" DfcLayerTest 2>&1 | ForEach-Object { "$_" }
