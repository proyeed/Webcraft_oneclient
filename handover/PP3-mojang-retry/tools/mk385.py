import json, sys
P = sys.argv[1]
anchor = '(function(e){if("function"!=typeof e._pp2SessionService)throw e.makeException(lc+"SecurityException","net/minecraft/server/Services.sessionService is not for mods");return e._pp2SessionService()})'
repl = open(P + r'\src\385-mod-session-service.js', encoding='utf-8').read().strip()
r = [{"id": "PP3-385-mod-session-service", "target": "jvm:js_translator.js",
      "why": "PP3: PP2 362's Services.sessionService() override needed rt._pp2SessionService from the bridge block that also registers MinecraftSessionService/SessionService, and that block never runs for the mods' runtime (probes d3-d6: no such native classes in b93-20 or b93-21; the soft stub made joinServer a no-op). The override now registers, in the CALLING runtime, a narrow mod-visible session service: joinServer -> the sealed vault's joinServerRaw (vaulted UUID only, 6 per 10 s, token unused; not signed in -> InvalidCredentialsException), hasJoinedServer/fetchProfile -> null, nothing else. Exceptions and fiber parking use that runtime (makeException, _bgActiveFiber, _bgYieldWait, _bgNotifyObject).",
      "anchor": anchor, "replacement": repl, "count": 1}]
json.dump(r, open(P + r'\recipes\385-PP3-mod-session-service.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
