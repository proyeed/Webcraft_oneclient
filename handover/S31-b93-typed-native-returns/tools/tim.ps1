# S30: alternating Node wall-time runs, bg m0, 2,315 docs, harness counters off (S30_LEAN=1).
# usage: tim.ps1 -tag X -rounds 5 -trs scratch\a.js,scratch\b.js   -> logs\tim-<tag>.txt (one JSON line per run)
param([string]$tag = 't', [int]$rounds = 5, [string]$trlist = '', [string]$pm = '0', [string]$max = '', [string]$lean = '1', [string]$nflag = '--stack-size=984')
$S30dir = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns'
Set-Location $S30dir; $trs = $trlist.Split(',')
$env:ELECTRON_RUN_AS_NODE = '1'; $env:S30_LEAN = $(if ($lean -eq 'off') { '' } else { $lean }); $env:S26_SAMPLE = ''
$env:S29_PROBE = "$S30dir\scratch\s29probe.jar"; $env:S29_PCLS = 'S29Probe'
$docsFile = '..\S26-b93-lucene-bg-compiled\scratch\docs.txt'
$logFile = "$S30dir\logs\tim-$tag.txt"; Set-Content $logFile '' -Encoding ascii
for ($rr = 1; $rr -le $rounds; $rr++) {
  for ($ti = 0; $ti -lt $trs.Count; $ti++) {
    $trFile = $trs[$ti]
    $outFile = "scratch\tim-$tag-$ti.txt"
    $env:S29_SRC = $(if ($trFile -match 's28|s29') { 's28L' } else { 'b31L' })
    $line = & 'C:\Program Files\KiroCrew\KiroCrew.exe' $nflag tools\h600.js $trFile bg $docsFile $outFile $pm $max 2>&1 | Where-Object { "$_" -like '{*' }
    Add-Content $logFile "R$rr T$ti $trFile :: $line"
  }
}
Add-Content $logFile 'done'
