from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
src = (H / 'INT1-b93-35-stage' / 'v31-preview-b93-35-WHAT-TO-TEST.txt').read_bytes().decode('utf-8')
nl = '\r\n' if '\r\n' in src else '\n'
t = src.replace('\r\n', '\n')
reps = [
 ("Webcraft preview b93-35 (stage build) - what to test\n====================================================",
  "Webcraft preview b93-36 (stage build) - what to test\n===================================================="),
 ("INT1-b93-35-stage\\build\\webcraft-v31-preview-b93-35s-lithium.html", "B36S-b93-36-stage\\build\\webcraft-v31-preview-b93-36s-lithium.html"),
 ("INT1-b93-35-stage\\build\\webcraft-v31-preview-b93-35s.html", "B36S-b93-36-stage\\build\\webcraft-v31-preview-b93-36s.html"),
 ("b93-35 = b93-34 + a fixed loading-screen countdown (recipe 780). Nothing\nelse in the page changed.",
  "b93-36 = b93-35 + a message card when the screen would go dark (recipe\n790). b93-35 = b93-34 + a fixed loading-screen countdown (recipe 780).\nNothing else in the page changed."),
 ("What is new since b93-32 (b93-33 and b93-34 were never delivered, so their\nchanges are listed too)\n",
  "What is new since b93-32 (b93-33, b93-34 and b93-35 were never delivered,\nso their changes are listed too)\n"
  "- Black-screen message (new in b93-36, recipe 790): if the picture stops\n"
  "  (graphics stopped, WebGPU failed and a reload is waiting, or Chrome\n"
  "  paused the graphics), a dark card in the middle of the screen now says\n"
  "  what happened and what is safe to do. It never reloads by itself.\n"),
 ("- Loading-screen countdown (new in b93-35, recipe 780)", "- Loading-screen countdown (b93-35, recipe 780)"),
 ("If the screen goes black (three checks, one at a time; nothing gets\ndeleted)\n",
  "If the screen goes black (three checks, one at a time; nothing gets\ndeleted)\n"
  "First: if the screen goes dark, a message card should explain what\n"
  "happened. Write down or screenshot its text (the heading and the sentence\n"
  "under it) and send it to us. Only press the buttons it shows; \"Save its\n"
  "log\" saves the Console for us. If the screen goes dark and no card shows\n"
  "up, tell us that too.\n"),
]
for a, b in reps:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
assert 'b93-35s' not in t, [l for l in t.split('\n') if 'b93-35s' in l]
(H / 'B36S-b93-36-stage' / 'v31-preview-b93-36-WHAT-TO-TEST.txt').write_bytes(t.replace('\n', nl).encode('utf-8'))
print('nl', repr(nl), 'clear site data x', t.lower().count('clear site data'))
