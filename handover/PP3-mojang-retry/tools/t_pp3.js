// t_pp3: offline test of recipe 385's override, cut from the BUILT translator (between the Services Xa registrations).
// Usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_pp3.js <built js_translator.js>
const fs = require("fs");
const tr = fs.readFileSync(process.argv[2], "utf8");
const a = tr.indexOf("(function(e){var pp3S=e.__pp3SessionService;"), b = tr.indexOf(');Xa("com/mojang/blaze3d/platform/TextureUtil"', a);
if (a < 0 || b < 0) { console.log("FAIL: 385 code not found in built translator"); process.exit(1); }
const src = tr.slice(a + 1, b);  // the override function itself (385's leading '(' is the call paren)
let pass = 0, fail = 0;
const ok = (name, c, info) => { c ? pass++ : fail++; console.log((c ? "ok   " : "FAIL ") + name + (c ? "" : " " + JSON.stringify(info))); };
const logs = [];
const con = { info: (m) => logs.push(m), warn: (m) => logs.push(m) };
function mkRt() {
  const nc = new Map();
  return { nativeClasses: nc, registerNativeClass(n, d) { nc.set(n, d); }, _bgActiveFiber: null, _bgNativeDepth: 0,
    makeException(cls, msg) { return { __cls: cls, msg }; }, asJsString: (s) => String(s), invokeVirtual: (u) => String(u.s),
    notified: [], _bgNotifyObject(r) { this.notified.push(r); }, _bgYieldWait(r, ms) { return { yield: ms }; } };
}
function run(vault, rt) {
  const f = new Function("globalThis", "console", "return " + src)({ __webcraftAuthVault: vault }, con);
  const svc = f(rt);
  const join = rt.nativeClasses.get("webcraft/pp3/ModSessionService").methods.joinServer;
  return { svc, join };
}
const tryJ = (join, svc, args) => { try { return { ret: join.apply(svc, args) }; } catch (e) { return { thrown: e }; } };
const U = { s: "0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0" };
(async () => {
  // offline
  let rt = mkRt(); let { svc, join } = run({ getPublicProfile: () => ({ linked: false }) }, rt);
  ok("registers SessionService + MinecraftSessionService + impl in the calling runtime", rt.nativeClasses.has("com/mojang/authlib/minecraft/SessionService") && rt.nativeClasses.has("com/mojang/authlib/minecraft/MinecraftSessionService") && svc.__cls === "webcraft/pp3/ModSessionService");
  ok("interfaces are fallbackOnly (engine classes win if present)", rt.nativeClasses.get("com/mojang/authlib/minecraft/SessionService").fallbackOnly === true);
  ok("only joinServer/hasJoinedServer/fetchProfile exposed", JSON.stringify(Object.keys(rt.nativeClasses.get("webcraft/pp3/ModSessionService").methods).map(k => k.split("(")[0]).filter((v, i, s) => s.indexOf(v) === i).sort()) === '["fetchProfile","hasJoinedServer","joinServer"]');
  ok("joinServer marked __waits", join.__waits === true);
  let r = tryJ(join, svc, [U, "webcraft-protected-session", "abc"]);
  ok("offline -> InvalidCredentialsException from the calling runtime", r.thrown && r.thrown.__cls === "com/mojang/authlib/exceptions/InvalidCredentialsException", r);
  ok("hasJoinedServer/fetchProfile -> null", rt.nativeClasses.get("webcraft/pp3/ModSessionService").methods.hasJoinedServer() === null && rt.nativeClasses.get("webcraft/pp3/ModSessionService").methods.fetchProfile() === null);
  ok("second sessionService() call returns the same object", new Function("globalThis", "console", "return " + src)({}, con)(rt) === svc);
  // linked, main thread
  rt = mkRt(); ({ svc, join } = run({ getPublicProfile: () => ({ linked: true }), joinServerRaw: () => Promise.resolve({ ok: true }) }, rt));
  r = tryJ(join, svc, [U, "tok", "abc"]);
  ok("linked on main thread -> AuthenticationUnavailableException, no wait", r.thrown && /AuthenticationUnavailable/.test(r.thrown.__cls), r);
  // linked, background fiber, join ok
  let seen = null;
  rt = mkRt(); rt._bgActiveFiber = {}; ({ svc, join } = run({ getPublicProfile: () => ({ linked: true }), joinServerRaw: (sid, uuid) => { seen = { sid, uuid }; return Promise.resolve({ ok: true, status: 204, transport: "relay" }); } }, rt));
  r = tryJ(join, svc, [U, "SECRET-TOKEN", "AbCdEfGhIjKlMnOpQrStUvWxYzAbCdEf"]);
  ok("first call parks the fiber (retryInvoke + yield 1 s)", r.thrown && r.thrown.yield === 1000 && rt._bgActiveFiber._retryInvoke === true, r);
  ok("vault gets serverId and UUID, never the token", seen && seen.sid === "AbCdEfGhIjKlMnOpQrStUvWxYzAbCdEf" && seen.uuid === U.s && JSON.stringify(seen).indexOf("SECRET") < 0, seen);
  await new Promise(s => setTimeout(s, 5));
  ok("vault answer notifies the parked record", rt.notified.length === 1);
  r = tryJ(join, svc, [U, "SECRET-TOKEN", "AbCdEfGhIjKlMnOpQrStUvWxYzAbCdEf"]);
  ok("retried invoke returns (joined)", !r.thrown && r.ret === undefined, r);
  // linked, Mojang 403
  rt = mkRt(); rt._bgActiveFiber = {}; ({ svc, join } = run({ getPublicProfile: () => ({ linked: true }), joinServerRaw: () => Promise.resolve({ ok: false, status: 403, error: "join_failed" }) }, rt));
  tryJ(join, svc, [U, "t", "abc"]); await new Promise(s => setTimeout(s, 5)); r = tryJ(join, svc, [U, "t", "abc"]);
  ok("Mojang 403 -> InvalidCredentialsException", r.thrown && /InvalidCredentials/.test(r.thrown.__cls), r);
  // rate limit / other
  rt = mkRt(); rt._bgActiveFiber = {}; ({ svc, join } = run({ getPublicProfile: () => ({ linked: true }), joinServerRaw: () => Promise.resolve({ ok: false, status: 429, error: "joinServer rate limit exceeded" }) }, rt));
  tryJ(join, svc, [U, "t", "abc"]); await new Promise(s => setTimeout(s, 5)); r = tryJ(join, svc, [U, "t", "abc"]);
  ok("vault 429 -> AuthenticationUnavailableException", r.thrown && /AuthenticationUnavailable/.test(r.thrown.__cls), r);
  ok("no token in any log line", logs.every(l => l.indexOf("SECRET") < 0 && l.indexOf("webcraft-protected-session") < 0), logs);
  console.log(fail ? "FAILED " + fail : "ALL PASS " + pass + "/" + pass);
  process.exit(fail ? 1 : 0);
})();
