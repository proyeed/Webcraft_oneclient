# S22: run a list of runs one after another through run.ps1; a run refused by the gate (exit 3) is retried every 60 s.
# usage: series.ps1 -list <file with one "tag|html|script|extra" per line>
param([string]$list)
$S = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S22-b93-interp-calls'
foreach ($r in (Get-Content $list | Where-Object { $_ -and -not $_.StartsWith('#') })) {
  $p = $r -split '\|'; $tag = $p[0]; $html = $p[1]; $script = $p[2]; $extra = $p[3]
  while ($true) {
    "$(Get-Date -f HH:mm:ss) start $tag"
    if ($extra) { $out = powershell -File "$S\tools\run.ps1" -tag $tag -html $html -secs 160 -script $script -extra $extra } else { $out = powershell -File "$S\tools\run.ps1" -tag $tag -html $html -secs 160 -script $script }
    $out
    if (($out -join "`n") -match 'gate: not started') { Start-Sleep 60; continue }
    break
  }
  "$(Get-Date -f HH:mm:ss) end $tag"
}
