param($tag,$html,[string]$steps,$max='1500',$extra='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar',$spec='--all')
# WGP1 gate: one test browser at a time on this PC (T36, FRZ2 also test). Start only when NO browser*.lock is held and
# >= 7 GB RAM is free, confirmed again by a recount 10 s later. locked.py then takes a slot and stops the run if free RAM
# stays below its floor; watch.py ends it on 5-min silence or the max time. Headed real-GPU Chrome, own profile under
# WGP1\prof-<tag> (deleted before and after the run), full Console + CDP Log entries to logs\<tag>.console.log.
# Mods: the 140 jars of input_mods + the FRZ1 stand-ins jar = 141, as T36.
$L='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
function ok { $script:n=(dir $L\browser*.lock -ea 0).Count; $script:f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB; return ($script:n -eq 0 -and $script:f -ge 7) }
while($true){ if(ok){ Start-Sleep 10; if(ok){break} }; "gate wait $(Get-Date -f HH:mm:ss) locks=$n free=$([math]::Round($f,1))"; Start-Sleep 20 }
"gate open $(Get-Date -f HH:mm:ss) locks=$n free=$([math]::Round($f,1)) (recount after 10 s)"
$env:T21_HEADED='1'; $env:P4_MAX=$max; $env:EXTRA_JARS=$extra
python "$PSScriptRoot\p4go.py" $tag $html $spec @($steps -split '\|')
"p4go rc=$LASTEXITCODE $(Get-Date -f HH:mm:ss)"
