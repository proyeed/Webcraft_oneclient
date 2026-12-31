$out = "$PSScriptRoot\..\work\probe-headers.txt"
"probe run $(Get-Date -Format o) from this PC with curl.exe (no browser, no credentials)" | Set-Content $out
function P($label, [string[]]$a){ Add-Content $out "`n===== $label`n> curl $($a -join ' ')"; $r = & curl.exe -sS -m 20 -o NUL -D - @a 2>&1 | Out-String; Add-Content $out $r }
$gets = 'https://data-v2.polyfrost.org/oneclient/tos.json','https://data-v2.polyfrost.org/oneclient/bad-mods.json','https://data-v2.polyfrost.org/oneclient/servers.json','https://data-v2.polyfrost.org/oneconfig/third-party-mod-categories.json','https://plus.polyfrost.org/cosmetics','https://polyfrost.org/rss.xml','https://status.polyfrost.org/index.json','https://raw.githubusercontent.com/Polyfrost/OneConfig/v1/sounds/ambient/lullaby.ogg','https://api.modrinth.com/v2/project/oneclient-modpack'
foreach($u in $gets){ P "GET Origin:null $u" @('-H','Origin: null',$u) }
foreach($u in 'https://data-v2.polyfrost.org/oneclient/tos.json','https://plus.polyfrost.org/cosmetics','https://plus.polyfrost.org/account/login'){ P "OPTIONS preflight Origin:null $u" @('-X','OPTIONS','-H','Origin: null','-H','Access-Control-Request-Method: POST','-H','Access-Control-Request-Headers: authorization,content-type',$u) }
P "OPTIONS preflight Origin:https://polyfrost.org plus/account/login" @('-X','OPTIONS','-H','Origin: https://polyfrost.org','-H','Access-Control-Request-Method: POST','-H','Access-Control-Request-Headers: authorization,content-type','https://plus.polyfrost.org/account/login')
P "GET Origin:https://polyfrost.org tos.json" @('-H','Origin: https://polyfrost.org','https://data-v2.polyfrost.org/oneclient/tos.json')
$ws=@('-H','Connection: Upgrade','-H','Upgrade: websocket','-H','Sec-WebSocket-Version: 13','-H','Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==','-H','Origin: null','--http1.1')
P "WS handshake, no auth" ($ws+@('https://plus.polyfrost.org/websocket'))
P "WS handshake, Authorization: Bearer invalid" ($ws+@('-H','Authorization: Bearer invalid-token-net2','https://plus.polyfrost.org/websocket'))
P "WS handshake, Authorization: Basic (what a browser sends for wss://user:pass@ URL)" ($ws+@('-u','x:invalid-token-net2','https://plus.polyfrost.org/websocket'))
P "WS handshake, ?token=" ($ws+@('https://plus.polyfrost.org/websocket?token=invalid-token-net2'))
P "WS handshake, Sec-WebSocket-Protocol bearer" ($ws+@('-H','Sec-WebSocket-Protocol: Bearer, invalid-token-net2','https://plus.polyfrost.org/websocket'))
P "WS handshake, Cookie" ($ws+@('-H','Cookie: token=invalid-token-net2; Authorization=Bearer%20invalid','https://plus.polyfrost.org/websocket'))
