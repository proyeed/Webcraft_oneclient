// Offline checks for recipe 295 (and held 296). Usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_s13.js [translator.js]
// Without an argument the code comes from the recipe files; with a built translator, from that file (proves the built text).
const fs = require('fs'), vm = require('vm'), path = require('path');
const H = path.join(__dirname, '..');
const r295 = JSON.parse(fs.readFileSync(path.join(H, 'recipes', '295-S13-main-thread-wait-log.json'), 'utf8'));
const r296 = JSON.parse(fs.readFileSync(path.join(H, 'recipes-hold', '296-S13-min-priority-threads-yield.json'), 'utf8'));
let helpers = r295[0].replacement, acc = r295[1].replacement, prio = r296[0].replacement;
if (process.argv[2]) {
  const s = fs.readFileSync(process.argv[2], 'utf8');
  const i = s.indexOf('function __s13mk(){'), j = s.indexOf('}}}', s.indexOf('function Ol(e){', i)) + 3;
  if (i < 0) { console.log('FAIL: __s13mk not in', process.argv[2]); process.exit(1); }
  helpers = s.slice(i, j);
  const a = s.indexOf('s+=Sa(this,h,f,l),d++,this.__s13w'); acc = s.slice(a, s.indexOf('+.01,', a) + 5);
  const p = s.indexOf('this.__s13w&&(q=((q,G)=>'); if (p >= 0) prio = s.slice(p, s.indexOf('q.sort((x,y)=>x._bgUse-y._bgUse);', p) + 33);
  console.log('using built text', helpers.length, acc.length, p >= 0 ? 'with 296' : 'without 296');
}
let fails = 0, passes = 0; const ok = (c, m) => { c ? passes++ : (fails++, console.log('FAIL', m)); };
let now = 0, logs = [], timers = [];
const fibers = [];
const U = { _bgActiveFiber: null, _bgSteppingFromMain: false, hasBackgroundWork: () => true,
  stepBackgroundThreads(e) { // stand-in for the real loop: the same q, the same acc and prio text
    let q = fibers.filter(h => h.state === 'RUNNABLE'), s = 0, d = 0;
    eval(prio.replace(/q\.sort\(.*$/, '')); q.sort((x, y) => x._bgUse - y._bgUse);
    for (const h of q) { if (now >= this.__deadline) break; const g0 = Sn(); const f = 0, l = 0; const Sa = () => { now += h.cost; h.ran += h.cost; return 1; };
      eval(acc.replace(/,$/, '')); }
    return s; } };
function Sn() { return now; }
const ctx = { U, performance: { now: () => now }, console: { info: m => logs.push(m) }, setTimeout: f => timers.push(f), Map, Array, String, Math, globalThis: null,
  tu: () => [{ _className: 'java.util.concurrent.CompletableFuture', _methodName: 'join' }, { _className: 'java.util.concurrent.CompletableFuture', _methodName: 'join' }, { _className: 'org.polyfrost.polyplus.client.lobby.LobbyPacks', _methodName: 'load' }, { _className: 'net.minecraft.client.Minecraft', _methodName: 'runTick' }] };
ctx.globalThis = ctx; vm.createContext(ctx);
vm.runInContext(helpers, ctx); vm.runInContext('__s13mk()', ctx); globalThis.__s13 = ctx.__s13; // the stand-in loop evals in this realm
// fibers: a normal worker (5 ms per step), a priority-1 preloader (5 ms per step)
const mk = (name, pri, cost) => ({ name, state: 'RUNNABLE', cost, ran: 0, _bgUse: 0, threadObj: { _name: name, _priority: pri } });
fibers.push(mk('DefaultDispatcher-worker-1', 5, 5), mk('OneConfig Class Preloader', 1, 5));
// 1. without 296: a 3 s main wait made of 5 ms Ol calls with 1 ms of main work between them
const saved = prio; prio = '';
U.stepBackgroundThreads = U.stepBackgroundThreads.bind(U);
function waitFor(ms) { const end = now + ms; while (now < end) { U.__deadline = now + 5; vm.runInContext('Ol(5)', ctx); now += 1; } }
waitFor(3000); timers.splice(0).forEach(f => f());
ok(logs.length === 1 && /^\[S13\] main thread waited 3\.0 s from 0\.0 s \(\d+ wait steps, 2\.\d s of it running background threads\); main thread is waiting in: java\.util\.concurrent\.CompletableFuture\.join < org\.polyfrost\.polyplus\.client\.lobby\.LobbyPacks\.load < net\.minecraft\.client\.Minecraft\.runTick; background threads that ran: (DefaultDispatcher-worker-1 1\.\d s, OneConfig Class Preloader \(priority 1\) 1\.\d s|OneConfig Class Preloader \(priority 1\) 1\.\d s, DefaultDispatcher-worker-1 1\.\d s)$/.test(logs[0]), 'wait line: ' + logs[0]);
// 2. short waits (under 1 s) print nothing; a gap over 50 ms splits episodes
now += 1000; waitFor(600); now += 100; waitFor(600); timers.splice(0).forEach(f => f());
ok(logs.length === 1, 'short waits silent: ' + logs.slice(1).join(' | '));
// 3. U flags restored, exceptions in stepping still restore them
ok(U._bgSteppingFromMain === false && U.__s13w === 0, 'flags restored');
const st = U.stepBackgroundThreads; U.stepBackgroundThreads = () => { throw new Error('x'); };
try { vm.runInContext('Ol(5)', ctx); } catch (e) { }
ok(U._bgSteppingFromMain === false && U.__s13w === 0, 'flags restored after a throw'); U.stepBackgroundThreads = st;
// 4. with 296: the priority-1 fiber gets one step per 20 ms of main-thread waiting (about a quarter) while a normal one is runnable, and all of it when alone
prio = saved; fibers.forEach(h => h.ran = 0); now += 1000; logs.length = 0;
waitFor(3000); timers.splice(0).forEach(f => f());
const w = fibers[0].ran, p = fibers[1].ran;
ok(p > 300 && p < 900 && w > 1500, `296 share: worker ${w} ms, priority-1 ${p} ms`);
ok(/priority-1 threads held back \d+ time\(s\)/.test(logs[0] || ''), '296 held count in line: ' + logs[0]);
fibers[0].state = 'WAITING'; fibers[1].ran = 0; now += 1000; waitFor(1000); timers.splice(0).forEach(f => f());
ok(fibers[1].ran > 700, 'priority-1 runs fully when nothing else is runnable: ' + fibers[1].ran);
// 5. not a main-thread wait (timer/idle stepping): no reordering, no accounting
fibers[0].state = 'RUNNABLE'; fibers.forEach(h => h.ran = 0); U.__s13w = 0; U.__deadline = now + 1000;
U.stepBackgroundThreads(4); ok(fibers[1].ran > 0, 'outside main waits both fibers run as before');
console.log(fails ? `FAILED ${fails} (passed ${passes})` : `ALL PASS (${passes} checks)`);
process.exitCode = fails ? 1 : 0;
