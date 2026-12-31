const KEY = "px1-local-test-key-0123456789abcdef";
const ws = new WebSocket("ws://127.0.0.1:8791/socket/?token=" + KEY, "socket-v1"); ws.binaryType = "arraybuffer";
ws.onopen = () => { console.log("open"); ws.send(new Uint8Array([1, 7, 0, 0, 0, 1, 0xdd, 0x63, 65,66])); };
ws.onmessage = e => console.log("msg", typeof e.data, e.data instanceof ArrayBuffer ? new Uint8Array(e.data).join() : e.data);
ws.onclose = e => console.log("close", e.code, e.reason); ws.onerror = e => console.log("err", e.message);
setTimeout(() => process.exit(0), 3000);
