package com.ishland.flowsched.executor;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

// W3 port (C2ME base, flowsched worker). C2ME's worker takes a permit, then spins on pollTasks() with
// Thread.onSpinWait() until the task it was woken for shows up: on a JVM the other threads (the scheduler thread
// "c2me-sched", the main thread, the storage threads) keep running in parallel while it spins. In Webcraft every Java
// thread of the server realm is a fiber on one JS thread, onSpinWait() is a no-op, and the spinning worker never hands
// the realm back, so "c2me-sched" (which holds the tasks that feed this queue) never runs and world creation stops
// after "Selecting global world spawn..." (W3 runs s1b-s1d: c2me-sched RUNNABLE with 3 queued tasks, worker-0 spinning
// in BucketTaskPriorityQueue.dequeue). The browser's equivalent of a spin-wait hint is a fiber yield: Thread.yield()
// in Webcraft switches to the next runnable fiber. The loop, its exit conditions and the task order are C2ME's.
public class WorkerThread extends Thread {
   private static final Logger LOGGER = LoggerFactory.getLogger("FlowSched Executor Worker Thread");
   private final ExecutorManager executorManager;
   private final Runnable threadPrologue;
   private volatile boolean shutdown = false;

   public WorkerThread(ExecutorManager executorManager, Runnable threadPrologue) {
      this.executorManager = executorManager;
      this.threadPrologue = threadPrologue;
   }

   @Override
   public void run() {
      if (this.threadPrologue != null) {
         try {
            this.threadPrologue.run();
         } catch (Throwable t) {
            LOGGER.error("Error in threadPrologue", t);
         }
      }

      while (true) {
         this.executorManager.waitObj.acquireUninterruptibly();
         if (this.shutdown) {
            return;
         }

         while (!this.shutdown && !this.pollTasks()) {
            Thread.onSpinWait();
            Thread.yield();
         }
      }
   }

   private boolean pollTasks() {
      Task task = this.executorManager.doDequeueFIFO();
      if (task == null) {
         return false;
      }

      if (task == Task.TOMBSTONE) {
         return true;
      }

      boolean p0 = task.polledAtPriority == 0;
      if (p0) {
         this.executorManager.p0Workers.incrementAndGet();
      }

      try {
         this.executorManager.executeTask0(task);
      } finally {
         if (p0) {
            this.executorManager.p0Workers.decrementAndGet();
         }
      }

      return true;
   }

   public void shutdown() {
      this.shutdown = true;
   }
}
