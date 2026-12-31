() => {
  // B4 test helper (read-only): is Async Logger's queue on, and what do the JVM's System properties say.
  const rt = globalThis.__minecraftEngineSite && globalThis.__minecraftEngineSite.engine && globalThis.__minecraftEngineSite.engine.runtime;
  const q = globalThis.__webcraftAsyncLog;
  const out = { queueDefined: !!q, queueOn: !!(q && q.on), cap: q && q.cap, policy: q && q.policy };
  try {
    for (const k of ['asynclogger.webcraft.queue', 'log4j2.asyncLoggerRingBufferSize', 'modernfix.debugReloader']) {
      out[k] = rt ? rt.invokeStatic('java/lang/System', 'getProperty', '(Ljava/lang/String;)Ljava/lang/String;', [k]) : 'no runtime';
    }
    const cls = rt && rt.invokeStatic('java/lang/Class', 'forName', '(Ljava/lang/String;)Ljava/lang/Class;', ['me.decce.asynclogger.core.AsyncLogger']);
    out.asyncLoggerClass = !!cls;
  } catch (e) { out.error = String(e && (e.detailMessage || e.message) || e); }
  return JSON.stringify(out);
}
