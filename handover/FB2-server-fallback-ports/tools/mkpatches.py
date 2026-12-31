"""FB2: new port263 source patches for the next engine source build (not applied anywhere here).
Reads webcraft-b93src\\port263\\java\\...\\X.java (= raw + current patch), applies FB2's text edits, checks that
apply_edits(raw, new patch) == the edited text, and writes patches/port263/.../X.json + the edited .java + a diff."""
import difflib, json, os, sys
SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src'
sys.path.insert(0, os.path.join(SRC, 'scripts'))
from source_edits import make_edits, apply_edits
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITS = {
    'net/minecraft/world/entity/LivingEntity': [
        ("         if (damage < 0.0F) {\n            damage = 0.0F;\n         }\n\n         ItemStack itemInUse = this.getUseItem();",
         "         if (damage < 0.0F) {\n            damage = 0.0F;\n         }\n\n         float originalDamage = damage;\n         ItemStack itemInUse = this.getUseItem();"),
        ("CriteriaTriggers.ENTITY_HURT_PLAYER.trigger(serverPlayer, source, damage, damage, blocked);",
         "CriteriaTriggers.ENTITY_HURT_PLAYER.trigger(serverPlayer, source, originalDamage, damage, blocked);"),
        ("CriteriaTriggers.PLAYER_HURT_ENTITY.trigger(sourcePlayer, this, source, damage, damage, blocked);",
         "CriteriaTriggers.PLAYER_HURT_ENTITY.trigger(sourcePlayer, this, source, originalDamage, damage, blocked);"),
    ],
    'net/minecraft/server/level/ServerLevel': [
        ("""      for (ServerPlayer player : this.players) {
         if (player.distanceToSqr(center) < 4096.0) {
            Optional<Vec3> playerKnockback = Optional.ofNullable(explosion.getHitPlayers().get(player));""",
         """      // FB2: the loop variables live in the method scope, so javac writes no CHOP frame between here and the final
      // RETURN. Mixin 0.8.7 (Locals + compressed ClassInfo frames) resets every local past the parameters at a CHOP
      // frame, which hid `explosion` from Lithium's @Local at that RETURN and forced Mojang's body back in.
      java.util.Iterator<ServerPlayer> playerIterator = this.players.iterator();
      ServerPlayer player = null;
      Optional<Vec3> playerKnockback = null;
      while (playerIterator.hasNext()) {
         player = playerIterator.next();
         if (player.distanceToSqr(center) < 4096.0) {
            playerKnockback = Optional.ofNullable(explosion.getHitPlayers().get(player));"""),
    ],
    'net/minecraft/server/level/ChunkMap': [
        ("""                  BooleanSupplier haveTime = this.activeUnloadHaveTime;
                  int saveStatus = this.saveIfTime(chunk, haveTime, true);
                  if (saveStatus < 0) {
                     this.unloadTaskDeferred = true;
                     this.scheduleUnload(pos, chunkHolder);
                     return;
                  }
                  if (!this.pendingUnloads.remove(pos, chunkHolder)) {
                     return;
                  }
                  if (chunk instanceof LevelChunk levelChunk) {
                     levelChunk.setLoaded(false);
                  }
                  if (saveStatus > 0) {""",
         """                  BooleanSupplier haveTime = this.activeUnloadHaveTime;
                  // FB2: the time budget is checked before the chunk leaves pendingUnloads, then the unload runs in
                  // Mojang's order (remove, setLoaded(false), save) so Fabric's CHUNK_UNLOAD fires just before the save.
                  if (haveTime != null && chunk.isUnsaved() && !haveTime.getAsBoolean()) {
                     this.unloadTaskDeferred = true;
                     this.scheduleUnload(pos, chunkHolder);
                     return;
                  }
                  if (!this.pendingUnloads.remove(pos, chunkHolder)) {
                     return;
                  }
                  if (chunk instanceof LevelChunk levelChunk) {
                     levelChunk.setLoaded(false);
                  }
                  boolean saved = this.save(chunk);
                  if (saved) {"""),
    ],
}
for cls, edits in EDITS.items():
    raw = open(os.path.join(SRC, 'build', 'raw', cls.replace('/', os.sep) + '.java'), encoding='utf-8', newline='').read()
    cur = open(os.path.join(SRC, 'port263', 'java', cls.replace('/', os.sep) + '.java'), encoding='utf-8', newline='').read()
    old = json.load(open(os.path.join(SRC, 'patches', 'port263', cls.replace('/', os.sep) + '.json'), encoding='utf-8'))
    assert apply_edits(raw, old) == cur, cls + ': current patch does not rebuild port263 java'
    new = cur
    for a, b in edits:
        assert new.count(a) == 1, (cls, a[:60], new.count(a))
        new = new.replace(a, b)
    patch = make_edits(raw, new)
    assert apply_edits(raw, patch) == new
    simple = cls.split('/')[-1]
    od = os.path.join(D, 'patches', 'port263', *cls.split('/')[:-1]); os.makedirs(od, exist_ok=True)
    json.dump(patch, open(os.path.join(od, simple + '.json'), 'w', encoding='utf-8'), separators=(',', ':'))
    jd = os.path.join(D, 'patches', 'java'); os.makedirs(jd, exist_ok=True)
    open(os.path.join(jd, simple + '.java'), 'w', encoding='utf-8', newline='').write(new)
    diff = ''.join(difflib.unified_diff(cur.splitlines(True), new.splitlines(True), 'port263/java/' + cls + '.java', 'FB2/' + cls + '.java', n=3))
    open(os.path.join(jd, simple + '.diff'), 'w', encoding='utf-8', newline='').write(diff)
    print(cls, 'old edits', len(old), 'new edits', len(patch), 'ok'); print(diff)
