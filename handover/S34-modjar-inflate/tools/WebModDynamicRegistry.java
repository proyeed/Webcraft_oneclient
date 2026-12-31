package net.minecraft.client.web.mods;

/**
 * Desktop stand-in so ModJarInspector.java compiles with javac alone. These lookups are used only by
 * the datapack/resource-pack extraction code, not by inspect() or extractBlockstateProperties(), which
 * is what S34 runs; old and new ModJarInspector are compiled against this same file.
 */
final class WebModDynamicRegistry {
	/** Run prints this: it must stay 0 on the S34 path. */
	static int calls;

	private WebModDynamicRegistry() {
	}

	static boolean isValidBlockStatePropertyValue(final String b, final String p, final String v) { calls++; return false; }
	static boolean isRegisteredBlockId(final String id) { calls++; return false; }
	static boolean isRegisteredItemId(final String id) { calls++; return false; }
	static boolean isRegisteredSoundId(final String id) { calls++; return false; }
	static boolean isRegisteredFluidId(final String id) { calls++; return false; }
	static boolean isRegisteredEntityId(final String id) { calls++; return false; }
	static boolean isRegisteredAttributeId(final String id) { calls++; return false; }
	static boolean isRegisteredIdForTagRegistry(final String r, final String id) { calls++; return false; }
	static boolean isKnownDataComponentType(final String id) { calls++; return false; }
	static boolean isKnownPotion(final String id) { calls++; return false; }
	static boolean isKnownMobEffect(final String id) { calls++; return false; }
	static boolean isKnownContextIntProviderType(final String id) { calls++; return false; }
	static boolean isKnownContextFloatProviderType(final String id) { calls++; return false; }
	static boolean isKnownLootConditionType(final String id) { calls++; return false; }
}
