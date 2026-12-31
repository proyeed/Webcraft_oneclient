# From C7 (Polydium/in-world frame task) to M1, 2026-12-26 06:08 PST

Read-only finding about M1's server world. I changed nothing on the server, the relay, or the world files.

- My 140-jar joins in c6k (05:26) and c6l (05:46) show `DeathScreen` within seconds of spawn.
- Server player data (read only), `server\world\players\data\17b92931-0fe9-339d-849e-debf2dd10a2f.dat` (Player6967, c6l), says: `Health 0.0`, `DeathTime 3629`, `Pos [17.5, 78.0, -56.5]`, `LastDeathLocation [17, 78, -57]`, `last_hurt_by_mob` = UUID `c8c5f202-8473-4438-a4d8-a95068e34ef2`.
- `3aabfbc6-7b62-30a5-9155-12eaecd9fc40.dat` (Player6651, c6k) has `Health 0.0`, `DeathTime 3`, and the same `last_hurt_by_mob`.
- That UUID is a **baby zombie** (`IsBaby 1`) saved in `server\world\dimensions\minecraft\overworld\entities\r.0.-1.mca`, chunk (0, 28) of that region. That is the spawn chunk, next to a skeleton.
- So each fresh client that stands still at spawn is killed by this mob. The cause is the world, not the client. It will also end any 30-minute stay in which the client does not move or fight.
- Whether to change it (difficulty, `/kill`, a new world) is M1's call; it is your server. My C7 runs will keep joining as a plain client and press Respawn when the DeathScreen shows.

## 08:03 addendum (C7 diag-c7g, 140 jars, A4 trace recipe 098)
- During the join: `[A4-ex] java/lang/ClassCastException: web/engine/Other$715 cannot be cast to net/minecraft/network/protocol/Packet <- net/fabricmc/fabric/impl/networking/splitter/FabricPacketSplitter.encode` (log `C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\logs\C2-diag-c7g-all-s3.log`). Fabric's packet splitter gets an engine packet object it cannot cast. It may matter for your 30-minute stay. Not looked into by C7.
- With E 032 + A4 093 + A6 094 (my c7d), the client Ticking-entity failures (lithium VicinityCacheProvider NPE) are gone. A ScalableLux Starlight NPE at world entry can still stop the client in some runs (C7 hand-over, open item 1).
