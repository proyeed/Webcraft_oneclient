# Compile task B's rewritten mixins (ports\src) against Webcraft's own 26.3 classes, the mod jars and Sponge Mixin.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\ports'
$M = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
$cp = @(
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar'
 ) + (Get-ChildItem "$H\libs" -Filter *.jar | ForEach-Object FullName) + (Get-ChildItem $M -Filter *.jar | Where-Object { $_.Name -match '^(wWaypoints|language-reload|overflowanimations|OneConfig|fabric-api|NBTac|respackopts|libjf|WalksyLib|polytone|collective|vmp|servercore)' } | ForEach-Object FullName)
$src = Get-ChildItem "$H\src" -Recurse -Filter *.java | ForEach-Object FullName
javac --release 21 -proc:none -nowarn -cp ($cp -join ';') -d "$H\classes" @src
if ($LASTEXITCODE -eq 0) { "compiled $($src.Count) files" }





