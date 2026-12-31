"""B5 scancode row: every class in the 140 jars that calls 26.2 KeyEvent.scancode()I (tools\\scanjars.py), retargeted
with B4's PortMixin (run read-only from H4\\ports) to the 26.3 KeyEvent component that carries that value now.

26.2 KeyEvent(key = GLFW key, scancode = platform scancode, modifiers). 26.3 KeyEvent(key = SDL scancode, keycode = SDL
keycode, modifiers), built in SDLEventHandler.handleKeyEvent from SDL_KeyboardEvent.scancode()/key()/mod(); Webcraft's
SDL layer fills the SDL scancode from the browser KeyboardEvent.code (the physical key; D's webcraftLegacyInputMap is the
same table). So:
  - a mod that reads the scancode as the physical key's id gets 26.3 key() (the SDL scancode);
  - a mod that only carries it to build a KeyEvent again (fzzy_config: new KeyEvent(key, scancode, mods)) gets
    keycode(), the 26.3 record's second component, so the rebuilt event equals the one it came from.
Writes ports\\<id>-original.class, -port.class, -spec.txt, entries\\<id>.json and adds them to entries\\b5-entries.json."""
import base64, json, subprocess, zipfile
from pathlib import Path
B = Path(__file__).resolve().parent.parent
M = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
CP = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\ports;C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-mixins-asm.jar'
KE = 'net/minecraft/client/input/KeyEvent'
TO_KEY = f'insn {KE} scancode ()I {KE} key ()I'
TO_KEYCODE = f'insn {KE} scancode ()I {KE} keycode ()I'
JOBS = [
    ('walksylib-KeyboardHandlerMixin', 'WalksyLib-*.jar', 'main/walksy/lib/core/mixin/events/KeyboardHandlerMixin', TO_KEY,
     "WalksyLib: key input event's scancode is 26.3 KeyEvent.key() (the SDL scancode Webcraft maps from KeyboardEvent.code)"),
    ('eclipseui-AbstractWidget', 'EclipseUI-*.jar', 'dev/eclipseui/gui/widget/AbstractWidget', TO_KEY,
     "EclipseUI: widget key events' scancode is 26.3 KeyEvent.key() (SDL scancode)"),
    ('skyboxify-DebugScreen', 'skyboxify-*.jar', 'btw/lowercase/skyboxify/screen/DebugScreen', TO_KEY,
     "Skyboxify: debug screen key events' scancode is 26.3 KeyEvent.key() (SDL scancode)"),
    ('tcdcommons-TScreenWrapper', 'tcdcommons-*.jar', 'com/thecsdev/commonmc/api/client/gui/screen/TScreenWrapper', TO_KEY,
     "TCDCommons: TInputContext key press/release scancode is 26.3 KeyEvent.key() (SDL scancode)"),
    ('fzzy-SuggestionBackedTextFieldWidget', 'fzzy_config-*.jar', 'me/fzzyhmstrs/fzzy_config/screen/widget/SuggestionBackedTextFieldWidget', TO_KEYCODE,
     "Fzzy Config: suggestion window key triple carries 26.3 KeyEvent.keycode() (the record's second component; fzzy rebuilds the KeyEvent from it)"),
    ('fzzy-CustomWidget-KeyEvent', 'fzzy_config-*.jar', 'me/fzzyhmstrs/fzzy_config/screen/widget/custom/CustomWidget$KeyEvent', TO_KEYCODE,
     "Fzzy Config: CustomWidget.KeyEvent.scancode() is 26.3 KeyEvent.keycode(), so new KeyEvent(key(), scancode(), modifiers()) rebuilds the same event"),
    ('fzzy-ValidatedIdentifier-PopupIdentifierTextFieldWidget', 'fzzy_config-*.jar', 'me/fzzyhmstrs/fzzy_config/validation/minecraft/ValidatedIdentifier$PopupIdentifierTextFieldWidget', TO_KEYCODE,
     "Fzzy Config: identifier popup key triple carries 26.3 KeyEvent.keycode() (rebuilt into a KeyEvent by ValidatedIdentifier)"),
]
allp = B / 'entries' / 'b5-entries.json'
all_e = [e for e in json.loads(allp.read_text()) if not any(e['name'] == j[4] for j in JOBS)]
for jid, jar, cls, spec, name in JOBS:
    jp = sorted(M.glob(jar))[0]
    orig = zipfile.ZipFile(jp).read(cls + '.class')
    src, dst, sp = B / 'ports' / f'{jid}-original.class', B / 'ports' / f'{jid}-port.class', B / 'ports' / f'{jid}-spec.txt'
    src.write_bytes(orig); sp.write_text(spec + '\n')
    r = subprocess.run(['java', '-cp', CP, 'PortMixin', str(src), str(dst), str(sp)], capture_output=True, text=True)
    print(jid, r.returncode, (r.stdout + r.stderr).strip()[-200:])
    if r.returncode != 0: continue
    e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(dst.read_bytes()).decode(), length=len(orig), name=name)
    (B / 'entries' / f'{jid}.json').write_text(json.dumps(e))
    all_e.append(e)
allp.write_text(json.dumps(all_e))
(B / 'entries-build' / 'b5-entries.json').write_text(json.dumps(all_e))
print('b5 entries', len(all_e))
