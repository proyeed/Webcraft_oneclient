param($tag,$html,$extra,$max,[string]$steps)
# T39 gate: >=7 GB free for 60 s in a row (brief), no other browser*.lock held, then locked.py --slot1-only (stop at 1.5 GB for 2 checks).
$L='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
$since=$null
while($true){ $n=(dir $L\browser*.lock -ea 0).Count; $f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB
  if($f -ge 7 -and $n -eq 0){ if(-not $since){$since=Get-Date}; if(((Get-Date)-$since).TotalSeconds -ge 60){break} } else { $since=$null }
  "gate wait $(Get-Date -f HH:mm:ss) locks=$n free=$([math]::Round($f,2))"; Start-Sleep 10 }
"gate open $(Get-Date -f HH:mm:ss) locks=$n free=$([math]::Round($f,2)) (>=7 GB for 60 s)"
$env:MODS_DIR='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods'; $env:SCN_ALLOW='cdn.modrinth.com'; $env:EXTRA_JARS=$extra; $env:T21_HEADED='1'; $env:M1_RELAY='ws://127.0.0.1:8765/socket/'; $env:P4_MAX=$max; $env:T36_SLOT1='1'; $env:T36_INIT="$PSScriptRoot\t36-sampler.js"
python "$PSScriptRoot\p4go.py" $tag $html --all @($steps -split '\|')
"p4go rc=$LASTEXITCODE"
