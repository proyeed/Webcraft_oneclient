(() => { const q = globalThis.__s17q || {}; const o = {}; for (const k in q) o[k] = typeof q[k] === 'number' ? Math.round(q[k] * 10) / 10 : q[k];
  o.limitNow = Error.stackTraceLimit; return o; })()
