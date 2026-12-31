# Compile task B's rewritten mixins (ports\src) against Webcraft's own 26.3 classes, the mod jars and Sponge Mixin.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\ports'
$M = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
$cp = @(
  "$H\aw-classes",
  "$H\stubs\classes",
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\apache\logging\log4j\log4j-api\2.25.2\log4j-api-2.25.2.jar',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar'
 ) + (Get-ChildItem "$H\libs" -Filter *.jar | ForEach-Object FullName) + (Get-ChildItem $M -Filter *.jar | Where-Object { $_.Name -match '^(wWaypoints|language-reload|overflowanimations|OneConfig|fabric-api|NBTac|respackopts|libjf|WalksyLib|polytone|collective|vmp|servercore|debugify|smoothskies|ukulib|yet_another_config_lib|betterscreens|entity_texture_features|entity_model_features|cwb|modernfix|asynclogger|quick-pack|midnightlib)' } | ForEach-Object FullName)
$sd = 'src'; $dd = 'classes'; if ($env:SRC_DIR) { $sd = $env:SRC_DIR; $dd = 'classes-debug'; $cp = @("$H\classes") + $cp }
$src = @(Get-ChildItem (Join-Path $H $sd) -Recurse -Filter *.java | ForEach-Object FullName)
javac --release 21 -proc:none -nowarn -cp ($cp -join ';') -d (Join-Path $H $dd) @src
if ($LASTEXITCODE -eq 0) { "compiled $($src.Count) files" }





