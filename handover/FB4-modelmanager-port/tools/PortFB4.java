// FB4 port writer: changes only the `method` selectors of six injector annotations in Fabric API's
// fabric-model-loading-api-v1 ModelManagerMixin so they fit Webcraft 26.3's port ModelManager, whose reload(...)
// delegates the whole Mojang body to web263Reload(SharedState, Executor, CompletableFuture<EntityModelSet>,
// PreparationBarrier, Executor). `at`, ordinals, index and every handler body stay byte-for-byte the same.
// onHeadReload stays on reload HEAD (its handler takes reload's 4 args; web263Reload has 5).
// usage: java -cp mixin-classes-mf.jar;cls PortFB4 good|broken-desc|broken-reset|broken-ordinal IN.class OUT.class
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

public class PortFB4 {
	static final String WEB263 = "web263Reload(Lnet/minecraft/server/packs/resources/PreparableReloadListener$SharedState;Ljava/util/concurrent/Executor;Ljava/util/concurrent/CompletableFuture;Lnet/minecraft/server/packs/resources/PreparableReloadListener$PreparationBarrier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;";
	static final Set<String> INVOKE_HOOKS = Set.of("hookModels", "hookBlockStateModels", "hookItemModels", "hookModelCollect", "hookModelBaking");

	public static void main(String[] a) throws Exception {
		String mode = a[0];
		ClassNode node = new ClassNode();
		new ClassReader(Files.readAllBytes(Paths.get(a[1]))).accept(node, 0);
		int changed = 0;
		for (MethodNode m : node.methods) {
			boolean invokeHook = INVOKE_HOOKS.contains(m.name), reset = m.name.equals("resetEventDispatcherFuture");
			if (!invokeHook && !reset) continue;
			AnnotationNode an = injector(m);
			if (!List.of("reload").equals(get(an, "method"))) throw new IllegalStateException(m.name + " method=" + get(an, "method"));
			List<String> sel;
			if (invokeHook) {
				// The five INVOKE hooks keep "reload" as a 2nd selector (as INJ1 did): the port's reload has none of
				// their target calls (loadBlockModels, loadBlockStates, scheduleLoad, thenApplyAsync, thenComposeAsync),
				// so it adds nothing there, and it keeps them on Mojang's reload if another mod ever forces that body back.
				sel = new ArrayList<>(List.of(WEB263, "reload"));
			} else {
				// RETURN only on web263Reload: on the port's reload it would wrap the lazy path's barrier future, null
				// eventDispatcherFuture at the title screen and make the deferred bake's hookModels NPE.
				sel = new ArrayList<>(List.of(WEB263));
			}
			if (mode.equals("broken-desc")) sel = new ArrayList<>(List.of(WEB263.replace(")Ljava/util/concurrent/CompletableFuture;", ")V")));
			if (mode.equals("broken-reset") && reset) sel = new ArrayList<>(List.of("reload"));
			set(an, "method", sel);
			if (mode.equals("broken-ordinal") && m.name.equals("hookModelCollect")) {
				AnnotationNode at = (AnnotationNode) get(an, "at");
				set(at, "ordinal", 1); // web263Reload's 2nd thenApplyAsync is buildModelGroups, the wrong task
			}
			changed++;
		}
		if (changed != 6) throw new IllegalStateException("changed " + changed);
		ClassWriter w = new ClassWriter(0);
		node.accept(w);
		Files.write(Paths.get(a[2]), w.toByteArray());
		System.out.println("wrote " + a[2] + " mode=" + mode + " changed=" + changed);
	}

	static AnnotationNode injector(MethodNode m) {
		for (AnnotationNode an : m.visibleAnnotations)
			if (an.desc.startsWith("Lorg/spongepowered/asm/mixin/injection/") || an.desc.startsWith("Lcom/llamalad7/mixinextras/injector/")) return an;
		throw new IllegalStateException("no injector on " + m.name);
	}

	static Object get(AnnotationNode an, String key) {
		for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals(key)) return an.values.get(i + 1);
		throw new IllegalStateException("no " + key);
	}

	static void set(AnnotationNode an, String key, Object value) {
		for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals(key)) { an.values.set(i + 1, value); return; }
		throw new IllegalStateException("no " + key);
	}
}
