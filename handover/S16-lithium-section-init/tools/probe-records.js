()=>(globalThis.__minecraftEngineSite?.engine?.records||[]).filter(r=>r.runtimeStatus!=="active").map(r=>r.id+":"+r.runtimeStatus+":"+((r.errors||[])[0]||"").toString().slice(0,80))
