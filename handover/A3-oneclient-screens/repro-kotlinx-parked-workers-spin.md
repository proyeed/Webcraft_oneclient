# kotlinx CoroutineScheduler.parkedWorkersStackPop spin (140 jars): what is known (A3, 2026-12-25 22:30 PST)

## Observed
- `kotlinx.coroutines.scheduling.CoroutineScheduler.parkedWorkersStackPop()` loops until Webcraft's loop budget stops it:
  `[EaglerJvmTranslator] loop in kotlinx.coroutines.scheduling.CoroutineScheduler.parkedWorkersStackPop()... ran 12091 ms (7518886 back-edges); aborted, later runs are capped`,
  then `RuntimeException: JVM loop time budget exceeded ...`, and that frame fails (`frame attempt 46 failed`).
- Runs: `WORK\webcraft-A2\logs\all10.log` line 6927 (build `OUT\A2-all9.html`) and `logs\all13.log` line 6963 (`OUT\A2-all13.html`). Both had 140 jars and stood on PolyPlus's onboarding card (OneConfig's YACL-Compat wrappers were being generated just before).
- No spin in any later run: all11, all12, all14 to all20, and all 6-jar runs (a3c3, a3c5, a3m1). That is 2 hits in about 10 runs with 140 jars, so it depends on timing.
- The code runs in Webcraft's translated (mod) JVM. The stack is `eval at nn`, the translator's bytecode compiler.

## The loop (kotlinx-coroutines-core-jvm 1.11.0, decompiled)
`C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src\_embedded\kotlinx-coroutines-core-jvm-1.11.0--14f5a46b344a\src\kotlinx\coroutines\scheduling\CoroutineScheduler.java` line 241:
```
do { top = FU.get(this); index = (int)(top & 0x1FFFFF); worker = workers.get(index); if (worker == null) return null;
     updVersion = top + 0x200000 & -0x200000; updIndex = parkedWorkersStackNextIndex(worker);
} while (updIndex < 0 || !FU.compareAndSet(this, top, updVersion | updIndex));
```
On one thread it can only go round forever in two cases:
1. `parkedWorkersStackNextIndex(worker)` returns -1, which means the top worker's `nextParkedWorker` is `NOT_IN_STACK`. On a real JVM that is a short state another thread clears. Here no other thread runs inside the loop.
2. `AtomicLongFieldUpdater.compareAndSet` keeps failing even though `top` was just read. That would happen if the stored long and the read long differ in representation (Number vs BigInt).

## Not done
- I did not change kotlinx. The brief allows changing it only to port a 26.2/JDK difference, and none is proven yet.
- No runtime fix yet. The next step is a trace run: a diagnostic recipe in `recipes-diag\`, kept out of real builds, that logs `top`, `index`, `typeof top`, the worker's `nextParkedWorker === NOT_IN_STACK` and the CAS result on the first 50 iterations. It needs a 140-jar run that hits the spin, and the 2-in-10 hit rate makes that costly.
- Webcraft parks background threads with `LockSupport.park*` -> `bl(ms, timed)` and `unpark` -> `Z._bgUnparkThread` (js_translator.js). If the worker that pushed itself was never really started, case 1 fits. That has not been checked.
