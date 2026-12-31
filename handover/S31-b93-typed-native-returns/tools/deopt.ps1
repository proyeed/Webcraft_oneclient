# S30: count V8 deopts / optimisations per function in one lean bg m0 run. usage: deopt.ps1 -tr <translator> -src s28L|b31L -name x
param([string]$tr, [string]$src = 'b31L', [string]$name = 'x')
$S30dir = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns'
Set-Location $S30dir
$env:ELECTRON_RUN_AS_NODE = '1'; $env:S30_LEAN = '1'; $env:S30_FAST = ''; $env:S29_SRC = $src
$env:S29_PROBE = "$S30dir\scratch\s29probe.jar"; $env:S29_PCLS = 'S29Probe'
$raw = "$S30dir\scratch\deopt-$name.txt"
& 'C:\Program Files\KiroCrew\KiroCrew.exe' --trace-deopt --trace-opt tools\h600.js $tr bg ..\S26-b93-lucene-bg-compiled\scratch\docs.txt scratch\f.txt 0 '' 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -match 'bailout|deoptimiz|completed optimizing|compiling method' } | Set-Content $raw -Encoding utf8
python tools\deoptsum.py $raw
