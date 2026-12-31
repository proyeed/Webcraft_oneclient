"""INJ1: write ports/INJ1-ports.json, two port entries {original, ported, length, name} (reapply.py format)."""
import base64, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
E = [('protocol-ServerSelectionListOnlineServerEntryMixin', 'Fabric API fabric-mod-protocol-api-v1 (Webcraft 0.169.0+26.3): ServerSelectionListOnlineServerEntryMixin.markAsIncompatibleIfModsAreWrong @ModifyArg retargeted to the 26.3 port lambda$extractContent$3()V (Mojang lambda$extractContent$2()V kept as 2nd selector); same handler (INJ1)'),
     ('architectury-MixinServerPlayerGameMode', 'Architectury: MixinServerPlayerGameMode.onBreak captures BlockEntity/BlockState with MixinExtras @Local (26.3 port destroyBlock keeps them in slots 3/2, so CAPTURE_FAILHARD order no longer fits); same handler, BlockEvent.BREAK fires (INJ1)')]
out = []
for cid, name in E:
    o = open(os.path.join(D, 'classes', cid + '-original.class'), 'rb').read(); p = open(os.path.join(D, 'classes', cid + '-port.class'), 'rb').read()
    out.append({'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o), 'name': name})
json.dump(out, open(os.path.join(D, 'ports', 'INJ1-ports.json'), 'w', encoding='utf-8'), indent=0)
print('entries', len(out))
