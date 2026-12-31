# S30: V8 CPU profile of one lean bg m0 run. usage: prof.ps1 -tr <translator> -name <out name> [-src b31L|s28L]
param([string]$tr, [string]$name, [string]$src = 'b31L')
$S30dir = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns'
Set-Location $S30dir
$env:ELECTRON_RUN_AS_NODE = '1'; $env:S30_LEAN = '1'; $env:S26_SAMPLE = ''; $env:S29_SRC = $src
$env:S29_PROBE = "$S30dir\scratch\s29probe.jar"; $env:S29_PCLS = 'S29Probe'
New-Item -ItemType Directory -Force "$S30dir\scratch\prof" | Out-Null
& 'C:\Program Files\KiroCrew\KiroCrew.exe' --cpu-prof --cpu-prof-dir="$S30dir\scratch\prof" --cpu-prof-name="$name.cpuprofile" tools\h600.js $tr bg ..\S26-b93-lucene-bg-compiled\scratch\docs.txt "scratch\prof-$name.txt" 0 '' 2>&1 | Where-Object { "$_" -like '{*' } | ForEach-Object { $_.Substring(0, 200) }
