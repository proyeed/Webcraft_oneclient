// S29 diagnosis: run N docs on a background thread with a mkdbg.py translator and print every refusal __s3Chk
// recorded (deduplicated), so the first blocking call of each hot Lucene method is visible.
// usage: KiroCrew.exe tools/why.js <dbg-translator.js> [maxDocs] [filter]
'use strict';
const fs = require('fs'), path = require('path');
const S = path.join(__dirname, '..'), S26 = path.join(S, '..', 'S26-b93-lucene-bg-compiled'), S28 = path.join(S, '..', 'S28-b93-tokenizer-bound');
globalThis.__s3why = []; globalThis.__s29dbg = [];
const T = require(path.resolve(process.argv[2])); const B = require(path.join(S, 'src', 'b31L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar']) T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S26, 'scratch', j))), { runtime: rt });
const PJ = process.env.S29_PROBE || path.join(S28, 'scratch', 's28probe.jar'), PC = process.env.S29_PCLS || 'S28Probe';
T.loadJar('probe.jar', new Uint8Array(fs.readFileSync(PJ)), { runtime: rt });
let docs = fs.readFileSync(path.join(S26, 'scratch', 'docs.txt'), 'utf8').split(/\r?\n/).filter(Boolean).slice(0, +(process.argv[3] || 20));
const arr = docs.slice(); arr.__cls = '[Ljava/lang/String;';
rt.putStatic(PC, 'IN', '[Ljava/lang/String;', arr); rt.putStatic(PC, 'MODE', 'I', 0); rt.invokeStatic(PC, 'startBg', '()V', []);
for (let k = 0; k < 200000 && rt.getStatic(PC, 'OUT', 'Ljava/lang/String;') == null; k++) { if (!rt.hasBackgroundWork()) rt._bgVirtualNowMs = (rt._bgVirtualNowMs || 0) + 5; rt.stepBackgroundThreads(50); }
console.log('out bytes', String(rt.getStatic(PC, 'OUT', 'Ljava/lang/String;')).length);
const flt = process.argv[4] || '';
const seen = new Map; for (const w of globalThis.__s3why) { const k = JSON.stringify(w); seen.set(k, (seen.get(k) || 0) + 1); }
for (const [k, n] of seen) if (!flt || k.indexOf(flt) >= 0) console.log(n, k);

const s9 = new Map; for (const w of globalThis.__s29dbg) { const k = JSON.stringify(w); s9.set(k, (s9.get(k) || 0) + 1); }
for (const [k, n] of s9) console.log('S29', n, k);
