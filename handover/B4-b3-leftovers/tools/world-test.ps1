# Task B2: full 140-jar run + world test on one build, under the shared lock.
# Steps: mod-errors screen (shot + records), Done, Singleplayer, Create New World, wait until in-world and ticking.
param([string]$Tag, [string]$Subset = '--all', [string]$Name = 'world')
$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers'
$O = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
$env:LOCK_WAIT = '3000'
$env:OUTDIR = "$H\logs\shots"; New-Item -ItemType Directory -Force $env:OUTDIR | Out-Null
$env:VERBOSE = '1'
$env:RECORDS_JSON = "$H\logs\B4-$Tag-world-records.json"
python "$H\tools\lock.py" take "$Tag-world"
if ($LASTEXITCODE -ne 0) { "lock not taken"; exit 1 }
try {
  if ($Subset -ne '--all') { $steps = @('wait:TitleScreen:300','sleep:5','shot:title','records','click:500,285','sleep:10','shot:select','wait:CreateWorldScreen:90','sleep:3','shot:create','click:340,647','sleep:15','shot:creating','waitnot:CreateWorldScreen:300','sleep:30','shot:world1','mark','sleep:60','shot:world2','tail:250','records') } else {
  $steps = @('wait:WebModErrorsScreen:480', 'sleep:10', 'shot:errors', 'records', 'click:740,641', 'sleep:8', 'shot:after-done',
             'wait:TitleScreen:90', 'sleep:5', 'shot:title', 'click:500,285', 'sleep:10', 'shot:select', 'wait:CreateWorldScreen:90',
             'sleep:3', 'shot:create', 'click:657,595', 'sleep:15', 'shot:creating', 'waitnot:CreateWorldScreen:300', 'sleep:30',
             'shot:world1', 'mark', 'sleep:60', 'shot:world2', 'tail:250', 'records') }
  $out = python "$H\tools\kiro-D-run.py" "$O\B4-$Tag.html" $Subset @steps 2>&1
  [IO.File]::WriteAllLines("$H\logs\B4-$Tag-$Name.log", [string[]]$out, (New-Object Text.UTF8Encoding $false))
  "log $H\logs\B4-$Tag-$Name.log"
  python 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\kiro-gui-check.py' "$env:OUTDIR\B4-$Tag-errors.png"
} finally {
  python "$H\tools\lock.py" release
  Start-Sleep -Seconds 120   # leave the lock free for 2 minutes (conductor rule)
}
