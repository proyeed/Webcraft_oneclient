# PX1: run t720.mjs (recipes 720/721 cut from the patched b93-32 translator and vault) against the Worker in local workerd.
$ErrorActionPreference = 'Continue'
$P = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PX1-polyplus-proxy'; $W = "$P\local\package\bin\workerd.exe"
$env:ELECTRON_RUN_AS_NODE = '1'
python "$P\local\mkconfig.py" "$P\worker\src\index.js" 8791 mock "$P\local\mock.capnp" | Out-Null
python "$P\local\mkconfig.py" "$P\worker\src\index.js" 8790 real "$P\local\real.capnp" | Out-Null
$m = Start-Process -FilePath $W -ArgumentList @('serve', "$P\local\mock.capnp", '--experimental') -PassThru -WindowStyle Hidden -RedirectStandardError "$P\work\workerd-t720-mock.err.txt"
$r = Start-Process -FilePath $W -ArgumentList @('serve', "$P\local\real.capnp", '--experimental') -PassThru -WindowStyle Hidden -RedirectStandardError "$P\work\workerd-t720-real.err.txt"
Start-Sleep -Seconds 2
foreach ($tag in 'b32L', 'b32P', 'builtL', 'builtP') {
  & 'C:\Program Files\KiroCrew\KiroCrew.exe' "$P\tools\t720.mjs" $(if ($tag -like 'built*') { "$P\work\$tag\translator.js" } else { "$P\work\translator-$tag-px1.js" }) $(if ($tag -like 'built*') { "$P\work\$tag\vault.js" } else { "$P\work\vault-$tag-px1.js" }) 8791 8790 2>&1 | Tee-Object "$P\work\t720-$tag.txt" | Select-Object -Last 3
}
Stop-Process -Id $m.Id, $r.Id -Force -ErrorAction SilentlyContinue
