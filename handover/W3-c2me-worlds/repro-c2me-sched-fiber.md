# Repro: C2ME's `c2me-sched` thread (a Thread subclass) stops making progress in its first loop iteration

For the world-loading task (engine side), from task W3. Test-only build, nothing here ships.

## Build and jars

- HTML: `C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs\W3-s1g-slot2.html` = beta.70 + D's ports + E's recipes
  030 / 031 / 032 (by path, read-only) + W3's shipped entries (`entries\all-entries.json`) + one TEST-ONLY probe entry:
  `ports\src-probe\com\ishland\c2me\base\common\scheduler\SingleThreadExecutor.java` (C2ME's class, logic unchanged,
  `[W3-PROBE]` counters on stdout). Built by `tools\s1g-inner.ps1` from `entries-build\s1g\all.json`.
- Jars: `subsets\c2me-only.json` = c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar (all modules) + zconfig.
- Drive: `logs\drive-s1g.cmd` (create a world with seed -896190203255285755, then wait on LevelLoadingScreen).

## What the log shows (`logs\drive-s1g-slot2.out.console`)

```
 3.7 [W3-PROBE] c2me-sched run start loops=0 waits=0 ... size=0 queue=java.util.concurrent.ConcurrentLinkedQueue thread=c2me-sched
16.4 [W3-PROBE] c2me-sched run start loops=0 waits=0 ... thread=c2me-sched          (second instance, after the mod reload)
98.2 [INFO] minecraft - Selecting global world spawn...
98.5 [W3-PROBE] c2me-sched execute wasEmpty=true  loops=1 waits=0 wakes=0 ran=0 ... size=1 thread=Render thread
98.5 [W3-PROBE] c2me-sched execute wasEmpty=false loops=1 waits=0 wakes=0 ran=0 ... size=2 thread=Render thread
(nothing more from c2me-sched for the next 100 s; the world stays on LevelLoadingScreen)
```

`run()` is:

```
probe("run start");
while (true) {
   loops++;
   if ((loops & (loops - 1)) == 0) probe("loop");   // loops == 1 -> prints "loop"
   if (!pollTasks()) { ... synchronized (sync) { if (size == 0 && !shutdown) { waits++; sync.wait(); wakes++; ... } } }
}
```

`loops` reached 1, but "loop" was never printed, `waits` stayed 0 and no task ran (`ran=0`), in both instances, for
about 80 s after start and 100 s after the tasks were queued. So the `c2me-sched` fiber did not get past its first
statement after `loops++` in all that time. The s1d / s1f stack dumps with C2ME's own class (`logs\s1d-stack1.json`,
`logs\s1f-stack1.json`) show this fiber as `RUNNABLE` with 3 queued tasks that never run.

Other C2ME fibers at the same time: `c2me-worker-0` RUNNABLE (flowsched worker; W3 port makes its spin call
`Thread.yield()`), `c2me-urgent` RUNNABLE, three `C2ME Storage` WAITING. Server thread ("Render thread") inside
`ServerChunkCache.getChunk -> managedBlock`, waiting for the spawn chunk, which needs c2me-sched's tasks.

## Suspect (engine)

A fiber that is RUNNABLE but whose Java code makes no progress: either `stepBackgroundThreads`
(js_translator.js @2933542, round-robin with a 1-2.5 ms budget) never resumes it, or resuming it after a preemption
(instruction budget) inside `probe()` / string concatenation does not continue. Not a monitor: Webcraft monitors are
counters (`_monEnter` / `_monExit` @2926852) and never block.

## Note on the run itself

Both s1g browsers closed when task A's run released its slot (18:16:51 and 18:32:04, see locks\lock-events.log);
the second one still logged 100 s on LevelLoadingScreen before that, which is the data above.
