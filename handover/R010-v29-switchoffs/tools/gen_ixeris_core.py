r"""R010 gen_ixeris_core.py: write R010\src\ixeris\me\decce\ixeris\core\mixins\sdl\**\*.java from Ixeris 4.6.11's own
mixins (vineflower output in R010\dec\Ixeris), with every handler on an LWJGL JNI native nSDL_X(long ...) moved to the
public LWJGL wrapper(s) SDL_X(...) that call it.

Why: Webcraft's LWJGL 3.4.3-browser-shim SDL classes implement the public SDL_X wrappers in the browser and have no
nSDL_X natives (run r1: 'could not find any targets matching nSDL_GetError in org/lwjgl/sdl/SDLError', same for
nSDL_PollEvent, nSDL_WaitEvent, nSDL_GetKeyboards, nSDL_ShowMessageBox, nSDL_GetMice, nSDL_GetVideoDriver). On desktop
LWJGL every SDL_X wrapper calls its nSDL_X, so a HEAD hook on each wrapper overload sees exactly the calls the native
hook saw. Handlers that are not on n* natives are copied unchanged. The body keeps Ixeris's own dispatch (query /
run / runNow) and calls the same wrapper overload on the main thread.
Special handlers (event queue, text-input area) are written by hand in SPECIAL below."""
import re, subprocess, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
DEC = R / 'dec' / 'Ixeris' / 'me' / 'decce' / 'ixeris' / 'core' / 'mixins' / 'sdl'
OUT = R / 'src' / 'ixeris' / 'me' / 'decce' / 'ixeris' / 'core' / 'mixins' / 'sdl'
JAVAP = r'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot\bin\javap.exe'
SDLJAR = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\lwjgl\lwjgl-sdl\3.4.3\lwjgl-sdl-3.4.3.jar'

_cache = {}
def wrappers(cls, name):
    if cls not in _cache:
        out = subprocess.run([JAVAP, '-s', '-cp', SDLJAR, 'org.lwjgl.sdl.' + cls], capture_output=True, text=True).stdout
        ms = []
        lines = out.splitlines()
        for i, l in enumerate(lines):
            m = re.match(r'\s*public static (\S+) (\w+)\((.*)\);', l)
            if m and i + 1 < len(lines) and 'descriptor:' in lines[i + 1]:
                ms.append((m.group(2), m.group(1), [p.strip() for p in m.group(3).split(',') if p.strip()],
                           lines[i + 1].split('descriptor:')[1].strip()))
        _cache[cls] = ms
    return [m for m in _cache[cls] if m[0] == name]

BOX = {'boolean': 'Boolean', 'int': 'Integer', 'long': 'Long', 'float': 'Float', 'double': 'Double', 'short': 'Short',
       'byte': 'Byte', 'char': 'Character'}

def jt(t): return t.replace('$', '.')

def gen_handler(cls, wname, ret, params, desc, kind, k):
    ps = ['%s p%d' % (jt(t), i) for i, t in enumerate(params)]
    args = ', '.join('p%d' % i for i in range(len(params)))
    hn = 'ixeris$%s$%d' % (wname, k)
    call = '%s.%s(%s)' % (cls, wname, args)
    if ret == 'void':
        ps.append('CallbackInfo ci')
        body = '         ci.cancel();\n         MainThreadDispatcher.%s(() -> %s);\n' % ('runNow' if kind == 'runNow' else 'run', call)
    else:
        ps.append('CallbackInfoReturnable<%s> cir' % BOX.get(ret, jt(ret)))
        body = '         cir.setReturnValue(MainThreadDispatcher.query(() -> %s));\n' % call
    return ('   @Inject(method = "%s%s", at = @At("HEAD"), cancellable = true)\n'
            '   private static void %s(%s) {\n      if (!Ixeris.isOnMainThread()) {\n%s      }\n   }\n') % (
        wname, desc, hn, ', '.join(ps), body)

# hand-written: same logic as Ixeris, on the wrapper signatures (struct / rect objects instead of raw addresses)
SPECIAL = {
 ('SDLEventsMixin', 'sdl', 'nSDL_PollEvent'): '''   @Inject(method = "SDL_PollEvent(Lorg/lwjgl/sdl/SDL_Event;)Z", at = @At("HEAD"), cancellable = true)
   private static void ixeris$SDL_PollEvent$0(SDL_Event event, CallbackInfoReturnable<Boolean> cir) {
      if (!Ixeris.isOnMainThread()) {
         if (!(Ixeris.getEventHandler() instanceof SdlEventHandler sdlEventHandler)) {
            throw new IllegalStateException();
         }

         cir.setReturnValue(sdlEventHandler.readEvents(event == null ? 0L : event.address()));
      }
   }
''',
 ('SDLEventsMixin', 'sdl', 'nSDL_PeepEvents'): '''   @Inject(method = "SDL_PeepEvents(Lorg/lwjgl/sdl/SDL_Event$Buffer;III)I", at = @At("HEAD"), cancellable = true)
   private static void ixeris$SDL_PeepEvents$0(SDL_Event.Buffer events, int action, int minType, int maxType, CallbackInfoReturnable<Integer> cir) {
      if (action == 2 && Ixeris.getEventHandler() instanceof SdlEventHandler sdlEventHandler) {
         if (minType != 0 || maxType != 65535) {
            throw new RuntimeException("Unsupported arguments for SDL_PeepEvents: minType=" + minType + ", maxType=" + maxType);
         }

         int numevents = events == null ? 0 : events.remaining();
         int i = 0;

         while (i < numevents && sdlEventHandler.readEvents(events.address() + (long)SDL_Event.SIZEOF * i)) {
            i++;
         }

         cir.setReturnValue(i);
      }
   }
''',
 ('SDLKeyboardMixin', 'threading', 'nSDL_SetTextInputArea'): '''   @Inject(method = "SDL_SetTextInputArea(JLorg/lwjgl/sdl/SDL_Rect$Buffer;I)Z", at = @At("HEAD"), cancellable = true)
   private static void ixeris$SDL_SetTextInputArea$0(long window, SDL_Rect.Buffer rect, int cursor, CallbackInfoReturnable<Boolean> cir) {
      if (!Ixeris.isOnMainThread()) {
         if (Ixeris.getConfig().isFullyBlockingMode()) {
            cir.setReturnValue(MainThreadDispatcher.query(() -> SDLKeyboard.SDL_SetTextInputArea(window, rect, cursor)));
         } else if (Ixeris.getEventHandler() instanceof SdlEventHandler sdlEventHandler) {
            sdlEventHandler.requestSetTextInputArea(window, rect == null ? 0L : rect.address(), cursor);
            cir.setReturnValue(true);
         }
      }
   }
''',
 ('SDLVideoMixin', 'threading', 'nSDL_GetCurrentDisplayMode'): '''   @Inject(method = "SDL_GetCurrentDisplayMode(I)Lorg/lwjgl/sdl/SDL_DisplayMode;", at = @At("HEAD"), cancellable = true)
   private static void ixeris$SDL_GetCurrentDisplayMode$0(int displayID, CallbackInfoReturnable<SDL_DisplayMode> cir) {
      if (!Ixeris.isOnMainThread()) {
         cir.setReturnValue(SDL_DisplayMode.createSafe(SdlStateCache.forDisplay(displayID).currentDisplayMode.get()));
      }
   }
''',
 ('SDLVideoMixin', 'threading', 'nSDL_GetWindowFullscreenMode'): '''   @Inject(method = "SDL_GetWindowFullscreenMode(J)Lorg/lwjgl/sdl/SDL_DisplayMode;", at = @At("HEAD"), cancellable = true)
   private static void ixeris$SDL_GetWindowFullscreenMode$0(long window, CallbackInfoReturnable<SDL_DisplayMode> cir) {
      if (!Ixeris.isOnMainThread()) {
         cir.setReturnValue(SDL_DisplayMode.createSafe(SdlStateCache.forWindow(window).windowFullscreenMode.get()));
      }
   }
''',
}

def blocks(src):
    head, _, body = src.partition('{\n')  # class header
    body = body.rstrip().rstrip('}')
    parts = re.split(r'\n(?=   @Inject\()', '\n' + body)
    return head + '{\n', [p.strip('\n') for p in parts if p.strip()]

# Webcraft's own SDL classes (engine table): which SDL_* overloads exist there (tools\sdl_table.py -> work\sdl-table.txt)
TABLE = set(l.strip() for l in open(R / 'work' / 'sdl-table.txt', encoding='utf-8'))
NAMES = set(t.split('(')[0] for t in TABLE)
REPORT = []

def in_table(cls, name, desc=None):
    key = 'org/lwjgl/sdl/%s.%s' % (cls, name)
    return (key + desc) in TABLE if desc else key in NAMES

def require0(block):
    return block.replace(', cancellable = true)', ', cancellable = true, require = 0)', 1)

def main():
    n = 0
    for f in sorted(DEC.rglob('*.java')):
        sub = f.parent.name
        src = f.read_text(encoding='utf-8')
        head, bl = blocks(src)
        cls = re.search(r'@Mixin\(value = (\w+)\.class', src).group(1)
        out = []; changed = False
        for b in bl:
            m = re.search(r'@Inject\(method = "(\w+)"', b)
            if not m:
                out.append(b + '\n'); continue
            tgt = m.group(1)
            if not tgt.startswith('nSDL_'):
                if in_table(cls, tgt):
                    REPORT.append((f.stem, sub, tgt, tgt, 'unchanged')); out.append(b + '\n')
                else:
                    REPORT.append((f.stem, sub, tgt, '-', 'no such SDL function in Webcraft: require = 0'))
                    out.append(require0(b) + '\n'); changed = True
                continue
            changed = True
            key = (f.stem, sub, tgt)
            if key in SPECIAL:
                s = SPECIAL[key]; md = re.search(r'method = "(\w+)(\(.*?\)\S*?)"', s)
                if in_table(cls, md.group(1), md.group(2)):
                    REPORT.append((f.stem, sub, tgt, md.group(1) + md.group(2), 'retargeted (hand-written)')); out.append(s)
                else:
                    REPORT.append((f.stem, sub, tgt, md.group(1) + md.group(2), 'not in Webcraft: require = 0')); out.append(require0(s))
                n += 1; continue
            kind = 'query' if 'MainThreadDispatcher.query' in b else 'runNow' if '.runNow(' in b else 'run' if 'MainThreadDispatcher.run(' in b else None
            if kind is None or 'isOnMainThread()' not in b or b.count('MainThreadDispatcher.') != 1:
                print('UNHANDLED', f.stem, tgt); sys.exit(1)
            ws = wrappers(cls, tgt[1:])
            if not ws: print('NO WRAPPER', cls, tgt); sys.exit(1)
            have = [w for w in ws if in_table(cls, w[0], w[3])]
            if have:
                for k, (wn, ret, params, desc) in enumerate(have):
                    out.append(gen_handler(cls, wn, ret, params, desc, kind, k)); n += 1
                    REPORT.append((f.stem, sub, tgt, wn + desc, 'retargeted'))
            else:
                wn, ret, params, desc = ws[0]
                out.append(require0(gen_handler(cls, wn, ret, params, desc, kind, 0))); n += 1
                REPORT.append((f.stem, sub, tgt, wn + desc, 'no overload in Webcraft: require = 0'))
        if not changed:
            continue
        imports = ('import org.lwjgl.sdl.*;\n' 'import me.decce.ixeris.core.sdl.SdlEventHandler;\n')
        head = head.replace('\nimport ', '\n' + imports + 'import ', 1)
        doc = ('/** R010: Ixeris 4.6.11 %s on Webcraft\'s SDL (LWJGL 3.4.3-browser-shim): handlers on JNI natives nSDL_* moved to '
               'the public SDL_* overloads Webcraft implements; handlers whose SDL function Webcraft does not have keep '
               'require = 0. Generated by tools\\gen_ixeris_core.py; per-handler list in IXERIS-CORE-TARGETS.tsv. */\n' % f.stem)
        head = head.replace('@Mixin(', doc + '@Mixin(', 1)
        dst = OUT / f.relative_to(DEC)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(head + '\n'.join(out) + '}\n', encoding='utf-8')
        print('wrote', dst.relative_to(R))
    with open(R / 'IXERIS-CORE-TARGETS.tsv', 'w', encoding='utf-8') as o:
        o.write('mixin\tpackage\tixeris_target\twebcraft_target\tverdict\n')
        for r in REPORT: o.write('\t'.join(r) + '\n')
    print(n, 'native handlers;', sum(1 for r in REPORT if 'require = 0' in r[4]), 'require=0')

main()
