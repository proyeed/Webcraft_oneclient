# Which pack mods reference each dormant group's wake API (static: constant-pool references in their classes).
exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
PAT = {
 "registry_alias": ["addAlias"],
 "screen_events": ["net/fabricmc/fabric/api/client/screen/v1/ScreenEvents"],
 "level_render_events": ["net/fabricmc/fabric/api/client/rendering/v1/level/LevelRenderEvents","net/fabricmc/fabric/api/client/rendering/v1/level/LevelExtractionEvents","net/fabricmc/fabric/api/client/rendering/v1/InvalidateRenderStateCallback"],
 "server_tick_events": ["net/fabricmc/fabric/api/event/lifecycle/v1/ServerTickEvents"],
 "item_tooltip": ["net/fabricmc/fabric/api/client/item/v1/ItemTooltipCallback","ComponentTooltipAppenderRegistry","ItemComponentTooltipProviderRegistry"],
 "custom_fluids": ["EntityFluidInteractionRegistry","net/fabricmc/fabric/api/registry/fluid/FluidBehavior"],
 "land_path_type": ["net/fabricmc/fabric/api/registry/LandPathTypeRegistry"],
 "armor_renderer": ["net/fabricmc/fabric/api/client/rendering/v1/ArmorRenderer"],
 "block_tint": ["net/fabricmc/fabric/api/client/rendering/v1/BlockColorRegistry","ColorResolverRegistry"],
 "gui_connected_topo": ["withPrimitiveTopology"],
 "renderer_api": ["net/fabricmc/fabric/api/client/renderer/v1/Renderer","net/fabricmc/fabric/api/client/renderer/v1/mesh/","MeshQuadCollection","CustomUnbakedBlockStateModel"],
 "model_loading": ["net/fabricmc/fabric/api/client/model/loading/v1/ModelLoadingPlugin","PreparableModelLoadingPlugin","UnbakedModelDeserializer"],
}
res = defaultdict(set)
for mid, rec in mods.items():
    if mid.startswith("fabric-") or mid in OUT_OF_SCOPE: continue
    z = rec["zip"]
    for n in z.namelist():
        if not n.endswith(".class"): continue
        try: b = z.z.read(n)
        except Exception: continue
        for g, pats in PAT.items():
            for p in pats:
                if p.encode() in b: res[g].add(mid); break
for g in PAT: print(g, "->", sorted(res[g]))
