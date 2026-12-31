# StateDefinition (net/minecraft/world/level/block/state/StateDefinition)

## 1. Fallback
- Restored (browser = harness, same set): `createMultiPropertyStates`, `createSinglePropertyStates`, `lambda$createMultiPropertyStates$0`.
- Culprit 1: modernfix, `modernfix-common.mixins.json:perf.state_definition_construct.StateDefinitionMixin`, handler
  `useArrayMap(Map)Map`, `@ModifyVariable(method=createMultiPropertyStates, at=@At("STORE"), ordinal=0)` (type Map).
  Error: `Variable modifier method useArrayMap ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Culprit 2 (after step 1): ferritecore, `ferritecore.fastmap.mixin.json:StateDefinitionMixin`, handler
  `skipSetNeighbors(StateHolder,[[Object)V`, `@Redirect(method=createSinglePropertyStates, at=INVOKE StateHolder.initializeNeighbors([[Ljava/lang/Object;)V)`.
  Error: `Redirector skipSetNeighbors ... failed injection check, (0/1) succeeded. Scanned 0 target(s).`
- Other handlers now in the Mojang bodies (woven): ferritecore `initializeNeighborsMultiProp` (@Redirect `Map.forEach` in
  createMultiPropertyStates -> only calls `FastMapStateHolderImpl.initializeFastMap(map.values())`), ferritecore
  `initSinglePropertyFastMap` (@WrapOperation `ImmutableList$Builder.build` in createSinglePropertyStates -> build, then
  `initializeFastMap`), modernfix `useArrayMap` (replaces `statesByValues` HashMap with `FakeStateMap`).

## 2. Why it failed on the port body
- The port has no Map local at all in createMultiPropertyStates: Mojang L7 `NEW HashMap; ASTORE 6 (statesByValues)` is
  deleted; port locals 6..11 are `int stateCount`, `StateHolder[] stateArray`, `List neighborStates`, `int[] strides`, `int stride`,
  `int index`. A Map STORE ordinal 0 has 0 matches.
- The port calls `StateHolder.initializeNeighbors(Ljava/util/List;[II)V` (port-added overload), not `([[Ljava/lang/Object;)V`, in
  both methods; the port also has no `ImmutableList$Builder.build` (uses `ImmutableList.copyOf([Object)`) and no `Map.forEach`
  / lambda$createMultiPropertyStates$0 (absent in port). So all ferritecore targets are missing too.

## 3. What the port body does that Mojang's does not
- Pure data-layout change, no browser hook (`net/minecraft/client/web/*` not called), no threading. Patch
  `patches\port263\...\state\StateDefinition.json` + `StateHolder.json` replace Mojang's per-state `S[][] neighbors` table
  (built through `StateCollection.fillNeighborsForState`, a HashMap<List,S> of `List.copyOf` keys) with one shared
  `Arrays.asList(stateArray)` + `int[] strides` + per-state `index`:
  `ALOAD 14; ALOAD 8; ALOAD 9; ILOAD 11; INVOKEVIRTUAL StateHolder.initializeNeighbors (Ljava/util/List;[II)V`.
- Port `StateHolder.setValueInternal` reads exactly those fields:
  `getfield neighborStates; getfield stateIndex; (valueIndex-currentValueIndex)*neighborStrides[propertyIndex]; List.get` (javap of
  `port/.../StateHolder.class` @52-73). Port StateHolder keeps Mojang's `initializeNeighbors([[Object)` (stores `neighbors`), but
  port setValueInternal never reads `neighbors`.
- Dependency: YES. With the Mojang StateDefinition body, `neighborStates` is never set, so the PORT setValueInternal would NPE on
  every `setValue`/`cycle`. This is safe in this pack only because ferritecore's `FastMapStateHolderMixin` @Overwrites
  `setValueInternal` (uses `ferritecore_globalTable.with(...)`) and `initializeNeighbors([[Object)` on StateHolder, and its
  StateDefinition handlers call `initializeFastMap` for every state.

## 4. Ruling
(a) nothing lost. The port's only purpose is a cheaper neighbour table (memory/speed). In the woven result ferritecore replaces
the neighbour table entirely (FastMap; the `Map.forEach` that builds `[[S` tables is redirected away, the single-property
`initializeNeighbors` call is a no-op redirect) and modernfix replaces the HashMap with FakeStateMap, which is the same job the
port did. The leftover Mojang cost is `List.copyOf` per state plus one FakeStateMap.put per state at registry bootstrap, and an
unused `new StateCollection(map, new HashMap())` per block (constructor only stores; no fill since forEach is redirected).
Keeping the port body would in fact be WRONG here: ferritecore's FastMap would never be initialised and its overwritten
setValueInternal would NPE on `ferritecore_globalTable`. So the fallback is the correct outcome; no port plan needed.
- Risk to note (not this pack): a mod set with modernfix's `state_definition_construct` but WITHOUT ferritecore would restore
  Mojang's createMultiPropertyStates while StateHolder keeps the port setValueInternal -> NPE on `neighborStates` for every
  multi-property block. What would decide it: a harness run with modernfix alone. If such a pack matters, the fix is in
  modernfix's handler (the port already has no HashMap to replace; `require=0` / drop useArrayMap for the port), not in
  ferritecore.

## 5. Evidence
- `work\h\StateDefinition-client.txt` (culprits, restored set), `work\diff\StateDefinition.txt` (diff hunks @@-46,34 / @@-81,55,
  PORT and WOVEN bodies; woven L7 `localvar$zzb000$modernfix$useArrayMap`, L16 `redirect$zza000$ferritecore$initializeNeighborsMultiProp`,
  single-prop `redirect$zza000$ferritecore$skipSetNeighbors`, `wrapOperation$zza000$ferritecore$initSinglePropertyFastMap`).
- `javap -c -p` of `port/net/minecraft/world/level/block/state/StateHolder.class` from
  `webcraft-b93src\build\mod-engine\engine-classes.zip` (fields neighborStates/neighborStrides/stateIndex; setValueInternal @52-73;
  both initializeNeighbors overloads).
- `javap -c -p -v` of `malte0811/ferritecore/mixin/fastmap/{StateDefinitionMixin,FastMapStateHolderMixin}.class` and
  `org/embeddedt/modernfix/common/mixin/perf/state_definition_construct/StateDefinitionMixin.class` from `work\modcp-noplugin.zip`.
- `work\changed.txt:1355` (StateHolder setValueInternal is port-changed); no StateHolder fallback in run-all/run-all2 logs.
