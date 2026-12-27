package com.ishland.c2me.base.common.scheduler;

// W3 TEST ONLY (never shipped, never in all-entries.json): C2ME's SingleThreadExecutor, its logic unchanged, with
// counters printed to stdout so a browser run shows whether c2me-sched's loop runs, what poll() returns while size > 0,
// and whether wait() returns. Diagnostic for step 1 (s1f: c2me-sched RUNNABLE at run()@pc60 with 3 queued tasks).
import com.google.common.base.Preconditions;
import io.netty.util.internal.PlatformDependent;
import java.util.Queue;
import java.util.concurrent.Executor;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;


public class SingleThreadExecutor extends Thread implements Executor {
   private final AtomicInteger size = new AtomicInteger();
   public final Queue<Runnable> queue = PlatformDependent.newMpscQueue();
   private final AtomicBoolean shutdown = new AtomicBoolean(false);
   private final Object sync = new Object();
   private long loops, waits, wakes, nullPolls, ran, execs;

   private void probe(String what) {
      System.out.println("[W3-PROBE] c2me-sched " + what + " loops=" + loops + " waits=" + waits + " wakes=" + wakes
         + " ran=" + ran + " nullPollsWithSize=" + nullPolls + " execs=" + execs + " size=" + size.get()
         + " queue.size=" + queue.size() + " queue=" + queue.getClass().getName() + " thread=" + Thread.currentThread().getName());
   }

   @Override
   public void run() {
      probe("run start");
      while (true) {
         loops++;
         if ((loops & (loops - 1)) == 0) probe("loop");
         if (!this.pollTasks()) {
            if (this.shutdown.get()) {
               return;
            }

            synchronized (this.sync) {
               if (this.size.get() == 0 && !this.shutdown.get()) {
                  try {
                     waits++;
                     this.sync.wait();
                     wakes++;
                     if ((wakes & (wakes - 1)) == 0) probe("woke");
                  } catch (InterruptedException var4) {
                  }
               } else if (this.size.get() != 0) {
                  nullPolls++;
                  if ((nullPolls & (nullPolls - 1)) == 0) probe("poll returned null with size > 0");
               }
            }
         }
      }
   }

   private boolean pollTasks() {
      boolean hasWork;
      Runnable task;
      for (hasWork = false; (task = this.queue.poll()) != null; hasWork = true) {
         this.size.decrementAndGet();
         ran++;
         if ((ran & (ran - 1)) == 0) probe("ran task");

         try {
            task.run();
         } catch (Throwable t) {
            t.printStackTrace();
         }
      }

      return hasWork;
   }

   @Override
   public void execute(Runnable command) {
      Preconditions.checkNotNull(command, "command");
      boolean wasEmpty = this.size.getAndIncrement() == 0;
      this.queue.add(command);
      execs++;
      if ((execs & (execs - 1)) == 0) probe("execute wasEmpty=" + wasEmpty);
      if (wasEmpty) {
         synchronized (this.sync) {
            this.sync.notify();
         }
      }
   }

   public void shutdown() {
      this.shutdown.set(true);
      synchronized (this.sync) {
         this.sync.notify();
      }
   }
}
