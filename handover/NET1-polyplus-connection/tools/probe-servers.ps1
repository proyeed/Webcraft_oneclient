# NET1: what PolyPlus's servers answer a browser page (Origin: null = a file:// page like the Webcraft preview).
# No credentials are sent. Output: work\server-evidence.txt
$N = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET1-polyplus-connection'
$out = "$N\work\server-evidence.txt"
"NET1 server probe $(Get-Date -Format o) from this PC (curl.exe, no credentials)" | Set-Content $out
function Probe($label, [string[]]$curlArgs) {
  "`n=== $label`n> curl.exe $($curlArgs -join ' ')" | Add-Content $out
  $r = & curl.exe -s -D - -o "$N\work\probe-body.tmp" --max-time 20 @curlArgs 2>&1
  ($r | Select-String -Pattern '^HTTP/|^access-control|^vary|^content-type|^sec-websocket' | ForEach-Object { "  " + $_.Line.Trim() }) | Add-Content $out
  $b = Get-Content "$N\work\probe-body.tmp" -Raw -ErrorAction SilentlyContinue
  if ($b) { "  body: " + $b.Substring(0, [Math]::Min(120, $b.Length)).Replace("`n", ' ') | Add-Content $out }
}
foreach ($o in 'null', 'https://polyfrost.org') {
  Probe "ToS document GET, Origin: $o" @('-H', "Origin: $o", '-r', '0-99', 'https://data-v2.polyfrost.org/oneclient/tos.json')
  Probe "bad-mods GET, Origin: $o" @('-H', "Origin: $o", '-r', '0-99', 'https://data-v2.polyfrost.org/oneclient/bad-mods.json')
  Probe "PolyPlus API preflight OPTIONS /account/login, Origin: $o" @('-X', 'OPTIONS', '-H', "Origin: $o", '-H', 'Access-Control-Request-Method: POST', '-H', 'Access-Control-Request-Headers: authorization,content-type', 'https://plus.polyfrost.org/account/login')
  Probe "PolyPlus API POST /account/login (no credentials), Origin: $o" @('-X', 'POST', '-H', "Origin: $o", '-H', 'Content-Type: application/json', '-d', '{}', 'https://plus.polyfrost.org/account/login?username=NET1probe')
}
Probe "PolyPlus WebSocket upgrade without Authorization (what a browser WebSocket sends)" @('--http1.1', '-H', 'Origin: null', '-H', 'Connection: Upgrade', '-H', 'Upgrade: websocket', '-H', 'Sec-WebSocket-Version: 13', '-H', 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==', 'https://plus.polyfrost.org/websocket')
Probe "PolyPlus WebSocket upgrade, token as query and subprotocol (the only places a browser WebSocket can put it)" @('--http1.1', '-H', 'Connection: Upgrade', '-H', 'Upgrade: websocket', '-H', 'Sec-WebSocket-Version: 13', '-H', 'Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==', '-H', 'Sec-WebSocket-Protocol: Bearer.x', 'https://plus.polyfrost.org/websocket?token=x&access_token=x')
foreach ($u in 'https://status.polyfrost.org/index.json', 'https://raw.githubusercontent.com/Polyfrost/DataStorageV2/main/data/oneclient/MODPACK_CHANGELOG.md', 'https://cdn.modrinth.com/data/abtyNK6x/versions/VNOEJAJZ/Alt%20Chaos%20Cubed%20Panorama%201.1%20Shader.zip', 'https://polyfrost.org/rss.xml', 'https://api.modrinth.com/v2/project/polyplus') {
  Probe "other PolyPlus GET $u, Origin: null" @('-H', 'Origin: null', '-r', '0-99', $u)
}
Remove-Item "$N\work\probe-body.tmp" -ErrorAction SilentlyContinue
Get-Content $out
