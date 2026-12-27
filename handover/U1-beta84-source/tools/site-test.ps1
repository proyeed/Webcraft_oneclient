# U1: serve the from-source staged site and boot it with 0 mods in headless Chrome (title screen check). Also the released stock HTML for comparison.
$W = 'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-U1'
$SRC = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src'
New-Item -ItemType Directory -Force "$W\logs\shots" | Out-Null
$env:OUTDIR = "$W\logs\shots"
$srv = Start-Process python -ArgumentList "$SRC\scripts\serve_minecraft_web.py", '--web', "$SRC\site", '--port', '8262' -WorkingDirectory $SRC -PassThru -NoNewWindow -RedirectStandardOutput "$W\logs\serve.out" -RedirectStandardError "$W\logs\serve.err"
Start-Sleep 5
try {
  $env:SHOT_PREFIX = 'U1-src-site'
  python "$W\U1-run-http.py" - --noseed 'url:http://127.0.0.1:8262/' 'wait:TitleScreen:300' 'sleep:8' 'shot:title' *> "$W\logs\U1-src-site.log"
} finally { Stop-Process -Id $srv.Id -Force -ea 0 }
$env:SHOT_PREFIX = 'U1-stock-ota'
python "$W\U1-run.py" C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\U1-stock-b84-ota.html --noseed 'wait:TitleScreen:300' 'sleep:8' 'shot:title' *> "$W\logs\U1-stock-ota.log"
foreach ($n in 'U1-src-site', 'U1-stock-ota') { "== $n"; Get-Content "$W\logs\$n.log" | Select-String '^(opened|wait|SHOT|RESULT|PAGEERROR|RENDERER)' | ForEach-Object { $_.Line } }
