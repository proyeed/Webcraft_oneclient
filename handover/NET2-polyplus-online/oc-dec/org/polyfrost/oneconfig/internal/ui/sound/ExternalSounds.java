/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  androidx.compose.runtime.internal.StabilityInferred
 *  com.google.gson.JsonElement
 *  com.google.gson.JsonObject
 *  kotlin.Metadata
 *  kotlin.Result
 *  kotlin.ResultKt
 *  kotlin.Unit
 *  kotlin.collections.ArraysKt
 *  kotlin.io.ByteStreamsKt
 *  kotlin.io.CloseableKt
 *  kotlin.jvm.JvmField
 *  kotlin.jvm.internal.Intrinsics
 *  kotlin.jvm.internal.SourceDebugExtension
 *  kotlin.text.Charsets
 *  kotlin.text.StringsKt
 *  net.minecraft.client.Minecraft
 *  org.apache.logging.log4j.LogManager
 *  org.apache.logging.log4j.Logger
 *  org.jetbrains.annotations.NotNull
 *  org.polyfrost.oneconfig.internal.ui.sound.OneConfigSoundPackSource
 *  org.polyfrost.oneconfig.utils.v1.JsonUtils
 *  org.polyfrost.oneconfig.utils.v1.Multithreading
 */
package org.polyfrost.oneconfig.internal.ui.sound;

import androidx.compose.runtime.internal.StabilityInferred;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.io.Closeable;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.OpenOption;
import java.nio.file.Path;
import java.nio.file.attribute.FileAttribute;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicBoolean;
import kotlin.Metadata;
import kotlin.Result;
import kotlin.ResultKt;
import kotlin.Unit;
import kotlin.collections.ArraysKt;
import kotlin.io.ByteStreamsKt;
import kotlin.io.CloseableKt;
import kotlin.jvm.JvmField;
import kotlin.jvm.internal.Intrinsics;
import kotlin.jvm.internal.SourceDebugExtension;
import kotlin.text.Charsets;
import kotlin.text.StringsKt;
import net.minecraft.client.Minecraft;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.jetbrains.annotations.NotNull;
import org.polyfrost.oneconfig.internal.ui.sound.OneConfigSoundPackSource;
import org.polyfrost.oneconfig.utils.v1.JsonUtils;
import org.polyfrost.oneconfig.utils.v1.Multithreading;
import org.polyfrost.oneconfig.utils.v1.NetworkUtils;

@Metadata(mv={2, 4, 0}, k=1, xi=48, d1={"\u0000<\n\u0002\u0018\u0002\n\u0002\u0010\u0000\n\u0002\b\u0003\n\u0002\u0018\u0002\n\u0002\b\u0002\n\u0002\u0010\u000e\n\u0000\n\u0002\u0018\u0002\n\u0002\b\u0003\n\u0002\u0018\u0002\n\u0000\n\u0002\u0010\u0002\n\u0000\n\u0002\u0010\u000b\n\u0002\b\u0005\n\u0002\u0018\u0002\n\u0000\b\u00c7\u0002\u0018\u00002\u00020\u0001B\t\b\u0002\u00a2\u0006\u0004\b\u0002\u0010\u0003J\u0006\u0010\u000f\u001a\u00020\u0010J\b\u0010\u0011\u001a\u00020\u0012H\u0002J\b\u0010\u0013\u001a\u00020\u0010H\u0002J\u0010\u0010\u0015\u001a\u00020\b2\u0006\u0010\u0016\u001a\u00020\nH\u0002R\u0016\u0010\u0004\u001a\n \u0006*\u0004\u0018\u00010\u00050\u0005X\u0082\u0004\u00a2\u0006\u0002\n\u0000R\u000e\u0010\u0007\u001a\u00020\bX\u0082T\u00a2\u0006\u0002\n\u0000R\u0014\u0010\t\u001a\u00020\n8BX\u0082\u0004\u00a2\u0006\u0006\u001a\u0004\b\u000b\u0010\fR\u000e\u0010\r\u001a\u00020\u000eX\u0082\u0004\u00a2\u0006\u0002\n\u0000R\u000e\u0010\u0014\u001a\u00020\bX\u0082T\u00a2\u0006\u0002\n\u0000\u00ca\u0001\f\b\u0018\u0012\b\b\u0019\u0012\u0004\b\u0003\u0010\u0002\u00a8\u0006\u0017"}, d2={"Lorg/polyfrost/oneconfig/internal/ui/sound/ExternalSounds;", "", "<init>", "()V", "LOGGER", "Lorg/apache/logging/log4j/Logger;", "kotlin.jvm.PlatformType", "MANIFEST", "", "assetsRoot", "Ljava/nio/file/Path;", "getAssetsRoot", "()Ljava/nio/file/Path;", "started", "Ljava/util/concurrent/atomic/AtomicBoolean;", "ensureDownloaded", "", "download", "", "writePackMeta", "PACK_META", "sha1Of", "path", "org.polyfrost.oneconfig:26.2-fabric", "Landroidx/compose/runtime/internal/StabilityInferred;", "parameters"})
@StabilityInferred(parameters=1)
@SourceDebugExtension(value={"SMAP\nExternalSounds.kt\nKotlin\n*S Kotlin\n*F\n+ 1 ExternalSounds.kt\norg/polyfrost/oneconfig/internal/ui/sound/ExternalSounds\n+ 2 fake.kt\nkotlin/jvm/internal/FakeKt\n*L\n1#1,143:1\n1#2:144\n*E\n"})
public final class ExternalSounds {
    @NotNull
    public static final ExternalSounds INSTANCE = new ExternalSounds();
    private static final Logger LOGGER = LogManager.getLogger((String)"OneConfig/Sounds");
    @NotNull
    private static final String MANIFEST = "/assets/oneconfig/sounds/external_sounds.json";
    @NotNull
    private static final AtomicBoolean started = new AtomicBoolean(false);
    @NotNull
    private static final String PACK_META = "{\"pack\":{\"description\":\"OneConfig downloaded sounds\",\"pack_format\":64,\"supported_formats\":{\"min_inclusive\":0,\"max_inclusive\":2147483647},\"min_format\":0,\"max_format\":2147483647}}";
    @JvmField
    public static final int $stable;

    private ExternalSounds() {
    }

    private final Path getAssetsRoot() {
        Path path = OneConfigSoundPackSource.PACK_ROOT.resolve("assets/oneconfig/sounds");
        Intrinsics.checkNotNullExpressionValue((Object)path, (String)"resolve(...)");
        return path;
    }

    public final void ensureDownloaded() {
        if (!started.compareAndSet(false, true)) {
            return;
        }
        try {
            this.writePackMeta();
        }
        catch (Throwable t) {
            LOGGER.warn("Failed to write sound pack metadata", t);
        }
        Multithreading.submit(ExternalSounds::ensureDownloaded$lambda$0);
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    private final boolean download() {
        InputStream inputStream;
        block16: {
            block15: {
                InputStream inputStream2;
                inputStream = this.getClass().getResourceAsStream(MANIFEST);
                if (inputStream == null) break block15;
                Closeable closeable = inputStream;
                Object object = null;
                try {
                    InputStream it = (InputStream)closeable;
                    boolean bl = false;
                    it = JsonUtils.parse((String)new String(ByteStreamsKt.readBytes((InputStream)it), Charsets.UTF_8)).getAsJsonObject();
                    inputStream2 = it;
                }
                catch (Throwable bl) {
                    object = bl;
                    throw bl;
                }
                finally {
                    CloseableKt.closeFinally((Closeable)closeable, (Throwable)object);
                }
                inputStream = inputStream2;
                if (inputStream2 != null) break block16;
            }
            ExternalSounds $this$download_u24lambda_u241 = this;
            boolean bl = false;
            LOGGER.warn("Missing sound manifest /assets/oneconfig/sounds/external_sounds.json");
            return false;
        }
        InputStream manifest = inputStream;
        String baseUrl = manifest.get("baseUrl").getAsString();
        JsonObject files = manifest.getAsJsonObject("files");
        boolean changed = false;
        for (Map.Entry entry : files.entrySet()) {
            Intrinsics.checkNotNull((Object)entry);
            String rel = (String)entry.getKey();
            JsonElement value = (JsonElement)entry.getValue();
            Intrinsics.checkNotNull((Object)value, (String)"null cannot be cast to non-null type com.google.gson.JsonObject");
            JsonObject entry2 = (JsonObject)value;
            String sha1 = entry2.get("sha1").getAsString();
            Path target = this.getAssetsRoot().resolve(rel);
            if (Files.exists(target, new LinkOption[0])) {
                Intrinsics.checkNotNull((Object)target);
                if (StringsKt.equals((String)this.sha1Of(target), (String)sha1, (boolean)true)) continue;
            }
            Files.createDirectories(target.getParent(), new FileAttribute[0]);
            String url = baseUrl + rel;
            LOGGER.info("Downloading sound {} -> {}", (Object)url, (Object)target);
            if (!NetworkUtils.downloadFile(url, target, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36", 30000, false)) {
                LOGGER.warn("Failed to download sound from {}", (Object)url);
                continue;
            }
            Intrinsics.checkNotNull((Object)target);
            if (!StringsKt.equals((String)this.sha1Of(target), (String)sha1, (boolean)true)) {
                Object object;
                LOGGER.warn("Hash mismatch for downloaded sound {}, discarding", (Object)rel);
                ExternalSounds externalSounds = this;
                try {
                    ExternalSounds $this$download_u24lambda_u242 = externalSounds;
                    boolean bl = false;
                    object = Result.constructor-impl((Object)Files.deleteIfExists(target));
                }
                catch (Throwable throwable) {
                    object = Result.constructor-impl((Object)ResultKt.createFailure((Throwable)throwable));
                }
                continue;
            }
            changed = true;
        }
        return changed;
    }

    private final void writePackMeta() {
        Path meta = OneConfigSoundPackSource.PACK_ROOT.resolve("pack.mcmeta");
        Files.createDirectories(meta.getParent(), new FileAttribute[0]);
        byte[] byArray = PACK_META.getBytes(Charsets.UTF_8);
        Intrinsics.checkNotNullExpressionValue((Object)byArray, (String)"getBytes(...)");
        Files.write(meta, byArray, new OpenOption[0]);
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    private final String sha1Of(Path path) {
        MessageDigest digest = MessageDigest.getInstance("SHA-1");
        Closeable closeable = Files.newInputStream(path, new OpenOption[0]);
        Throwable throwable = null;
        try {
            int n;
            InputStream input = (InputStream)closeable;
            boolean bl = false;
            byte[] buf = new byte[8192];
            while ((n = input.read(buf)) >= 0) {
                digest.update(buf, 0, n);
            }
            Unit unit = Unit.INSTANCE;
        }
        catch (Throwable throwable2) {
            throwable = throwable2;
            throw throwable2;
        }
        finally {
            CloseableKt.closeFinally((Closeable)closeable, (Throwable)throwable);
        }
        byte[] byArray = digest.digest();
        Intrinsics.checkNotNullExpressionValue((Object)byArray, (String)"digest(...)");
        return ArraysKt.joinToString$default((byte[])byArray, (CharSequence)"", null, null, (int)0, null, ExternalSounds::sha1Of$lambda$1, (int)30, null);
    }

    private static final void ensureDownloaded$lambda$0$0(Minecraft $mc) {
        try {
            CompletableFuture completableFuture = $mc.reloadResourcePacks();
            Intrinsics.checkNotNull((Object)completableFuture);
        }
        catch (Throwable t) {
            LOGGER.warn("Failed to reload resources after downloading sounds", t);
        }
    }

    private static final void ensureDownloaded$lambda$0() {
        try {
            boolean changed = INSTANCE.download();
            if (changed) {
                Minecraft minecraft = Minecraft.getInstance();
                Intrinsics.checkNotNullExpressionValue((Object)minecraft, (String)"getInstance(...)");
                Minecraft mc = minecraft;
                mc.execute(() -> ExternalSounds.ensureDownloaded$lambda$0$0(mc));
            }
        }
        catch (Throwable t) {
            LOGGER.warn("Failed to prepare downloaded sounds", t);
        }
    }

    private static final CharSequence sha1Of$lambda$1(byte it) {
        String string = "%02x";
        Object[] objectArray = new Object[]{it};
        String string2 = String.format(string, Arrays.copyOf(objectArray, objectArray.length));
        Intrinsics.checkNotNullExpressionValue((Object)string2, (String)"format(...)");
        return string2;
    }
}
