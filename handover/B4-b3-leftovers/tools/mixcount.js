() => {
  // B4 evidence (read-only): what Webcraft's mod loader recorded about mixins. Webcraft runs its own mixin host, so
  // Sponge's Mixins.getConfigs() is empty; the loader keeps the applied/dropped/pruned sets in runtime._modLoader.mixins.
  // tools/mixtable.py maps the mixin class names to their configs (package + list in each jar's config).
  const site = globalThis.__minecraftEngineSite;
  const rt = site && site.engine && site.engine.runtime;
  const ml = rt && rt._modLoader;
  const mx = ml && ml.mixins;
  const out = { errors: [] };
  const flat = v => {
    if (v == null) return null;
    if (Array.isArray(v)) return v;
    if (v instanceof Set) return Array.from(v);
    if (v instanceof Map) return Array.from(v.entries());
    if (typeof v === 'object') return Object.entries(v);
    return [v];
  };
  const name = x => (typeof x === 'string' ? x : x && (x.mixin || x.name || x.className || x.id) || (Array.isArray(x) ? x : JSON.stringify(x)));
  try {
    if (!mx) throw new Error('no runtime._modLoader.mixins');
    out.keys = Object.keys(mx);
    for (const k of ['applied', 'dropped', 'prunedCompat', 'mixinsTargeting', 'early', 'packages']) {
      const v = flat(mx[k]);
      out[k + 'Type'] = mx[k] == null ? 'null' : (mx[k].constructor && mx[k].constructor.name) || typeof mx[k];
      out[k] = v ? v.map(x => {
        try { return typeof x === 'string' ? x : JSON.parse(JSON.stringify(x, (kk, vv) => (vv && typeof vv === 'object' && !Array.isArray(vv) && Object.keys(vv).length > 12 ? '[obj]' : vv))); }
        catch (e) { return String(name(x)); }
      }) : null;
    }
  } catch (e) { out.errors.push(String(e && e.message || e)); }
  try {
    // Every mixin class name the loader holds against a target (mx.targets), so mixtable.py can tell per config which
    // declared mixins were taken in. Walks the structure generically; it is read-only.
    const seen = new Set(), names = new Set();
    const walk = (v, d) => {
      if (v == null || d > 6) return;
      if (typeof v === 'string') { if (/^[A-Za-z_$][\w$]*([./][\w$]+){2,}$/.test(v)) names.add(v.replace(/\//g, '.')); return; }
      if (typeof v !== 'object' || seen.has(v)) return;
      seen.add(v);
      if (v instanceof Map) { for (const [k, x] of v) { walk(k, d + 1); walk(x, d + 1); } return; }
      if (v instanceof Set || Array.isArray(v)) { for (const x of v) walk(x, d + 1); return; }
      for (const k of ['mixin', 'name', 'className', 'mixinName', 'owner']) if (typeof v[k] === 'string') walk(v[k], d + 1);
      for (const k of Object.keys(v).slice(0, 40)) if (v[k] && typeof v[k] === 'object') walk(v[k], d + 1);
    };
    walk(mx && mx.targets, 0);
    // also ask the loader itself, per target, which mixins target it (read-only accessor)
    if (mx && typeof mx.mixinsTargeting === 'function' && mx.targets) {
      const keys = mx.targets instanceof Map ? Array.from(mx.targets.keys()) : Object.keys(mx.targets);
      for (const k of keys.slice(0, 20000)) { try { walk(mx.mixinsTargeting(k), 0); } catch (e) { } }
    }
    out.targetCount = mx && mx.targets ? (mx.targets instanceof Map ? mx.targets.size : Object.keys(mx.targets).length) : null;
    out.targetSample = (() => { try { const t = mx.targets; const k = t instanceof Map ? t.keys().next().value : Object.keys(t)[0]; const v = t instanceof Map ? t.get(k) : t[k]; return JSON.stringify([k, v], (kk, vv) => vv instanceof Set ? Array.from(vv) : vv instanceof Map ? Array.from(vv.entries()) : vv).slice(0, 400); } catch (e) { return String(e); } })();
    out.targetNames = Array.from(names);
  } catch (e) { out.errors.push('targets: ' + e); }
  try {
    const cf = flat(ml && ml.configs);
    out.configs = cf ? cf.map(c => (typeof c === 'string' ? c : c && (c.name || c.config || c.file) || '?')) : null;
  } catch (e) { out.errors.push('configs: ' + e); }
  return JSON.stringify(out);
}
