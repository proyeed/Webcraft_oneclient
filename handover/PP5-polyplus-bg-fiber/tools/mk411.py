import json, os
Q = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a = '"canBlock()Z"(){return U._bgActiveFiber&&0===U._bgNativeDepth?1:0},'
# The fiber interpreter (Sa, invoke opcodes) sets _bgNativeDepth=1 before it calls a native whose function is not
# marked __waits, so a plain native always saw depth 1 and returned false on every background fiber.
# __waits=true is the same mark Thread.sleep/park/wait natives carry (au()): the interpreter then leaves depth at 0
# for interpreted callers, while compiled callers (_callFound increments depth) still get false, as before.
r = ('"canBlock()Z":(function(){var pp5CanBlock=function(){return U._bgActiveFiber&&0===U._bgNativeDepth?1:0};'
     'pp5CanBlock.__waits=!0;return pp5CanBlock})(),')
json.dump([{"id": "PP5-411-canblock-reads-fiber-depth",
            "why": "PP5: BrowserFetch.canBlock() (NET1 recipe 280) ran as a plain native, and the fiber interpreter sets _bgNativeDepth=1 before every plain native call, so it returned false on Dispatchers.IO worker fibers too and every PolyPlus Ktor call threw 'was started on the render thread'. Mark it __waits like Thread.sleep, so it reads the caller's real depth.",
            "target": "jvm:js_translator.js", "anchor": a, "replacement": r}],
          open(os.path.join(Q, 'recipes', '411-PP5-canblock-reads-fiber-depth.json'), 'w', encoding='utf-8'), indent=1)
