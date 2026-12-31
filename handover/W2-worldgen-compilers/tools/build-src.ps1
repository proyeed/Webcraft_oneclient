# Compile task W's rewritten mixins (ports\src) against Webcraft's own 26.3 classes, the mod jars
# (nested c2me module jars extracted to ports\libs\nested) and Sponge Mixin. Output: ports\classes.
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\ports'
$L = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen\ports\libs'
$M = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
$cp = @("$H\widened",
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30\port',
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\ow2\asm\asm\9.9.1\asm-9.9.1.jar'
 ) + (Get-ChildItem "$L" -Filter *.jar | ForEach-Object FullName) `
   + (Get-ChildItem "$L\nested" -Filter *.jar | ForEach-Object FullName) `
   + (Get-ChildItem $M -Filter *.jar | Where-Object { $_.Name -match '^(zfastnoise|zfastsurface|zmatcomp|zconfig|modernfix|fabric-api)' } | ForEach-Object FullName)
$src = @(Get-ChildItem "$H\src" -Recurse -Filter *.java | ForEach-Object FullName)
New-Item -ItemType Directory -Force "$H\classes" | Out-Null
javac --release 25 -proc:none -nowarn -cp ($cp -join ';') -d "$H\classes" @src
if ($LASTEXITCODE -eq 0) { "compiled $($src.Count) files" } else { exit 1 }


