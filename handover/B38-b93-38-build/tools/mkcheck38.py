# B38: v31-preview-b93-38-WHAT-TO-TEST.txt from B37's b93-37 checklist, with exact one-time replacements (stops if an
# anchor is not found exactly once). Adds NET5's check: PolyPlus lobby on a first start; mods' downloads still off the main thread.
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = open(H + r'\B37-b93-37-build\v31-preview-b93-37-WHAT-TO-TEST.txt', encoding='utf-8').read()
R = [
 ("Webcraft preview b93-37 - what to test", "Webcraft preview b93-38 - what to test"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-37-lithium.html   (try this one first)",
  r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-38-lithium.html   (try this one first)"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-37.html", r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-38.html"),
 (r"handover\B37-b93-37-build\build\)", r"handover\B38-b93-38-build\build\)"),
 ("b93-37 = b93-36 + two fixes:",
  "b93-38 = b93-37 + one fix: the background-download check that OneConfig,\n"
  "Resourcify and ChatTweaks use (recipe 740) now only looks at classes that\n"
  "are already loaded, so it no longer creates placeholder classes that\n"
  "could get in the way of the PolyPlus lobby (recipe 740b, NET5).\n"
  "b93-37 = b93-36 + two fixes:"),
 ("What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n",
  "What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n"
  "- PolyPlus lobby on a first start (new in b93-38, recipe 740b): recipe 740\n"
  "  checked every background task by loading classes, and that left\n"
  "  placeholder classes (for example Mojang's SessionService) behind. 740b\n"
  "  makes the same choice by only reading classes that are already there.\n"
  "  Downloads still move off the main thread exactly as with 740.\n"),
 ("8b. Repeat steps 0-5 with the plain file if you have time.",
  "8c. PolyPlus lobby on a first start (new in b93-38): on the cold start of\n"
  "   step 1 the OneClient (PolyPlus) lobby must come up with its 3D scene,\n"
  "   not the vanilla title screen. In the Console type \"did not load\": 0\n"
  "   lines (b93-36s with the old test pack had four \"Scene ... did not\n"
  "   load\" lines). Type \"lobby can't run\": 0 lines. Type \"Soft-stub\": no\n"
  "   line for SessionService or ProfileResult. Then type \"[net]\": the\n"
  "   \"NET3 ExecutorService.submit -> background fiber\" and \"NET4\n"
  "   CompletableFuture ... -> background fiber\" lines must still show\n"
  "   (mods' downloads still run off the main thread, as in b93-37), and\n"
  "   there must be no frame stall at about 40-50 s. Do it on both files.\n"
  "8b. Repeat steps 0-5 with the plain file if you have time."),
 ("- [FRZ2]                                     0 times normally; one line\n"
  "                                             means a JS null error was\n"
  "                                             caught and wrapped: copy it\n",
  "- [FRZ2]                                     0 times normally; one line\n"
  "                                             means a JS null error was\n"
  "                                             caught and wrapped: copy it\n"
  "- \"did not load\" (PolyPlus/Lobby scenes)     0 times\n"
  "- \"The lobby can't run\"                      0 times\n"
  "- Soft-stub ... SessionService / ProfileResult  0 times\n"),
 ("- The lobby stops drawing after the tab was hidden:",
  "- The vanilla title screen shows instead of the PolyPlus lobby, or any\n"
  "  \"Scene ... did not load\" line shows: copy every such line, the\n"
  "  \"lobby can't run\" line and the 20 lines above the first one. Also say\n"
  "  whether the \"[net] ... -> background fiber\" lines were there.\n"
  "- The lobby stops drawing after the tab was hidden:"),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
open(H + r'\B38-b93-38-build\v31-preview-b93-38-WHAT-TO-TEST.txt', 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s.encode('utf-8')))
