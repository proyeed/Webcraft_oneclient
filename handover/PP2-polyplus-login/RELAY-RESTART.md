# RLY1: MSA1 relay restarted with PP2's code (item it_f2414579)

2026-12-27, 3:58 PM PST.

- **Old process:** pid **29420**, command line `"C:\Users\JJ\AppData\Local\Python\bin\python.exe" "C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\MSA1-microsoft-login\relay\msa1relay.py"` (checked before stopping; no extra args). It was stopped with `Stop-Process -Id 29420`; afterwards it no longer existed.
- **New process:** pid **19624**, the same script with the same args (none, so the defaults are `--port 8766 --http-port 8767`). It was started with `Start-Process` (hidden, detached from this shell), working dir `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PP2-polyplus-login\relay-run`.
- **Listening:** `127.0.0.1:8766` and `127.0.0.1:8767` belong to pid 19624. M1's relay `127.0.0.1:8765` (pid 21764) and Chrome were not touched.
- **`GET http://127.0.0.1:8766/health`:**
  ```
  {"ok": true, "webrtc": false, "name": "MSA1 local relay", "auth": true, "forward": ["api.minecraftservices.com", "data-v2.polyfrost.org", "plus.polyfrost.org", "polyfrost.org", "sessionserver.mojang.com"]}
  ```
  It shows the 5 forward hosts.
- **Logs:**
  - relay log (tokens never logged): `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\PP2-polyplus-login\relay-run\msa1relay.log`
  - stdout: `...\PP2-polyplus-login\relay-run\relay-stdout.log`. Its first line is `15:58:27 MSA1 relay ws://127.0.0.1:8766/socket/ (flow wispcraft), forward http://127.0.0.1:8767/fwd and ws://127.0.0.1:8766/fwd/ws to [5 hosts]`.
  - stderr: `...\PP2-polyplus-login\relay-run\relay-stderr.log`. It holds one `opening handshake failed ... InvalidStatus: HTTP 200` traceback. That is the `websockets` library logging my plain `/health` GET, which the relay answers over HTTP on purpose. It is not an error.
- **Lifetime:** the relay runs until stopped. Kiro does not track it. To stop it: `Stop-Process -Id 19624`.
