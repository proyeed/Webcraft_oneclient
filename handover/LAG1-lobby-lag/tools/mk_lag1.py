r"""LAG1: build recipes 280 (frame-time logger, boot:4) and 281 (mod DEBUG lines to a debug.log buffer, jvm:js_bridge.js).
Anchors are read from the built b93-11-lithium scripts (B93-11\x11L) and checked exact x1 on both b93-11 copies.
usage: python mk_lag1.py"""
import json, sys
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
ME = H / 'LAG1-lobby-lag'; TOOLS = ME / 'tools'; OUT = ME / 'recipes'; OUT.mkdir(exist_ok=True)
B11 = H / 'B93-11'

SLOT4_ANCHOR = '(()=>{"use strict";var e,d,s,l,t;"undefined"!=typeof WebGL2RenderingContext&&(d=(e=WebGL2RenderingContext.prototype).bindBufferRange'
BR_A = '((e,t,a,r)=>{var n=t._logName||"mod",t="function"==typeof qe._l4jLine'
BR_B = '"debug"===e||"trace"===e?console.debug?console.debug(r):console.log(r):console.info?console.info(r):console.log(r)})(r,this,e,t)}'
BR_PRINT = '"debug"===e||"trace"===e?console.debug?console.debug(r):console.log(r):'


def read(p): return p.read_text(encoding='utf-8')


def one(src, s, what):
    n = src.count(s)
    if n != 1: sys.exit('%s: %d matches, want 1' % (what, n))
    return src.index(s)


logger = read(TOOLS / 'lag1-frame-logger.js').strip()
dbg = read(TOOLS / 'lag1-debuglog.js').strip()
for x in ('x11', 'x11L'):
    one(read(B11 / x / 'boot' / 'slot4.bin'), SLOT4_ANCHOR, x + ' slot4 anchor')
br = read(B11 / 'x11L' / 'jvm' / 'js_bridge.js')
a = one(br, BR_A, 'bridge start'); b = one(br, BR_B, 'bridge end') + len(BR_B)
region = br[a:b]
assert region.count(BR_PRINT) == 1
for x in ('x11',):
    o = read(B11 / x / 'jvm' / 'js_bridge.js')
    if o.count(region) != 1: sys.exit(x + ' bridge region differs')

# '(e,t,a,r)=>{...}' becomes the argument of D.now (INFO and up: runs right away, as before) or D.defer
# (DEBUG/TRACE: runs in idle time and writes to the debug.log buffer). The outer 'r' is the level name.
inner = region[1:-len(')(r,this,e,t)}')]           # '(e,t,a,r)=>{ ... }'
assert inner.startswith('(e,t,a,r)=>{') and inner.endswith('}')
inner = inner.replace(BR_PRINT, '"debug"===e||"trace"===e?globalThis.__webcraftDebugLog.out(r):')
pick = '(globalThis.__webcraftDebugLog||' + dbg + ')["debug"===r||"trace"===r?"defer":"now"]'
replacement = pick + '(' + inner + ')(r,this,e,t)}'

r270 = [{
    'id': 'LAG1-280-frame-time-logger', 'target': 'boot:4', 'anchor': SLOT4_ANCHOR,
    'replacement': logger + SLOT4_ANCHOR, 'count': 1,
    '_note': 'LAG1 (it_32e037d0). Measuring only. Prepends a frame-time logger to boot slot 4 (before Webcraft\'s WebGL2 std140 patch and its start-up requestAnimationFrame wrapper). '
             'Every 10 s it logs one [LAG1] line: browser frames, canvas updates (frames with new canvas content), GPU tasks, worst gaps, frames over 50 ms, Long Animation Frames with the top script, '
             'input->game and input->canvas delay, canvas backing vs on-screen size. Wrapped WebGL2/WebGPU calls pass arguments and return values through unchanged. Source: LAG1\\tools\\lag1-frame-logger.js.'}]
r271 = [{
    'id': 'LAG1-281-mod-debug-to-debug-log', 'target': 'jvm:js_bridge.js', 'anchor': region,
    'replacement': replacement, 'count': 1,
    '_note': 'LAG1 (it_32e037d0). Bridge mod logger (tr): DEBUG/TRACE lines are formatted in idle time and kept in a debug.log buffer (__webcraftDebugLog.lines()/dump()), '
             'as Fabric on a PC sends DEBUG to logs/debug.log and not to the console. INFO/WARN/ERROR run exactly as before. isDebugEnabled() is unchanged (true, as on a PC). '
             '?moddebugconsole also prints DEBUG lines to the Console. Source: LAG1\\tools\\lag1-debuglog.js.'}]
json.dump(r270, open(OUT / '280-LAG1-frame-time-logger.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump(r271, open(OUT / '281-LAG1-mod-debug-to-debug-log.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote 280 (%d chars) and 281 (%d chars, region %d chars at %d)' % (len(r270[0]['replacement']), len(replacement), len(region), a))
