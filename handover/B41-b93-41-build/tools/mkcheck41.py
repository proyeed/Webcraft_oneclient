# B41: v31-preview-b93-41-WHAT-TO-TEST.txt from B40's b93-40 checklist, with exact one-time replacements (stops if an
# anchor is not found exactly once). Adds LATCH1's 811 v3 checks (step 8f, Console list, If-something-fails).
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = open(H + r'\B40-b93-40-build\v31-preview-b93-40-WHAT-TO-TEST.txt', encoding='utf-8').read()
R = [
 ("Webcraft preview b93-40 - what to test", "Webcraft preview b93-41 - what to test"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html   (try this one first)",
  r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-41-lithium.html   (try this one first)"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html", r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-41.html"),
 (r"handover\B40-b93-40-build\build\)", r"handover\B41-b93-41-build\build\)"),
 ("b93-40 = b93-39 + one fix:",
  "b93-41 = b93-40 with recipe 811 replaced by 811 v3 (LATCH1). In b93-40,\n"
  "811 had no effect in the browser: Webcraft removed its fiber-aware\n"
  "CountDownLatch when the engine attached, so PolyPlus still got the\n"
  "engine latch and still logged the panorama failure. v3 marks the class\n"
  "so it is kept. Nothing else changed.\n"
  "b93-40 = b93-39 + one fix:"),
 ("so their changes are listed too)\n- CountDownLatch waits on background threads (new in b93-40, recipe 811):\n",
  "so their changes are listed too)\n"
  "- CountDownLatch fix really active (new in b93-41, recipe 811 v3): the\n"
  "  b93-40 fix below was dropped at engine attach, so it never ran (0\n"
  "  \"[mods] LATCH1\" lines in the b93-40 test). v3 keeps it. Every mod's\n"
  "  CountDownLatch is now the fiber-aware one, as on a PC.\n"
  "- CountDownLatch waits on background threads (new in b93-40, recipe 811):\n"),
 ("   froze for about 30 s at any point (the main-thread wait limit).\n8b.",
  "   froze for about 30 s at any point (the main-thread wait limit).\n"
  "8f. 811 v3 really runs (new in b93-41): on the first (cold) start AND\n"
  "   after F5, on both files, the Console must show:\n"
  "   - \"[mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware\n"
  "     native\" (at least once per load; b93-40 had 0);\n"
  "   - \"Custom main menu panorama loaded from PolyPlus/panorama/...\"\n"
  "     (for example alt-chaos-cubed-1.1.2);\n"
  "   - 0 \"Failed to prepare the custom main menu panorama\" lines;\n"
  "   - 0 \"getTextureManager\" lines;\n"
  "   - no freeze of about 30 s (lobby, menu or loading screen).\n"
  "   Also look for \"CountDownLatch.await(30000 ms) on background thread\n"
  "   DefaultDispatcher-worker-N waits for countDown()\" (expected).\n"
  "8b."),
 ("- [mods] LATCH1: ...                        expected (811 at work)\n",
  "- [mods] LATCH1: CountDownLatch runs as Webcraft's fiber-aware native\n"
  "                                             at least once per load, cold\n"
  "                                             and F5 (new in b93-41; 0 in\n"
  "                                             b93-40 means 811 was dropped)\n"
  "- \"Custom main menu panorama loaded from PolyPlus/panorama/...\"\n"
  "                                             once per load, cold and F5\n"
  "- \"getTextureManager\"                       0 times (cold and F5)\n"),
 ("- The lobby stops drawing after the tab was hidden:",
  "- No \"[mods] LATCH1: CountDownLatch runs as ...\" line on a load (b93-41):\n"
  "  811 v3 did not take effect. Copy every \"[mods] SCN1\" line, any\n"
  "  \"Failed to prepare\" line and the 20 lines above it, and say whether\n"
  "  it was the cold start or F5 and which file.\n"
  "- The lobby stops drawing after the tab was hidden:"),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
assert 'b93-40-lithium.html' not in s and 'B40-b93-40-build' not in s and 'preview-b93-40.html' not in s
open(H + r'\B41-b93-41-build\v31-preview-b93-41-WHAT-TO-TEST.txt', 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s.encode('utf-8')))
