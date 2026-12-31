"""FB3: write the port entries {original, ported, length, name} (reapply.py format).
ports\\FB3-ports.json      SectionCompiler, ParticleGroup, ClientLevel mod ports (fit the current b93 engine).
ports-erd\\FB3-erd-ports.json EntityRenderDispatcher mod ports; fold in ONLY together with engine\\EntityRenderDispatcher.port263.json
                             (modernfix's setRendererField casts the map to EntityRendererMap)."""
import base64, json, os, hashlib
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SETS = {
 'ports\\FB3-ports.json': [
  ('fabric-renderer-SectionCompilerMixin', "Fabric API fabric-renderer-api-v1: SectionCompilerMixin.beforeLoopCompile/tesselateBlockProxy retargeted to Webcraft's 26.3 SectionCompiler.web263Compile (beforeLoopCompile takes its leading Results arg); same handlers, FRAPI meshing with ShaderBlockIds, animated-sprite tracking and SIMD sort kept (FB3)"),
  ('modernfix-RebuildTaskMixin', "ModernFix: RebuildTaskMixin.fastBetweenClosed @Redirect BlockPos.betweenClosed retargeted to Webcraft's 26.3 SectionCompiler.web263Compile; same handler (FB3)"),
  ('particle_core-ParticleGroupCountMixin', "Particle Core: ParticleGroupCountMixin.particle_core_modifyParticleMaxCount @ModifyConstant 16384 -> 1024, the 26.3 port ParticleGroup's normal-mode queue size (low-memory 256 kept); same handler (FB3)"),
  ('polydium-MixinAnimateTickFluid', "Polydium: MixinAnimateTickFluid.fluidFromState wraps the 26.3 port doAnimateTick's BlockState.getFluidState() call (port already reads the fluid from the state); same isDebug/state logic (FB3)"),
 ],
 'ports-erd\\FB3-erd-ports.json': [
  ('fabric-rendering-EntityRenderDispatcherMixin', "Fabric API fabric-rendering-v1: EntityRenderDispatcherMixin.createArmorRenderers @Inject TAIL with @Local context retargeted to Webcraft's 26.3 EntityRenderDispatcher.web263LoadRenderers (eager or lazy load); same handler (FB3)"),
  ('modernfix-EntityRenderDispatcherMixin', "ModernFix: dynamic_entity_renderers EntityRenderDispatcherMixin.setRendererField @Redirect PUTFIELD renderers retargeted to Webcraft's 26.3 EntityRenderDispatcher.web263LoadRenderers (needs FB3 engine patch keeping EntityRendererMap); same handler (FB3)"),
 ]}
for path, E in SETS.items():
    out = []
    for cid, name in E:
        o = open(os.path.join(D, 'classes', cid + '-original.class'), 'rb').read(); p = open(os.path.join(D, 'classes', cid + '-port.class'), 'rb').read()
        out.append({'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o), 'name': name})
        print(path, cid, 'original', hashlib.sha256(o).hexdigest().upper(), 'ported', hashlib.sha256(p).hexdigest().upper())
    fp = os.path.join(D, path); os.makedirs(os.path.dirname(fp), exist_ok=True)
    json.dump(out, open(fp, 'w', encoding='utf-8'), indent=0)
    print(path, 'entries', len(out), 'sha256', hashlib.sha256(open(fp, 'rb').read()).hexdigest().upper(), os.path.getsize(fp), 'bytes')
