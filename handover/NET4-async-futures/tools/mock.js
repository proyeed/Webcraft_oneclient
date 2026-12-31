// NET4 copy of NET3's slow mock (adds /slowN and /404x paths)
// NET3 slow mock HTTP server, in its own process so a blocking sync request in the harness cannot stall it.
// Prints "PORT <n>" on stdout once listening.
'use strict';
const http = require('http');
const BIN = Buffer.from(Array.from({ length: 3000 }, (_, i) => (i * 37 + 11) & 255));
const srv = http.createServer((q, r) => {
  const u = q.url.replace(/^\/slow\d+$/, '/slow').replace(/^\/404\w+$/, '/404');
  if (u === '/slow') setTimeout(() => { r.writeHead(200, 'OK', { 'Content-Type': 'application/octet-stream', ETag: '"e1"', 'X-Mod': 'yes' }); r.end(BIN); }, 1200);
  else if (u === '/404') setTimeout(() => { r.writeHead(404, 'Not Found', { 'Content-Type': 'text/plain' }); r.end('nope'); }, 300);
  else if (u === '/500') setTimeout(() => { r.writeHead(500, 'Server Error', { 'Content-Type': 'text/plain' }); r.end('boom body'); }, 300);
  else if (u === '/slowhead') setTimeout(() => { r.writeHead(200, { 'Content-Type': 'text/plain' }); r.end('late'); }, 2500);
  else if (u === '/trickle') { r.writeHead(200, { 'Content-Type': 'application/octet-stream' }); let n = 0; const t = setInterval(() => { r.write(BIN.subarray(n * 500, n * 500 + 500)); if (++n === 6) { clearInterval(t); r.end(); } }, 400); }
  else { r.writeHead(400); r.end(); }
});
srv.listen(0, '127.0.0.1', () => process.stdout.write('PORT ' + srv.address().port + '\n'));
process.stdin.on('end', () => process.exit(0)); process.stdin.resume();
