# B40: v31-preview-b93-40-WHAT-TO-TEST.txt from B39's b93-39 checklist, with exact one-time replacements (stops if an
# anchor is not found exactly once). Adds LATCH1's check (recipe 811): no "Failed to prepare the custom main menu panorama"
# line on a first start or after F5.
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = open(H + r'\B39-b93-39-build\v31-preview-b93-39-WHAT-TO-TEST.txt', encoding='utf-8').read()
R = [
 ("Webcraft preview b93-39 - what to test", "Webcraft preview b93-40 - what to test"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39-lithium.html   (try this one first)",
  r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40-lithium.html   (try this one first)"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39.html", r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-40.html"),
 (r"handover\B39-b93-39-build\build\)", r"handover\B40-b93-40-build\build\)"),
 ("b93-39 = b93-38 + two fixes:",
  "b93-40 = b93-39 + one fix: CountDownLatch.await() now really waits on\n"
  "Webcraft's background threads (recipe 811, LATCH1), so PolyPlus's\n"
  "custom panorama setup no longer fails with \"Boolean.booleanValue() ...\n"
  "on null\".\n"
  "b93-39 = b93-38 + two fixes:"),
 ("What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n",
  "What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n"
  "- CountDownLatch waits on background threads (new in b93-40, recipe 811):\n"
  "  CountDownLatch.await() returned at once on Webcraft's background\n"
  "  threads, so PolyPlus read a result that was not there yet and logged\n"
  "  \"Failed to prepare the custom main menu panorama [...\n"
  "  Boolean.booleanValue() ... on null]\". Now the wait lasts until\n"
  "  countDown() or the timeout, as on a PC. That line must be gone.\n"),
 ("   to prepare ... Boolean.booleanValue() ... on null\" line is still\n"
  "   expected. Do it on both files.\n",
  "   to prepare ... Boolean.booleanValue() ... on null\" line was still\n"
  "   expected in b93-39; in b93-40 see step 8e. Do it on both files.\n"
  "8e. No panorama failure (new in b93-40, recipe 811): in the Console type\n"
  "   \"Failed to prepare the custom main menu panorama\": 0 lines on the\n"
  "   first (cold) start AND 0 lines after F5, on both files. Type\n"
  "   \"LATCH1\": \"CountDownLatch runs as Webcraft's fiber-aware native\" and\n"
  "   \"CountDownLatch.await(... ms) on background thread ... waits for\n"
  "   countDown()\" lines are expected. Also look for \"Custom main menu\n"
  "   panorama loaded from PolyPlus/panorama/...\". Say if the lobby or menu\n"
  "   froze for about 30 s at any point (the main-thread wait limit).\n"),
 ("- \"Failed to prepare the custom main menu panorama\"\n"
  "                                             at most once per load, only\n"
  "                                             the Boolean.booleanValue()\n"
  "                                             one\n",
  "- \"Failed to prepare the custom main menu panorama\"\n"
  "                                             0 times (cold start and F5,\n"
  "                                             new in b93-40)\n"
  "- [mods] LATCH1: ...                        expected (811 at work)\n"),
 ("- The lobby stops drawing after the tab was hidden:",
  "- \"Failed to prepare the custom main menu panorama\" shows (any reason),\n"
  "  or something freezes for about 30 s: copy that line, every\n"
  "  \"[mods] LATCH1\" and \"[mods] SCN1\" line and the 20 lines above the\n"
  "  error, and say whether it was the cold start or F5.\n"
  "- The lobby stops drawing after the tab was hidden:"),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
assert 'b93-39-lithium.html' not in s and 'B39-b93-39-build' not in s
open(H + r'\B40-b93-40-build\v31-preview-b93-40-WHAT-TO-TEST.txt', 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s.encode('utf-8')))
