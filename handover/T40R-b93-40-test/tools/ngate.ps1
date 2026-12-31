param($tag,$html,$secs=240)
# T29 nocdp gate: 0 other browser*.lock and >=7 GB free, confirmed by a recount 10 s later, then locked.py + nocdp.py.
$L='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
function ok { $script:n=(dir $L\browser*.lock -ea 0).Count; $script:f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; return ($script:n -eq 0 -and $script:f -ge 7) }
$w=Get-Date -f HH:mm:ss
while($true){ if(ok){ Start-Sleep 10; if(ok){break} }; Start-Sleep 15 }
"gate $(Get-Date -f HH:mm:ss) 0 locks (recount after 10 s) free=$([math]::Round($f,1)) (waiting since $w)"
python "$PSScriptRoot\locked.py" python "$PSScriptRoot\nocdp.py" $tag $html $secs
"rc=$LASTEXITCODE"
