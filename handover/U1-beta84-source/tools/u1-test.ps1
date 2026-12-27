# U1 full-pack test: 140 jars + A2's stand-in jar, open the build, wait for the mod-errors screen, records, Done, title.
# usage: powershell -File u1-test.ps1 <html> <name> [-NoStandin]
param([string]$Html, [string]$Name, [switch]$NoStandin)
$W = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1'
New-Item -ItemType Directory -Force "$W\logs\shots" | Out-Null
$env:OUTDIR = "$W\logs\shots"; $env:SHOT_PREFIX = $Name; $env:RECORDS_JSON = "$W\logs\$Name-records.json"; $env:VERBOSE = '1'
$prof = "$W\profiles\$Name"; Remove-Item $prof -Recurse -Force -ea 0
$seed = @('seed')
if (-not $NoStandin) { $seed += "putfile:/config/mods/webcraft-awt-standins.jar=$W\in\webcraft-awt-standins.jar" }
python "$W\ulock.py" $Name 7 python "$W\U1-run.py" - --noseed --profile $prof @seed "goto:$Html" 'wait:WebModErrorsScreen:600' 'sleep:10' 'shot:errors' 'records' 'click:858,641' 'sleep:2' 'click:740,641' 'wait:TitleScreen:180' 'sleep:8' 'shot:title' 'tail:5' *> "$W\logs\$Name.log"
python "$W\kiro-gui-check.py" "$W\logs\shots\$Name-errors.png" *>> "$W\logs\$Name.log"
Get-Content "$W\logs\$Name.log" | Select-String -Pattern '^(LOCK|opened|seeded|wait|RECORDS|MODS WITH|  ERROR|SHOT|RESULT|RC|PEAK|GUI|buttons)|gui' | ForEach-Object { $_.Line.Substring(0, [Math]::Min(400, $_.Line.Length)) }
