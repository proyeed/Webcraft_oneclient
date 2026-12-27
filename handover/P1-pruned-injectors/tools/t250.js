// P1 offline test of recipe 250: runs the replaced expression cut from each dry-applied translator (work\t250\*.expr.js)
// with records shaped like pruneCompatMixinBytes' injRecords (`_`), prunedNames (`d`) and mxName (`r`).
const fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..', 'work', 't250');
const INJ = 'Lorg/spongepowered/asm/mixin/injection/Inject;', WO = 'Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation;',
  WWC = 'Lcom/llamalad7/mixinextras/injector/v2/WrapWithCondition;', MA = 'Lorg/spongepowered/asm/mixin/injection/ModifyArg;',
  MEV = 'Lcom/llamalad7/mixinextras/injector/ModifyExpressionValue;', TH = 'Lcom/bawnorton/mixinsquared/TargetHandler;';
const rec = (name, t, method, keep, th) => ({ md: { name, descriptor: '()V', annotations: [].concat(th ? [{ type: TH, values: { mixin: th[0], name: th[1] } }] : [], [{ type: t, values: { method } }]) }, t, keep: !!keep });
const cases = [
  { mx: 'org/polyfrost/polyplus/mixin/client/MixinConnectScreen', recs: [rec('polyplus$blockWhileConnecting', INJ, ['webcraft$notInBrowser']), rec('polyplus$keepLobbyScene', WWC, ['webcraft$notInBrowser']), rec('polyplus$trackConnectAttempt', INJ, ['webcraft$notInBrowser'])],
    want: [/^\[mods\] P1: 3 injector\(s\) of compat mixin org\/polyfrost\/polyplus\/mixin\/client\/MixinConnectScreen left to Webcraft's engine hook .*: polyplus\$blockWhileConnecting, polyplus\$keepLobbyScene, polyplus\$trackConnectAttempt$/] },
  { mx: 'com/ishland/c2me/base/mixin/client/taskredir/MixinChunkRenderingDataPreparer', recs: [rec('redirectExecutor', MA, 'webcraft$fullUpdateDispatch(Lnet/minecraft/client/renderer/state/level/CameraRenderState;)V')],
    want: [/^\[mods\] P1: 1 injector\(s\) .*: redirectExecutor$/] },
  { mx: 'org/polyfrost/polydium/mixin/client/perf/iris/MixinGlCommandEncoder', recs: [rec('polydium$readCustomPass', INJ, ['@MixinSquared:Handler'], false, ['net.irisshaders.iris.mixin.MixinGlCommandEncoder', 'iris$bypassSetup']), rec('polydium$resetDrawBuffers', INJ, ['createRenderPass'], true), rec('polydium$drawBuffersOncePerPass', WO, ['@MixinSquared:Handler'], false, ['net.irisshaders.iris.mixin.MixinGlCommandEncoder', 'iris$skipShadowDrawBuffers'])],
    want: [/^\[mods\] P1: 2 MixinSquared hook\(s\) .*: polydium\$readCustomPass -> net\.irisshaders\.iris\.mixin\.MixinGlCommandEncoder\.iris\$bypassSetup, polydium\$drawBuffersOncePerPass -> net\.irisshaders\.iris\.mixin\.MixinGlCommandEncoder\.iris\$skipShadowDrawBuffers$/] },
  { mx: 'x/Mixed', recs: [rec('realGap', MEV, ['render']), rec('viaEngine', INJ, ['webcraft$notInBrowser']), rec('kept', INJ, ['tick'], true)],
    want: [/^\[mods\] Pruned 1 incompatible 26\.3 injector\(s\) from compat mixin x\/Mixed: realGap$/, /^\[mods\] P1: 1 injector\(s\) .*: viaEngine$/] },
  { mx: 'x/NoRecord', recs: [], d: ['orphan'], want: [/^\[mods\] Pruned 1 incompatible 26\.3 injector\(s\) from compat mixin x\/NoRecord: orphan$/] },
  { mx: 'x/HalfEngine', recs: [rec('two', INJ, ['webcraft$notInBrowser', 'render'])], want: [/^\[mods\] Pruned 1 incompatible .*: two$/] },
];
let fail = 0;
for (const f of fs.readdirSync(dir).filter(n => n.endsWith('.expr.js'))) {
  const expr = fs.readFileSync(path.join(dir, f), 'utf8');
  for (const c of cases) {
    const out = [], console = { info: m => out.push(m) };
    const d = c.d || c.recs.filter(x => !x.keep).map(x => x.md.name), r = c.mx, _ = c.recs;
    eval(expr);
    const ok = out.length === c.want.length && c.want.every((w, i) => w.test(out[i]));
    if (!ok) fail++;
    console.info = null;
    process.stdout.write((ok ? 'PASS ' : 'FAIL ') + f + ' ' + c.mx + '\n' + out.map(s => '   ' + s).join('\n') + '\n');
  }
}
process.stdout.write(fail ? 'FAILED ' + fail + '\n' : 'ALL PASS\n');
process.exit(fail ? 1 : 0);
