# SPL1: build splits. usage: run.ps1 -splits all,a,b,c -kinds lithium,plain
param([string[]]$splits = @('all','a','b','c'), [string[]]$kinds = @('lithium','plain'))
$D = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SPL1-b93-33-splits'
foreach ($s in $splits) { foreach ($k in $kinds) {
  $t0 = Get-Date
  python "$D\tools\split.py" $s $k > "$D\logs\build-$s-$k.log" 2>&1; $rc = $LASTEXITCODE
  "$s $k exit $rc in " + [math]::Round(((Get-Date) - $t0).TotalSeconds) + " s"
} }
