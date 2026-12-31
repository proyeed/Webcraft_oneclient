"""manual_ports.py: the 2 recipes srcport cannot carry (targets without a source file in the same form).
S1-040 (boot:4 = minecraft-web-shell.js, whose minified form differs by 3 bytes from the boot slot) and
S2-070 (runtime.js = TeaVM's runtime, patched as text in gradle/web263/wasm-runtime-patch.gradle.kts like U1/E's runtime recipes)."""
import os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = os.path.join(B, os.environ.get('B88_WT', 'src-b88'))
def edit(rel, old, new, count=1):
    p = os.path.join(W, rel); s = open(p, encoding='utf-8', newline='').read()
    if new in s: print('already', rel); return
    assert s.count(old) == count, (rel, s.count(old)); s = s.replace(old, new)
    open(p, 'w', encoding='utf-8', newline='').write(s); print('edited', rel)
# S1-040-first-menu-is-title: with mods, the first frame line may show another menu (OneClient lobby) than TitleScreen;
# the first menu screen with no overlay that is not a loading screen or WebModErrorsScreen also counts as "title".
edit('target_teavm_263/wasm-gc/minecraft-web-shell.js',
     'if (!T.titleSeen && TITLE_RE.test(text)) { T.titleSeen = true; T.mark("title"); }',
     'if (!T.titleSeen && (TITLE_RE.test(text) || (!LOADING_SCREENS.test(text) && / screen=(?!-[ ]|WebModErrorsScreen[ ])\\S+ overlay=- /.test(text)))) { T.titleSeen = true; T.mark("title"); }')
# S2-070-lazy-stack-trace: TeaVM's takeStackTrace() reads Error().stack at once on every Java exception; read it on the
# first getStack() instead, with the Error.prepareStackTrace that was set when the exception was made.
KTS = 'gradle/web263/wasm-runtime-patch.gradle.kts'
anchor = '\t\t\tval exportsLine = "            context.exports = exports;\\n"\n'
block = r'''			// S2-070-lazy-stack-trace: capture the Error now, parse its stack only when getStack() is asked for.
			val takeStackOriginal = """
        takeStackTrace() {
            let stack = new Error().stack;
            let addresses = [];
            for (let line of stack.split("\n")) {
                let match = exceptionFrameRegex.exec(line);
                if (match !== null && match.length >= 2) {
                    let address = parseInt(match[1], 16);
                    addresses.push(address);
                }
            }
            return {
                getStack() {
                    let result;
""".trimStart()
			val takeStackFixed = """
        takeStackTrace() {
            let error = new Error();
            let prepare = Error.prepareStackTrace;
            let lazyAddresses = null;
            function readAddresses() {
                if (lazyAddresses === null) {
                    lazyAddresses = [];
                    let current = Error.prepareStackTrace;
                    let stack;
                    try {
                        Error.prepareStackTrace = prepare;
                        stack = String(error.stack);
                    } finally {
                        Error.prepareStackTrace = current;
                    }
                    for (let line of stack.split("\n")) {
                        let match = exceptionFrameRegex.exec(line);
                        if (match !== null && match.length >= 2) {
                            lazyAddresses.push(parseInt(match[1], 16));
                        }
                    }
                }
                return lazyAddresses;
            }
            return {
                getStack() {
                    let addresses = readAddresses();
                    let result;
""".trimStart()
			val takeStackAt = source.indexOf(takeStackOriginal)
			when {
				source.contains(takeStackFixed) -> Unit
				takeStackAt != source.lastIndexOf(takeStackOriginal) ->
					throw GradleException("TeaVM runtime contains more than one takeStackTrace")
				takeStackAt >= 0 -> source = source.replace(takeStackOriginal, takeStackFixed)
				else -> throw GradleException("TeaVM runtime takeStackTrace changed; update the lazy stack trace patch")
			}
'''
p = os.path.join(W, KTS); s = open(p, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
a = anchor.replace('\n', nl)
if 'S2-070-lazy-stack-trace' not in s:
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, block.replace('\n', nl) + a); open(p, 'w', encoding='utf-8', newline='').write(s); print('edited', KTS)

