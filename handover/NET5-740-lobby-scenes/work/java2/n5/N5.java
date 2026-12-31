package n5;
import java.util.*;
import java.util.concurrent.*;
import java.util.function.*;

public class N5 {
  /** Minecraft's TracingExecutor: a record Executor that wraps an ExecutorService */
  public record Tracing(ExecutorService service) implements Executor {
    public void execute(Runnable r) { service.execute(r); }
  }
  static final ExecutorService POOL = Executors.newCachedThreadPool();
  static final Tracing BG = new Tracing(POOL);

  static String part(String s) { return s + "!"; }

  // RegistryDataLoader.load shape: supplyAsync(() -> allOf(...).thenApplyAsync(f, ex), ex).thenCompose(f -> f)
  static final ScopedValue<Boolean> IS_SERVER = ScopedValue.newInstance();
  /** fabric-registry-sync RegistryDataLoaderMixin: @ModifyArg wraps supplyAsync's Supplier in ScopedValue.where(IS_SERVER, b).call(s::get) */
  static <T> Supplier<T> fabricWrap(Supplier<T> s) { boolean b = IS_SERVER.orElse(false); return () -> { try { return ScopedValue.where(IS_SERVER, b).call(s::get); } catch (RuntimeException e) { throw e; } }; }
  public static CompletableFuture<String> rdlFabric(Executor ex) {
    List<String> names = List.of("a", "b", "c");
    return CompletableFuture.supplyAsync(fabricWrap(() -> {
      CompletableFuture<?>[] fs = new CompletableFuture<?>[names.size()];
      Map<String, String> out = new ConcurrentHashMap<>();
      for (int i = 0; i < fs.length; i++) { String n = names.get(i); fs[i] = CompletableFuture.runAsync(() -> out.put(n, part(n)), ex); }
      return CompletableFuture.allOf(fs).thenApplyAsync(v -> "rdlF:" + out.size(), ex);
    }), ex).thenCompose(f -> f);
  }
  public static CompletableFuture<String> rdl(Executor ex) {
    List<String> names = List.of("a", "b", "c");
    return CompletableFuture.supplyAsync(() -> {
      CompletableFuture<?>[] fs = new CompletableFuture<?>[names.size()];
      Map<String, String> out = new ConcurrentHashMap<>();
      for (int i = 0; i < fs.length; i++) { String n = names.get(i); fs[i] = CompletableFuture.runAsync(() -> out.put(n, part(n)), ex); }
      return CompletableFuture.allOf(fs).thenApplyAsync(v -> new TreeMap<>(out).toString(), ex);
    }, ex).thenCompose(f -> f);
  }
  // SimplePreparableReloadListener shape: supplyAsync(prepare, ex).thenCompose(barrier::wait).thenAcceptAsync(apply, main)
  interface Barrier { <T> CompletableFuture<T> waitFor(T t); }
  public static CompletableFuture<String> reload(Executor ex) {
    CompletableFuture<Object> all = new CompletableFuture<>();
    Barrier barrier = new Barrier() { public <T> CompletableFuture<T> waitFor(T t) { ex.execute(() -> all.complete("u")); return all.thenCombine(CompletableFuture.completedFuture(1), (a, b) -> t); } };
    StringBuilder sb = new StringBuilder();
    return CompletableFuture.supplyAsync(() -> "prepared", ex).thenCompose(barrier::waitFor).thenAcceptAsync(v -> sb.append("applied:").append(v), ex).thenApply(v -> sb.toString());
  }
  static String fetch(String u) throws Exception { java.net.HttpURLConnection c = (java.net.HttpURLConnection) new java.net.URL(u).openConnection(); try (java.io.InputStream in = c.getInputStream()) { return "bytes:" + in.readAllBytes().length; } }
  static volatile String netA = "pending", netB = "pending", netC = "pending";
  static Future<?> fa; static CompletableFuture<Void> fb; static CompletableFuture<String> fc;
  /** NET3 case: ExecutorService.submit(Runnable lambda reaching getInputStream); NET4 cases: runAsync / supplyAsync(pool) */
  public static String startNet(String base) {
    fa = POOL.submit(() -> { try { netA = fetch(base + "/slow"); } catch (Exception e) { netA = "err " + e; } });
    fb = CompletableFuture.runAsync(() -> { try { netB = fetch(base + "/slow2"); } catch (Exception e) { netB = "err " + e; } });
    fc = CompletableFuture.supplyAsync(() -> { try { return fetch(base + "/slow3"); } catch (Exception e) { return "err " + e; } }, POOL).thenCompose(s -> CompletableFuture.completedFuture(s + "+composed"));
    return "started " + fa.isDone() + " " + fb.isDone() + " " + fc.isDone();
  }
  public static String netResult() { return "A=" + netA + " B=" + netB + " C=" + (fc.isDone() ? fc.join() : "pending") + " doneA=" + fa.isDone() + " doneB=" + fb.isDone(); }
  static final String[] inFiber = new String[6];
  /** the PolyPlus scene loader shape: supplyAsync(sceneLoad, ioPool) where sceneLoad does the RegistryDataLoader chain and join() */
  public static String startInFiber() {
    for (int m = 0; m < 3; m++) { final int mm = m; inFiber[m] = "pending";
      CompletableFuture.supplyAsync(() -> go(mm), BG).whenComplete((v, t) -> inFiber[mm] = t != null ? "threw " + t : v); }
    for (int m = 0; m < 3; m++) { final int mm = m; inFiber[3 + m] = "pending"; POOL.execute(() -> inFiber[3 + mm] = go(mm)); }
    return "queued";
  }
  public static String inFiberResult() { return String.join(" || ", inFiber); }
  public static String go(int mode) {
    Executor ex = mode == 0 ? BG : mode == 1 ? POOL : ForkJoinPool.commonPool();
    StringBuilder r = new StringBuilder();
    try { r.append("rdl=").append(rdl(ex).join()); } catch (Throwable t) { r.append("rdl threw ").append(t); }
    try { r.append(" rdlFabric=").append(rdlFabric(ex).join()); } catch (Throwable t) { r.append(" rdlFabric threw ").append(t); }
    try { r.append(" reload=").append(reload(ex).join()); } catch (Throwable t) { r.append(" reload threw ").append(t); }
    try { r.append(" sup=").append(CompletableFuture.supplyAsync(() -> "v", ex).thenApply(s -> s + "w").join()); } catch (Throwable t) { r.append(" sup threw ").append(t); }
    return r.toString();
  }
}



