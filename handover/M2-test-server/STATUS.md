# M2: local 26.3 test server and relay (up since 2026-12-27 08:23 PST)

Checked at 08:24:08 PST: both are listening, the server logged `Done (0.165s)! For help, type "help"` at 08:23:43, and the relay's `/health` answered `{"ok": true, "webrtc": false, "name": "M1 local relay"}`.

| What | Address | PID | Logs |
|---|---|---|---|
| Minecraft 26.3 server (offline mode, `white-list=false`, `difficulty=peaceful`, bound to 127.0.0.1 only) | `127.0.0.1:25599` (in Webcraft: Direct Connect `localhost:25599`) | 15436 (java.exe) | `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\server\server-console.log`, `...\server\server-stderr.log` |
| WebSocket relay `m1relay.py` (bridges only to 127.0.0.1:25599) | `ws://127.0.0.1:8765/socket/` (health: `http://127.0.0.1:8765/health`) | 39824 (python.exe) | `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\relay\relay.log`, `...\relay\relay-stdout.log`, `...\relay\relay-stderr.log` |

To join from Webcraft: add the relay `ws://127.0.0.1:8765/socket/` under Relays and select it, then Multiplayer > Direct Connect > `localhost:25599`. Any player name works (offline mode). Use host:port, not a `ws://` URL, as the server address.

Both were started detached with `Start-Process` (hidden windows, output to the log files above), so they keep running after the starting chat ends. Kiro does not track or stop them.

## Stop

```powershell
Stop-Process -Id 15436   # server (it saves the world on a normal stop; add -Force only if it hangs)
Stop-Process -Id 39824   # relay
```

If the PIDs have changed, find them with `Get-NetTCPConnection -State Listen -LocalPort 25599,8765 | Select LocalPort,OwningProcess`.

## Restart

```powershell
$s='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\server'
$r='C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\relay'
Start-Process -FilePath 'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot\bin\java.exe' -ArgumentList '-Xmx2G','-Xms512M','-jar','server-26.3.jar','nogui' -WorkingDirectory $s -RedirectStandardOutput "$s\server-console.log" -RedirectStandardError "$s\server-stderr.log" -WindowStyle Hidden -PassThru
Start-Process -FilePath (Get-Command python).Source -ArgumentList 'm1relay.py','--port','8765','--allow','25599','--log','relay.log' -WorkingDirectory $r -RedirectStandardOutput "$r\relay-stdout.log" -RedirectStandardError "$r\relay-stderr.log" -WindowStyle Hidden -PassThru
```

Move the old `server-console.log` aside first if you want to keep it, because the restart overwrites it. The server is ready when its log shows `Done (`. Settings are in `...\webcraft-M1\server\server.properties`.
