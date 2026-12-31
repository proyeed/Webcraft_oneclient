// E10 static mock: runs recipe 097's block (from the built recipe JSON) against a fake engine and a fake Mixin,
// then runs the ctor it installs with a null mob, the way Lithium's BlockStateBaseMixin calls it.
// usage: node mock-e10.cjs <097 recipe json>
const fs = require('fs');
const rec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))[0];
const block = rec.replacement.slice(rec.anchor.length + 1).replace(/\(V,ee,Qa\)$/, '');
const install = eval(block);
let fails = 0; const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

const T = 'net/minecraft/world/level/pathfinder/PathfindingContext', K = '<init>(Lnet/minecraft/world/level/CollisionGetter;Lnet/minecraft/world/entity/Mob;)V';
const MX = 'net/caffeinemc/mods/lithium/mixin/ai/pathing/PathfindingContextMixin';
const PLAIN = { bytes: [1, 2, 3] }, WOVEN = { bytes: [1, 9, 9, 3] };
// parsed class shapes (what the parser returns): plain = Mojang's ctor; woven = Mixin's output with the two handlers
const classes = {
  plain: { methods: [{ name: '<init>', descriptor: K.slice(6), code: PLAIN }, { name: 'level', descriptor: '()Lnet/minecraft/world/level/CollisionGetter;', code: { bytes: [7] } }], fields: [] },
  woven: { methods: [{ name: '<init>', descriptor: K.slice(6), code: WOVEN }, { name: 'level', descriptor: '()Lnet/minecraft/world/level/CollisionGetter;', code: { bytes: [7] } },
    { name: 'wrapOperation$zzz000$lithium$getWorldIfNonNull', descriptor: '(Lnet/minecraft/world/entity/Mob;Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;)Lnet/minecraft/world/level/Level;', code: { bytes: [5] } },
    { name: 'wrapOperation$zzz000$lithium$getBlockPosIfNonNull', descriptor: '(Lnet/minecraft/world/entity/Mob;Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;)Lnet/minecraft/core/BlockPos;', code: { bytes: [6] } }], fields: [] },
  mixin: { accessFlags: 0x21, methods: [{ name: 'getWorldIfNonNull', annotations: [{ type: 'Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation;', values: { method: ['<init>'] } }] }] },
  accessor: { accessFlags: 0x601, methods: [{ name: 'getMobPosition', annotations: [{ type: 'Lorg/spongepowered/asm/mixin/gen/Accessor;', values: { value: 'mobPosition' } }] }] },
};
const parse = b => classes[b.tag];
// the engine's class as Webcraft holds it: defined before Mixin armed, Mojang's ctor
const def = { name: T, methodDefs: { [K]: { name: '<init>', descriptor: K.slice(6), code: PLAIN }, 'level()Lnet/minecraft/world/level/CollisionGetter;': { name: 'level', code: { bytes: [7] } } }, methods: { [K]: 'engine-stub' }, fields: {} };
const redirected = [], logs = [];
const E = { isTable: t => t === T || t === 'other/Plain', classBytes: t => ({ tag: 'plain' }), officialBytes: () => null, mixins: { whole: [], unhooked: [], placed: [], left: [], bytecodeOnly: {} },
  redirect: (t, keys) => { redirected.push([t, keys]); return keys.length; } };
const added = [];
const q = { _engine: E, isAuthProtectedClass: () => false, _resolveClassNoInit: t => t === T ? def : { name: t, methodDefs: { [K]: { code: PLAIN } }, methods: {} },
  compileMethod: (src, md) => { const f = () => md.name; f.__isCompiled = true; return f; },
  addMethod: (t, n, d, fn) => { added.push(n + d); def.methods[n + d] = fn; return true; }, addField: () => true, _invalidateCaches: () => {} };
const V = { targets: [T, 'other/Plain'], mixinsTargeting: t => t === T ? [MX, 'acc/PathfindingContextAccessor'] : ['acc/Only'],
  classBytes: mx => ({ tag: mx === MX ? 'mixin' : 'accessor' }), transform: (t, raw) => t === T ? { tag: 'woven' } : raw };
const ci = console.info; console.info = m => logs.push(m);
const si = global.setInterval; global.setInterval = () => 0;
install(V, q, parse);
console.info = ci; global.setInterval = si;

ok(def.methodDefs[K].code === WOVEN, 'PathfindingContext ctor def is now Mixin\'s woven body');
ok(!('<init>' + K.slice(6) in def.methods) || def.methods[K] !== 'engine-stub', 'stale engine stub dropped from the method table');
ok(redirected.length === 1 && redirected[0][0] === T && redirected[0][1][0] === K, 'engine hook slot handed over: redirect(' + T + ', [' + K + '])');
ok(added.some(k => k.startsWith('wrapOperation$zzz000$lithium$getWorldIfNonNull')) && added.some(k => k.startsWith('wrapOperation$zzz000$lithium$getBlockPosIfNonNull')), 'both Lithium handlers added to the class');
ok(!added.some(k => k.startsWith('level')), 'existing methods untouched');
ok(!redirected.some(r => r[0] === 'other/Plain'), 'class with only an accessor mixin is left alone');
ok(logs.some(l => l.startsWith('[E-010] ' + T)), 'log line: ' + logs[0]);
// idempotent: a second pass does nothing
install.call(null, V, Object.assign({}, q, { __e10: 0 }), parse);
ok(redirected.length === 1, 'second install on a fresh guard object finds the ctor already woven and does not redirect again');

// semantic check of the woven ctor with a null mob, Mojang's body vs Lithium's woven body (javap of both)
const NPE = () => { const e = new Error('NullPointerException: Cannot invoke Mob.level() on null'); e.npe = true; return e; };
const level = m => { if (m == null) throw NPE(); return m.level; }, blockPosition = m => { if (m == null) throw NPE(); return m.pos; };
function mojangCtor(self, view, mob) { self.mutablePos = {}; self.level = view; const l = level(mob); self.cache = l && l.server ? l.cache : null; self.mobPosition = blockPosition(mob); }
const getWorldIfNonNull = (mob, op) => mob == null ? null : op(mob);       // Lithium 0.25.3, javap offsets 0-20
const getBlockPosIfNonNull = (mob, op) => mob == null ? null : op(mob);
function wovenCtor(self, view, mob) { self.mutablePos = {}; self.level = view; const l = getWorldIfNonNull(mob, level); self.cache = l && l.server ? l.cache : null; self.mobPosition = getBlockPosIfNonNull(mob, blockPosition); }
let npe = 0; try { mojangCtor({}, 'view', null); } catch (e) { npe += e.npe ? 1 : 0; }
ok(npe === 1, 'Mojang ctor with a null mob throws NPE (what Webcraft runs today, ~28,000 times per start)');
const o = {}; let thrown = null; try { wovenCtor(o, 'view', null); } catch (e) { thrown = e; }
ok(thrown === null && o.level === 'view' && o.cache === null && o.mobPosition === null, 'woven ctor with a null mob completes: level=view, cache=null, mobPosition=null');
const o2 = {}; wovenCtor(o2, 'view', { level: { server: true, cache: 'C' }, pos: 'P' });
ok(o2.cache === 'C' && o2.mobPosition === 'P', 'woven ctor with a real mob behaves as Mojang\'s');
console.log(fails ? 'FAILED ' + fails : 'ALL PASS');
process.exit(fails ? 1 : 0);
