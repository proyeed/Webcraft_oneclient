# SPL1 copy of PX1\tools\run-t720.ps1: same workerd setup and same t720.mjs, but the configs, workerd stderr and
# outputs go under SPL1, and the inputs are the combined b93-33s translator + vault (b33L, b33P).
$ErrorActionPreference = 'Continue'
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
$P = "$H\PX1-polyplus-proxy"; $W = "$P\local\package\bin\workerd.exe"
$S = "$H\SPL1-b93-33-splits\harness\px1-t720"; $LOG = "$H\SPL1-b93-33-splits\logs\harness"
$env:ELECTRON_RUN_AS_NODE = '1'
python "$P\local\mkconfig.py" "$P\worker\src\index.js" 8791 mock "$S\mock.capnp" | Out-Null
python "$P\local\mkconfig.py" "$P\worker\src\index.js" 8790 real "$S\real.capnp" | Out-Null
$m = Start-Process -FilePath $W -ArgumentList @('serve', "$S\mock.capnp", '--experimental') -PassThru -WindowStyle Hidden -RedirectStandardError "$S\workerd-mock.err.txt"
$r = Start-Process -FilePath $W -ArgumentList @('serve', "$S\real.capnp", '--experimental') -PassThru -WindowStyle Hidden -RedirectStandardError "$S\workerd-real.err.txt"
Start-Sleep -Seconds 2
foreach ($v in 'L', 'P') {
  $tr = "$H\B33S-b93-33-stage\src\b33$v\jvm_js_translator.js"; $va = "$H\B33S-b93-33-stage\src\b33$v\inline_auth_vault.js"
  $o = "$LOG\I5-t720-$v.txt"
  "# command: KiroCrew.exe $P\tools\t720.mjs $tr $va 8791 8790   (workerd mock 8791 / real 8790 from $S)" | Set-Content $o
  "# sha256 translator $((Get-FileHash $tr).Hash)  vault $((Get-FileHash $va).Hash)" | Add-Content $o
  & 'C:\Program Files\KiroCrew\KiroCrew.exe' "$P\tools\t720.mjs" $tr $va 8791 8790 2>&1 | Add-Content $o
  "# exit: $LASTEXITCODE" | Add-Content $o
  Get-Content $o | Select-Object -Last 3
}
Stop-Process -Id $m.Id, $r.Id -Force -ErrorAction SilentlyContinue
