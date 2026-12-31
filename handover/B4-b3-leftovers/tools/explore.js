() => JSON.stringify({ explore: JSON.parse((() => {
  // B4 evidence helper: what the page exposes of the mod engine and its JVM runtime (names only).
  const site = globalThis.__minecraftEngineSite;
  const e = site && site.engine;
  const r = e ? e.runtime : null;
  const names = o => { const s = new Set(); for (let p = o; p && p !== Object.prototype; p = Object.getPrototypeOf(p)) Object.getOwnPropertyNames(p).forEach(n => s.add(n)); return Array.from(s).slice(0, 400); };
  const out = { siteKeys: Object.keys(site || {}), engineKeys: e ? names(e) : null, runtimeKeys: r ? names(r) : null };
  try { const ml = r && r._modLoader; out.modLoaderKeys = ml ? names(ml) : null; out.mixinsKeys = ml && ml.mixins ? Object.keys(ml.mixins) : null; } catch (x) { out.err1 = String(x); }
  try { const en = r && r._engine; out.engineMixinsKeys = en && en.mixins ? Object.keys(en.mixins) : null; } catch (x) { out.err2 = String(x); }
  return JSON.stringify(out);
})()), counts: JSON.parse((() => {
  // B4 evidence: per mixin config, how many mixins Sponge Mixin prepared (MixinConfig.mixins) against how many the
  // config declares (mixinClasses + mixinClassesClient). Read-only: it calls getters and reads fields, changes nothing.
  const site = globalThis.__minecraftEngineSite;
  const rt = site && site.engine && site.engine.runtime;
  if (!rt) return JSON.stringify({ error: 'no runtime' });
  const MC = 'org/spongepowered/asm/mixin/transformer/MixinConfig';
  const size = l => (l == null ? -1 : rt.invokeInterface(l, 'java/util/List', 'size', '()I', []));
  const out = { configs: [], errors: [] };
  try {
    const set = rt.invokeStatic('org/spongepowered/asm/mixin/Mixins', 'getConfigs', '()Ljava/util/Set;', []);
    const it = rt.invokeInterface(set, 'java/util/Set', 'iterator', '()Ljava/util/Iterator;', []);
    while (rt.invokeInterface(it, 'java/util/Iterator', 'hasNext', '()Z', [])) {
      const cfg = rt.invokeInterface(it, 'java/util/Iterator', 'next', '()Ljava/lang/Object;', []);
      const row = {};
      try {
        row.name = String(rt.invokeVirtual(cfg, 'getName', '()Ljava/lang/String;', []));
        const mc = rt.invokeVirtual(cfg, 'getConfig', '()Lorg/spongepowered/asm/mixin/extensibility/IMixinConfig;', []);
        row.prepared = size(rt.getField(mc, MC, 'mixins', 'Ljava/util/List;'));
        row.pending = size(rt.getField(mc, MC, 'pendingMixins', 'Ljava/util/List;'));
        row.common = size(rt.getField(mc, MC, 'mixinClasses', 'Ljava/util/List;'));
        row.client = size(rt.getField(mc, MC, 'mixinClassesClient', 'Ljava/util/List;'));
      } catch (e) { row.error = String(e && (e.detailMessage || e.message) || e); }
      out.configs.push(row);
    }
  } catch (e) { out.errors.push('getConfigs: ' + String(e && (e.detailMessage || e.message) || e)); }
  try {
    const ml = rt._modLoader;
    out.dropped = ml && ml.mixins && ml.mixins.dropped ? ml.mixins.dropped.map(d => [d.config, d.mixin, String(d.reason || '').slice(0, 120)]) : null;
  } catch (e) { out.errors.push('dropped: ' + e); }
  return JSON.stringify(out);
})()) })