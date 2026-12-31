()=>(globalThis.__minecraftEngineSite?.engine?.records||[]).filter(r=>r.runtimeStatus!=="active").map(r=>r.id+":"+r.runtimeStatus).join(" ")
