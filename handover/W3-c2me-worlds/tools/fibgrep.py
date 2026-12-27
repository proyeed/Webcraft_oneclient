"""Print the definition of Webcraft fiber-scheduler methods (e.g. stepBackgroundThreads, _bgYieldNow, _bgYieldWait,
_bgNotifyObject, _bgPickNext) from beta.70's js_translator.js / js_bridge.js (read-only copies).
usage: fibgrep.py [len] name...   A definition is 'name(args){' not preceded by '.', or 'name=function' / 'name:function'."""
import re, sys
B = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D\x-b70\jvm'
args = sys.argv[1:]
L = int(args.pop(0)) if args and args[0].isdigit() else 2000
for f in ('js_translator.js', 'js_bridge.js'):
    s = open(B + '\\' + f, encoding='utf-8').read()
    for n in args:
        pat = r'(?<![.\w$])%s\s*\([\w$,]*\)\s*\{|%s\s*[:=]\s*function' % (re.escape(n), re.escape(n))
        for m in re.finditer(pat, s):
            print('%s %s @%d:\n%s\n' % (f, n, m.start(), s[m.start():m.start() + L]))
