# Task B5: compile B5's rewritten mod classes (ports\src) against Webcraft's 26.3 classes, the mod jars, Sponge Mixin,
# MixinExtras and B4's compiled ports. Checks free RAM >= 2 GB first (conductor rule for javac, 5:45 PM).
$B = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B5-b4-rows\ports'
$H4 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\ports'
$M = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
$c = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
if ($c -lt 2) { "RAM free $([math]::Round($c,1)) GB < 2 GB, not compiling"; exit 2 }   # conductor 5:45 PM
$cp = @(
  "$B\aw-classes", "$H4\aw-classes", "$H4\stubs\classes", "$H4\classes",
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\lwjgl\lwjgl-sdl\3.4.3\lwjgl-sdl-3.4.3.jar',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar'
 ) + (Get-ChildItem "$H4\libs" -Filter *.jar | ForEach-Object FullName) + (Get-ChildItem $M -Filter *.jar | Where-Object { $_.Name -match '^(polytone|cwb|debugify|fabric-api|yet_another_config_lib|midnightlib)' } | ForEach-Object FullName)
$src = @(Get-ChildItem "$B\src" -Recurse -Filter *.java | ForEach-Object FullName)
javac --release 21 -proc:none -nowarn -cp ($cp -join ';') -d "$B\classes" @src
if ($LASTEXITCODE -eq 0) { "compiled $($src.Count) files" }
