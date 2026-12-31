# B39: v31-preview-b93-39-WHAT-TO-TEST.txt from B38's b93-38 checklist, with exact one-time replacements (stops if an
# anchor is not found exactly once). Adds SCN1's panorama check (recipe 810) and CD2's countdown/box checks (recipe 781).
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = open(H + r'\B38-b93-38-build\v31-preview-b93-38-WHAT-TO-TEST.txt', encoding='utf-8').read()
R = [
 ("Webcraft preview b93-38 - what to test", "Webcraft preview b93-39 - what to test"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-38-lithium.html   (try this one first)",
  r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39-lithium.html   (try this one first)"),
 (r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-38.html", r"C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-39.html"),
 (r"handover\B38-b93-38-build\build\)", r"handover\B39-b93-39-build\build\)"),
 ("b93-38 = b93-37 + one fix:",
  "b93-39 = b93-38 + two fixes: PolyPlus's custom menu panorama is set up on\n"
  "the game thread again, so it shows after F5 (recipe 810, SCN1), and the\n"
  "loading countdown stays close after F5 and during stalls, and the\n"
  "\"Start-up took\" box goes away after about 8 s (recipe 781, CD2).\n"
  "b93-38 = b93-37 + one fix:"),
 ("What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n",
  "What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n"
  "- PolyPlus custom panorama (new in b93-39, recipe 810): when the panorama\n"
  "  pack was already downloaded (your second session, or after F5), PolyPlus\n"
  "  set it up too early, from a background thread, and failed with\n"
  "  \"getTextureManager(...) must not be null\". Webcraft told background\n"
  "  threads they were the game thread. Now the setup waits for the game\n"
  "  thread, as on a PC. One \"Failed to prepare the custom main menu\n"
  "  panorama [... Boolean.booleanValue() ... on null]\" line per start is\n"
  "  still expected (a second fault, worked on separately); the panorama\n"
  "  shows anyway.\n"
  "- Countdown after F5 (new in b93-39, recipe 781): after F5 the countdown\n"
  "  could be 30 s off or jump back up after a busy moment, and the\n"
  "  \"Start-up took\" box could stay 20 s or more. Both are fixed.\n"),
 ("   d. When the lobby appears, the box says \"Start-up took M:SS\" for 8 s,\n"
  "      then goes away.",
  "   d. When the lobby appears, the box says \"Start-up took M:SS\" for about\n"
  "      8 s, then goes away, even if the lobby is still busy (new in\n"
  "      b93-39: it used to stay 20 s or more)."),
 ("3. F5 timing and countdown: in the lobby press F5. This time a countdown\n"
  "   number shows almost at once, and it should be close (within about\n"
  "   10-15 s on a PC) all the way to the lobby.",
  "3. F5 timing and countdown: in the lobby press F5. This time a countdown\n"
  "   number shows almost at once. Once \"Compiling mods\" is done it should\n"
  "   stay within a few seconds of the real time (at most about 10-15 s on\n"
  "   a PC) all the way to the lobby. It may freeze during a stall, but it\n"
  "   must not jump back up after one (new in b93-39). \"Start-up took\" goes\n"
  "   away after about 8 s here too."),
 ("8b. Repeat steps 0-5 with the plain file if you have time.",
  "8d. PolyPlus custom panorama after F5 (new in b93-39): after the F5 of\n"
  "   step 3 (the panorama pack is now cached), open a PolyPlus menu over the\n"
  "   lobby or the main menu backdrop: it must show PolyPlus's custom\n"
  "   panorama (Alt Chaos Cubed), not the vanilla one. In the Console type\n"
  "   \"getTextureManager\": 0 lines (b93-38 had \"Failed to prepare the custom\n"
  "   main menu panorama [... getTextureManager(...) must not be null]\").\n"
  "   Type \"SCN1\": \"isSameThread() on background thread ...\" / \"execute()\n"
  "   ... queued for the loop's own thread\" lines are expected. One \"Failed\n"
  "   to prepare ... Boolean.booleanValue() ... on null\" line is still\n"
  "   expected. Do it on both files.\n"
  "8b. Repeat steps 0-5 with the plain file if you have time."),
 ("- Soft-stub ... SessionService / ProfileResult  0 times\n",
  "- Soft-stub ... SessionService / ProfileResult  0 times\n"
  "- \"getTextureManager(...) must not be null\"  0 times (cold and F5)\n"
  "- \"Failed to prepare the custom main menu panorama\"\n"
  "                                             at most once per load, only\n"
  "                                             the Boolean.booleanValue()\n"
  "                                             one\n"
  "- [mods] SCN1: ...                          expected (810 at work)\n"),
 ("- The lobby stops drawing after the tab was hidden:",
  "- The custom panorama is missing after F5, or \"getTextureManager(...)\n"
  "  must not be null\" shows: copy that line, every \"[mods] SCN1\" line and\n"
  "  the 20 lines above the error. Also say if anything froze or stopped\n"
  "  after the lobby appeared (810 now queues background work to the game\n"
  "  thread).\n"
  "- After F5 the countdown is more than about 15 s off after \"Compiling\n"
  "  mods\", jumps back up, or \"Start-up took\" stays longer than about 10 s:\n"
  "  tell us the numbers you saw and the times.\n"
  "- The lobby stops drawing after the tab was hidden:"),
]
for a, b in R:
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)
assert 'b93-38-lithium.html' not in s and 'B38-b93-38-build' not in s
open(H + r'\B39-b93-39-build\v31-preview-b93-39-WHAT-TO-TEST.txt', 'w', encoding='utf-8', newline='').write(s)
print('ok', len(s.encode('utf-8')))
