# Compile task W3's ports (ports\src) against Webcraft v30's own 26.3 classes, W2's widened copies and compiled
# ports (W3 classes may use them), the mod jars, C2ME's nested module jars, Sponge Mixin, MixinExtras and ASM.
# Output: ports\classes. Usage: build-src.ps1 [srcdir] [outdir]  (defaults ports\src, ports\classes)
param([string]$Src = '', [string]$Out = '')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\ports'
$H2 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\ports'
$L = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen\ports\libs'
$M = 'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
if (-not $Src) { $Src = "$H\src" }
if (-not $Out) { $Out = "$H\classes" }
$cp = @("$H\widened", "$H2\widened",
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30\port',
  'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30',
  "$H2\classes",
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\net\fabricmc\sponge-mixin\0.17.5+mixin.0.8.7\sponge-mixin-0.17.5+mixin.0.8.7.jar',
  'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\ow2\asm\asm\9.9.1\asm-9.9.1.jar'
 ) + (Get-ChildItem "$L" -Filter *.jar | ForEach-Object FullName) `
   + (Get-ChildItem "$L\nested" -Filter *.jar | ForEach-Object FullName) `
   + (Get-ChildItem $M -Filter *.jar | Where-Object { $_.Name -match '^(zfastnoise|zfastsurface|zmatcomp|zconfig|modernfix|fabric-api)' } | ForEach-Object FullName)
$files = @(Get-ChildItem $Src -Recurse -Filter *.java | ForEach-Object FullName)
New-Item -ItemType Directory -Force $Out | Out-Null
javac --release 25 -proc:none -nowarn -cp ($cp -join ';') -d $Out @files
if ($LASTEXITCODE -eq 0) { "compiled $($files.Count) files -> $Out" } else { exit 1 }
