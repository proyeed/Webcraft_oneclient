# S30: which functions TurboFan inlines (or refuses) while optimising, from --trace-turbo-inlining. usage: inl.ps1 -tr x -src s28L -name n [-max 600]
param([string]$tr, [string]$src = 'b31L', [string]$name = 'x', [string]$max = '600')
$S30dir = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns'
Set-Location $S30dir
$env:ELECTRON_RUN_AS_NODE = '1'; $env:S30_LEAN = '1'; $env:S30_FAST = ''; $env:S29_SRC = $src
$env:S29_PROBE = "$S30dir\scratch\s29probe.jar"; $env:S29_PCLS = 'S29Probe'
& 'C:\Program Files\KiroCrew\KiroCrew.exe' --trace-turbo-inlining --trace-opt tools\h600.js $tr bg ..\S26-b93-lucene-bg-compiled\scratch\docs.txt scratch\f.txt 0 $max 2>&1 | ForEach-Object { "$_" } | Set-Content "$S30dir\scratch\inl-$name.txt" -Encoding utf8
(Get-Item "$S30dir\scratch\inl-$name.txt").Length
