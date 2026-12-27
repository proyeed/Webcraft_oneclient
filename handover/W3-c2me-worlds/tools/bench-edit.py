"""One-off edit (W3, 18:55): BytecodeGen's test bench runs one op per call (Webcraft aborts JVM loops after ~12 s)."""
p = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\ports\src\com\ishland\c2me\opts\dfc\common\gen\jvm\BytecodeGen.java'
s = open(p, encoding='utf-8').read()
old_head = '''   private static void benchOps() {
      net.minecraft.world.level.levelgen.densityfunction.SamplerContext ctx = net.minecraft.world.level.levelgen.densityfunction.SamplerContext.EMPTY_UNCACHED;
      StringBuilder keep = new StringBuilder();
      for (String op : BENCH_OPS) {
         try {'''
new_head = '''   // W3 (s2, 18:50): one op per call, so no single JVM loop runs long (Webcraft aborts a loop after about 12 s, and the
   // world's noise leaves cost about 0.15 ms per call); called once when the leaves are collected and then once per
   // compiled tree until every op has run. 1000 calls, best of 3 alternating rounds.
   private static int benchNext;
   private static final StringBuilder BENCH_KEEP = new StringBuilder();

   private static void benchOps() {
      if (benchNext >= BENCH_OPS.length) return;
      String op = BENCH_OPS[benchNext++];
      net.minecraft.world.level.levelgen.densityfunction.SamplerContext ctx = net.minecraft.world.level.levelgen.densityfunction.SamplerContext.EMPTY_UNCACHED;
      StringBuilder keep = BENCH_KEEP;
      {
         try {'''
assert old_head in s; s = s.replace(old_head, new_head)
a = 'for (int r = 0; r < 5; r++) {'
assert s.count(a) >= 1
i = s.index(a, s.index('private static void benchOps'))
s = s[:i] + 'for (int r = 0; r < 3; r++) {' + s[i + len(a):]
b = 'for (int i = 0; i < 4000; i++) {'
i = s.index(b, s.index('private static void benchOps'))
s = s[:i] + 'for (int i = 0; i < 1000; i++) {' + s[i + len(b):]
s = s.replace('us per 4000 sampleValue calls, ratio {}', 'us per 1000 sampleValue calls, ratio {}')
old_tail = '''      LOGGER.info("DFC bench: compiled faster for: {}", keep.toString().trim());
   }'''
new_tail = '''      if (benchNext == BENCH_OPS.length) LOGGER.info("DFC bench: compiled faster for: {}", keep.toString().trim());
   }'''
assert old_tail in s; s = s.replace(old_tail, new_tail)
open(p, 'w', encoding='utf-8').write(s); print('ok')
