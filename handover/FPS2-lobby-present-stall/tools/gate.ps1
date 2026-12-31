param($tag,$html,$extra,$max,[string]$steps)
# T25 gate: start only with <=1 other browser*.lock and >=7 GB free, confirmed again by a recount 10 s later.
$L='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
function ok { $script:n=(dir $L\browser*.lock -ea 0).Count; $script:f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; return ($script:f -ge 7) }
while($true){ if(ok){ Start-Sleep 10; if(ok){break} }; "gate wait locks=$n free=$([math]::Round($f,1))"; Start-Sleep 20 }
"gate open $(Get-Date -f HH:mm:ss) locks=$n free=$([math]::Round($f,1)) (recount after 10 s)"
$env:MODS_DIR='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods'; $env:EXTRA_JARS=$extra; $env:T21_HEADED='1'; $env:M1_RELAY='ws://127.0.0.1:8765/socket/'; $env:P4_MAX=$max; $env:T36_SLOT1='1'; $env:T36_INIT="$PSScriptRoot\t36-sampler.js"
python "$PSScriptRoot\p4go.py" $tag $html --all @($steps -split '\|')
"p4go rc=$LASTEXITCODE"
