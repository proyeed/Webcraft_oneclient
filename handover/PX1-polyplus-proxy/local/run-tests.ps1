# PX1: run the Worker in local workerd (Cloudflare's runtime) and exercise it with tworker.mjs.
#   real : outbound to the real Polyfrost / Microsoft hosts (no account; one device code is requested, nobody enters it)
#   mock : outbound to mock-upstream.js (full sign-in + WebSocket path)
#   mutants: two deliberately broken allowlists; the harness must FAIL on each (exit code != 0) = caught
param([switch]$NoDevice)
$ErrorActionPreference = 'Continue'
$L = $PSScriptRoot; $W = "$L\package\bin\workerd.exe"; $K = 'C:\Program Files\KiroCrew\KiroCrew.exe'
$env:ELECTRON_RUN_AS_NODE = '1'
$out = "$L\..\work"; New-Item -ItemType Directory -Force $out | Out-Null
function RunOne($name, $worker, $port, $mode, $extra) {
  python "$L\mkconfig.py" $worker $port $mode "$L\$name.capnp" | Out-Null
  $p = Start-Process -FilePath $W -ArgumentList @('serve', "$L\$name.capnp", '--experimental') -PassThru -WindowStyle Hidden -RedirectStandardError "$out\workerd-$name.err.txt" -RedirectStandardOutput "$out\workerd-$name.out.txt"
  Start-Sleep -Seconds 2
  $args2 = @("$L\tworker.mjs", "http://127.0.0.1:$port", $mode) + $extra
  & $K @args2 2>&1 | Tee-Object "$out\tworker-$name.txt" | Out-Null
  $rc = $LASTEXITCODE
  Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
  return $rc
}
$dev = @(); if ($NoDevice) { $dev = @('--no-device') }
$r1 = RunOne 'real' "$L\..\worker\src\index.js" 8790 'real' $dev
$r2 = RunOne 'mock' "$L\..\worker\src\index.js" 8791 'mock' @()
# mutant A: a wildcard in the forward allowlist; mutant B: an extra ordinary host (example.com)
$src = Get-Content -Raw "$L\..\worker\src\index.js"
$a = $src.Replace('export const FWD_HOSTS = Object.freeze(["plus.polyfrost.org",', 'export const FWD_HOSTS = Object.freeze(["*", "plus.polyfrost.org",')
$b = $src.Replace('export const FWD_HOSTS = Object.freeze(["plus.polyfrost.org",', 'export const FWD_HOSTS = Object.freeze(["example.com", "plus.polyfrost.org",')
if ($a -eq $src -or $b -eq $src) { 'mutant anchor not found'; exit 2 }
[IO.File]::WriteAllText("$L\mutant-a.js", $a); [IO.File]::WriteAllText("$L\mutant-b.js", $b)
$r3 = RunOne 'mutant-a' "$L\mutant-a.js" 8792 'mock' @()
$r4 = RunOne 'mutant-b' "$L\mutant-b.js" 8793 'mock' @()
$sum = @(
  "real   : exit $r1 ($((Select-String -Path "$out\tworker-real.txt" -Pattern '^tworker').Line))",
  "mock   : exit $r2 ($((Select-String -Path "$out\tworker-mock.txt" -Pattern '^tworker').Line))",
  "mutantA (wildcard '*' in FWD_HOSTS): exit $r3 -> $(if ($r3 -ne 0) {'CAUGHT'} else {'NOT CAUGHT'}); first FAIL: $((Select-String -Path "$out\tworker-mutant-a.txt" -Pattern '^FAIL' | Select-Object -First 1).Line)",
  "mutantB ('example.com' in FWD_HOSTS): exit $r4 -> $(if ($r4 -ne 0) {'CAUGHT'} else {'NOT CAUGHT'}); first FAIL: $((Select-String -Path "$out\tworker-mutant-b.txt" -Pattern '^FAIL' | Select-Object -First 1).Line)"
)
$sum | Tee-Object "$out\tworker-summary.txt"
