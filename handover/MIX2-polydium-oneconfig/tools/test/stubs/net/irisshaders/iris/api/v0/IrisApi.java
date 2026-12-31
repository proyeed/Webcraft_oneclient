package net.irisshaders.iris.api.v0;
/** MIX2 test stub: only what MainClearCompat$Iris.packInUse calls. */
public interface IrisApi {
    static IrisApi getInstance() { return () -> Boolean.getBoolean("mix2.pack"); }
    boolean isShaderPackInUse();
}
