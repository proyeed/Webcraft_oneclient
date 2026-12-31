param($tag,$html,$extra,$max,[string]$steps)
$L='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
while($true){ $n=(dir $L\browser*.lock -ea 0).Count; $f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
 if($n -le 1 -and $f -ge 7){break}; "gate wait locks=$n free=$([math]::Round($f,1))"; Start-Sleep 20 }
"gate open $(Get-Date -f HH:mm:ss) locks=$n free=$([math]::Round($f,1))"
$env:EXTRA_JARS=$extra; $env:T21_HEADED='1'; $env:M1_RELAY='ws://127.0.0.1:8765/socket/'; $env:P4_MAX=$max
python "$PSScriptRoot\p4go.py" $tag $html --all @($steps -split '\|')
"p4go rc=$LASTEXITCODE"
