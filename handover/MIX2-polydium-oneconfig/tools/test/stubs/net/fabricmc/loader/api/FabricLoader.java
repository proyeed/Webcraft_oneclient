package net.fabricmc.loader.api;
/** MIX2 test stub: only what MainClearCompat's static init calls. */
public interface FabricLoader {
    static FabricLoader getInstance() { return id -> "iris".equals(id) && Boolean.getBoolean("mix2.iris"); }
    boolean isModLoaded(String id);
}
