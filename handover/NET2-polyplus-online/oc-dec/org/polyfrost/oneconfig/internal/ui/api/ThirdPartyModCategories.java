/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  androidx.compose.runtime.IntState
 *  androidx.compose.runtime.MutableIntState
 *  androidx.compose.runtime.SnapshotIntStateKt
 *  androidx.compose.runtime.internal.StabilityInferred
 *  com.google.gson.JsonArray
 *  com.google.gson.JsonElement
 *  com.google.gson.JsonObject
 *  kotlin.Metadata
 *  kotlin.Pair
 *  kotlin.TuplesKt
 *  kotlin.collections.MapsKt
 *  kotlin.jvm.JvmField
 *  kotlin.jvm.internal.Intrinsics
 *  kotlin.jvm.internal.SourceDebugExtension
 *  kotlin.sequences.Sequence
 *  kotlin.sequences.SequencesKt
 *  kotlin.text.StringsKt
 *  org.apache.logging.log4j.LogManager
 *  org.apache.logging.log4j.Logger
 *  org.jetbrains.annotations.NotNull
 *  org.jetbrains.annotations.Nullable
 *  org.polyfrost.oneconfig.api.config.v1.Config$Category
 *  org.polyfrost.oneconfig.api.platform.v1.ModInfo
 *  org.polyfrost.oneconfig.utils.v1.JsonUtils
 */
package org.polyfrost.oneconfig.internal.ui.api;

import androidx.compose.runtime.IntState;
import androidx.compose.runtime.MutableIntState;
import androidx.compose.runtime.SnapshotIntStateKt;
import androidx.compose.runtime.internal.StabilityInferred;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import kotlin.Metadata;
import kotlin.Pair;
import kotlin.TuplesKt;
import kotlin.collections.MapsKt;
import kotlin.jvm.JvmField;
import kotlin.jvm.internal.Intrinsics;
import kotlin.jvm.internal.SourceDebugExtension;
import kotlin.sequences.Sequence;
import kotlin.sequences.SequencesKt;
import kotlin.text.StringsKt;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;
import org.polyfrost.oneconfig.api.config.v1.Config;
import org.polyfrost.oneconfig.api.platform.v1.ModInfo;
import org.polyfrost.oneconfig.utils.v1.JsonUtils;

@Metadata(mv={2, 4, 0}, k=1, xi=48, d1={"\u0000N\n\u0002\u0018\u0002\n\u0002\u0010\u0000\n\u0002\b\u0003\n\u0002\u0010\u000e\n\u0000\n\u0002\u0018\u0002\n\u0002\b\u0002\n\u0002\u0010$\n\u0002\u0018\u0002\n\u0000\n\u0002\u0010\u000b\n\u0000\n\u0002\u0010\b\n\u0002\b\t\n\u0002\u0010\u0002\n\u0002\b\u0003\n\u0002\u0018\u0002\n\u0002\b\u0002\n\u0002\u0018\u0002\n\u0000\n\u0002\u0018\u0002\n\u0000\b\u00c7\u0002\u0018\u00002\u00020\u0001B\t\b\u0002\u00a2\u0006\u0004\b\u0002\u0010\u0003J\u0006\u0010\u0018\u001a\u00020\u0019J\u001c\u0010\u001a\u001a\u0004\u0018\u00010\u000b2\b\u0010\u001b\u001a\u0004\u0018\u00010\u00052\b\u0010\u001c\u001a\u0004\u0018\u00010\u001dJ\u001c\u0010\u001e\u001a\u000e\u0012\u0004\u0012\u00020\u0005\u0012\u0004\u0012\u00020\u000b0\n2\u0006\u0010\u001f\u001a\u00020 H\u0002R\u000e\u0010\u0004\u001a\u00020\u0005X\u0082T\u00a2\u0006\u0002\n\u0000R\u0016\u0010\u0006\u001a\n \b*\u0004\u0018\u00010\u00070\u0007X\u0082\u0004\u00a2\u0006\u0002\n\u0000R\u001a\u0010\t\u001a\u000e\u0012\u0004\u0012\u00020\u0005\u0012\u0004\u0012\u00020\u000b0\nX\u0082\u000e\u00a2\u0006\u0002\n\u0000R\u000e\u0010\f\u001a\u00020\rX\u0082\u000e\u00a2\u0006\u0002\n\u0000R+\u0010\u0010\u001a\u00020\u000f2\u0006\u0010\u000e\u001a\u00020\u000f8F@BX\u0086\u008e\u0002\u00a2\u0006\u0012\n\u0004\b\u0015\u0010\u0016\u001a\u0004\b\u0011\u0010\u0012\"\u0004\b\u0013\u0010\u0014R\"\u0010\u0017\u001a\u0016\u0012\u0004\u0012\u00020\u0005\u0012\f\u0012\n \b*\u0004\u0018\u00010\u000b0\u000b0\nX\u0082\u0004\u00a2\u0006\u0002\n\u0000\u00ca\u0001\f\b\"\u0012\b\b#\u0012\u0004\b\u0003\u0010\u0002\u00a8\u0006!"}, d2={"Lorg/polyfrost/oneconfig/internal/ui/api/ThirdPartyModCategories;", "", "<init>", "()V", "URL", "", "LOGGER", "Lorg/apache/logging/log4j/Logger;", "kotlin.jvm.PlatformType", "byId", "", "Lorg/polyfrost/oneconfig/api/config/v1/Config$Category;", "initialized", "", "<set-?>", "", "revision", "getRevision", "()I", "setRevision", "(I)V", "revision$delegate", "Landroidx/compose/runtime/MutableIntState;", "categories", "init", "", "categoryFor", "id", "modInfo", "Lorg/polyfrost/oneconfig/api/platform/v1/ModInfo;", "parse", "root", "Lcom/google/gson/JsonObject;", "internal", "Landroidx/compose/runtime/internal/StabilityInferred;", "parameters"})
@StabilityInferred(parameters=1)
@SourceDebugExtension(value={"SMAP\nThirdPartyModCategories.kt\nKotlin\n*S Kotlin\n*F\n+ 1 ThirdPartyModCategories.kt\norg/polyfrost/oneconfig/internal/ui/api/ThirdPartyModCategories\n+ 2 SnapshotIntState.kt\nandroidx/compose/runtime/SnapshotIntStateKt__SnapshotIntStateKt\n+ 3 fake.kt\nkotlin/jvm/internal/FakeKt\n+ 4 _Maps.kt\nkotlin/collections/MapsKt___MapsKt\n+ 5 _Collections.kt\nkotlin/collections/CollectionsKt___CollectionsKt\n*L\n1#1,67:1\n78#2:68\n111#2,2:69\n1#3:71\n1#3:84\n221#4:72\n222#4:89\n1801#5,10:73\n2199#5:83\n2200#5:85\n1811#5:86\n2199#5,2:87\n*S KotlinDebug\n*F\n+ 1 ThirdPartyModCategories.kt\norg/polyfrost/oneconfig/internal/ui/api/ThirdPartyModCategories\n*L\n23#1:68\n23#1:69,2\n61#1:84\n55#1:72\n55#1:89\n61#1:73,10\n61#1:83\n61#1:85\n61#1:86\n62#1:87,2\n*E\n"})
public final class ThirdPartyModCategories {
    @NotNull
    public static final ThirdPartyModCategories INSTANCE = new ThirdPartyModCategories();
    @NotNull
    private static final String URL = "https://data-v2.polyfrost.org/oneconfig/third-party-mod-categories.json";
    private static final Logger LOGGER = LogManager.getLogger((String)"OneConfig/ThirdPartyModCategories");
    @NotNull
    private static volatile Map<String, Config.Category> byId = MapsKt.emptyMap();
    private static volatile boolean initialized;
    @NotNull
    private static final MutableIntState revision$delegate;
    @NotNull
    private static final Map<String, Config.Category> categories;
    @JvmField
    public static final int $stable;

    private ThirdPartyModCategories() {
    }

    /*
     * WARNING - void declaration
     */
    public final int getRevision() {
        void $this$getValue$iv;
        IntState intState = (IntState)revision$delegate;
        ThirdPartyModCategories thirdPartyModCategories = this;
        Object property$iv = null;
        boolean $i$f$getValue = false;
        return $this$getValue$iv.getIntValue();
    }

    /*
     * WARNING - void declaration
     */
    private final void setRevision(int n) {
        void $this$setValue$iv;
        MutableIntState mutableIntState = revision$delegate;
        ThirdPartyModCategories thirdPartyModCategories = this;
        Object var4_4 = null;
        int value$iv = n;
        boolean $i$f$setValue = false;
        $this$setValue$iv.setIntValue(value$iv);
    }

    public final void init() {
        if (initialized) {
            return;
        }
        initialized = true;
        JsonUtils.parseFromUrlAsync((String)URL, ThirdPartyModCategories::init$lambda$0);
    }

    @Nullable
    public final Config.Category categoryFor(@Nullable String id, @Nullable ModInfo modInfo) {
        Config.Category category;
        block1: {
            Sequence sequence = new String[4];
            sequence[0] = id;
            String string = id;
            sequence[1] = string != null ? StringsKt.removeSuffix((String)string, (CharSequence)".json") : null;
            ModInfo modInfo2 = modInfo;
            sequence[2] = modInfo2 != null ? modInfo2.getId() : null;
            Object object = modInfo;
            sequence[3] = object != null && (object = object.getId()) != null ? StringsKt.removeSuffix((String)object, (CharSequence)".json") : null;
            sequence = SequencesKt.map((Sequence)SequencesKt.filterNotNull((Sequence)SequencesKt.sequenceOf((Object[])sequence)), ThirdPartyModCategories::categoryFor$lambda$0);
            Map<String, Config.Category> map = byId;
            for (String p0 : sequence) {
                boolean bl = false;
                Config.Category category2 = map.get(p0);
                if (category2 == null) continue;
                category = category2;
                break block1;
            }
            category = null;
        }
        return category;
    }

    /*
     * WARNING - void declaration
     */
    private final Map<String, Config.Category> parse(JsonObject root) {
        LinkedHashMap result = new LinkedHashMap();
        Map<String, Config.Category> $this$forEach$iv = categories;
        boolean $i$f$forEach = false;
        Iterator<Map.Entry<String, Config.Category>> iterator = $this$forEach$iv.entrySet().iterator();
        while (iterator.hasNext()) {
            void $this$forEach$iv2;
            void $this$mapNotNullTo$iv$iv;
            Map.Entry<String, Config.Category> element$iv;
            Map.Entry<String, Config.Category> entry = element$iv = iterator.next();
            boolean bl = false;
            String name = entry.getKey();
            Config.Category category = entry.getValue();
            JsonElement ids = root.get(name);
            if (!(ids instanceof JsonArray)) {
                Object[] objectArray = new Object[]{name};
                LOGGER.warn("Missing third-party mod category '{}'", objectArray);
                continue;
            }
            Iterable $this$mapNotNull$iv = (Iterable)ids;
            boolean $i$f$mapNotNull = false;
            Iterable iterable = $this$mapNotNull$iv;
            Collection destination$iv$iv = new ArrayList();
            boolean $i$f$mapNotNullTo = false;
            void $this$forEach$iv$iv$iv = $this$mapNotNullTo$iv$iv;
            boolean $i$f$forEach2 = false;
            Iterator iterator2 = $this$forEach$iv$iv$iv.iterator();
            while (iterator2.hasNext()) {
                String string;
                Object element$iv$iv$iv;
                Object element$iv$iv = element$iv$iv$iv = iterator2.next();
                boolean bl2 = false;
                JsonElement it = (JsonElement)element$iv$iv;
                boolean bl3 = false;
                String string2 = it.getAsString();
                if (string2 != null) {
                    String string3 = string2.toLowerCase(Locale.ROOT);
                    string = string3;
                    Intrinsics.checkNotNullExpressionValue((Object)string3, (String)"toLowerCase(...)");
                } else {
                    string = null;
                }
                if (string == null) continue;
                String it$iv$iv = string;
                boolean bl4 = false;
                destination$iv$iv.add(it$iv$iv);
            }
            $this$mapNotNull$iv = (List)destination$iv$iv;
            boolean $i$f$forEach3 = false;
            for (Object element$iv2 : $this$forEach$iv2) {
                String it = (String)element$iv2;
                boolean bl5 = false;
                ((Map)result).put(it, category);
            }
        }
        return result;
    }

    private static final void init$lambda$0(JsonElement element) {
        Intrinsics.checkNotNullParameter((Object)element, (String)"element");
        JsonObject jsonObject = element.getAsJsonObject();
        Intrinsics.checkNotNullExpressionValue((Object)jsonObject, (String)"getAsJsonObject(...)");
        Map<String, Config.Category> loaded = INSTANCE.parse(jsonObject);
        if (!loaded.isEmpty()) {
            byId = loaded;
            int n = INSTANCE.getRevision();
            INSTANCE.setRevision(n + 1);
        }
    }

    private static final String categoryFor$lambda$0(String it) {
        Intrinsics.checkNotNullParameter((Object)it, (String)"it");
        String string = it.toLowerCase(Locale.ROOT);
        Intrinsics.checkNotNullExpressionValue((Object)string, (String)"toLowerCase(...)");
        return string;
    }

    static {
        revision$delegate = SnapshotIntStateKt.mutableIntStateOf((int)0);
        Pair[] pairArray = new Pair[]{TuplesKt.to((Object)"hypixel", (Object)Config.Category.HYPIXEL), TuplesKt.to((Object)"performance", (Object)Config.Category.PERFORMANCE), TuplesKt.to((Object)"visuals", (Object)Config.Category.VISUALS), TuplesKt.to((Object)"hud", (Object)Config.Category.HUD), TuplesKt.to((Object)"utility", (Object)Config.Category.UTILITY), TuplesKt.to((Object)"qol", (Object)Config.Category.QOL)};
        categories = MapsKt.mapOf((Pair[])pairArray);
    }
}
