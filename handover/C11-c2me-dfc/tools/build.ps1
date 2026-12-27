# C11 build: compile stubs, then the ports (javac --release 25) against an engine dir (default beta.90).
param([string]$Eng = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\eng90\engine-classes", [string]$Out = "classes")
$ErrorActionPreference = "Stop"
$H = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C11-c2me-dfc"
$J = "C:\Users\JJ\.vscode\extensions\redhat.java-1.59.0-win32-x64\jre\25.0.5.1-win32-x86_64\bin"
$C9 = "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C9-c2me-worldgen"
$c9cp = (Get-Content "$C9\classpath.txt" -Raw).Trim() -split ';' | Where-Object { $_ -notmatch 'stub-classes|engine-classes' }
$cpBase = @("$Eng\port", $Eng) + $c9cp
Remove-Item -Recurse -Force "$H\stub-classes", "$H\$Out" -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force "$H\stub-classes", "$H\$Out" | Out-Null
$stubs = Get-ChildItem "$H\stubs" -Recurse -Filter *.java | ForEach-Object FullName
& "$J\javac.exe" --release 25 -nowarn -d "$H\stub-classes" -cp ($cpBase -join ';') $stubs
if ($LASTEXITCODE -ne 0) { throw "stub compile failed" }
$cp = @("$H\stub-classes", "$C9\classes") + $cpBase
$src = Get-ChildItem "$H\src" -Recurse -Filter *.java | ForEach-Object FullName
& "$J\javac.exe" --release 25 -nowarn -proc:none -d "$H\$Out" -sourcepath "$H\src" -cp ($cp -join ';') $src
if ($LASTEXITCODE -ne 0) { throw "port compile failed" }
($cp -join ';') | Set-Content "$H\classpath.txt"
"compiled: " + (Get-ChildItem "$H\$Out" -Recurse -Filter *.class).Count
