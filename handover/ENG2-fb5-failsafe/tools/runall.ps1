# ENG2: every harness run of this item. usage: runall.ps1 <tag>... ; writes logs\run-<tag>.txt
param([string[]]$tags)
$E = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG2-fb5-failsafe'
$F = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB5-chop-frame-locals'
$ENG1 = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\ENG1-engine-patch-stage'
$FB2ENGINE = "port/net/minecraft/world/entity/LivingEntity.class=$F\work\out\LivingEntity-port-javac.class;port/net/minecraft/server/level/ChunkMap.class=$F\work\out\ChunkMap-port-javac.class;port/net/minecraft/server/level/ServerLevel.class=$F\work\out\ServerLevel-port-javac.class"
$FB2MODS = "net/caffeinemc/mods/lithium/mixin/world/explosions/block_raycast/skip_air/no_air_counting/ServerLevelMixin.class=$F\work\out\lithium-ServerLevelMixin-fb2.class;dev/isxander/debugify/mixins/basic/mc224729/ChunkMapMixin.class=$F\work\out\debugify-ChunkMapMixin-fb2.class;org/codeberg/zenxarch/fastnoise/mixin/perf/noise/NoiseChunkGeneratorMixin.class=$F\work\out\zfastnoise-NoiseChunkGeneratorMixin-fb2.class"
$all = Get-Content "$E\tools\classes107.txt"
$retry = Get-Content "$E\tools\classes-retry.txt"
$env:FB5_PAR = '4'
foreach ($tag in $tags) {
  $env:FB5_ENGINE = ''; $env:FB5_MODS = ''; $env:FB5_CPFIRST = ''; $env:FB5_PROPS = '-Dfb5.verbose=true'
  $set = $all
  switch -regex ($tag) {
    'fb2' { $env:FB5_ENGINE = $FB2ENGINE; $env:FB5_MODS = $FB2MODS }
  }
  switch -regex ($tag) {
    '^ep-orig' { $env:FB5_CPFIRST = "$ENG1\work\runner-orig" }       # the ORIGINAL WebMixin class (no FB5), compiled by ENG1 from SRC
    '^ep-c2'   { $env:FB5_CPFIRST = "$E\work\runner-eng2" }          # the staged engine-patch class with ENG2's fail-safe C
    '^mut-(\w+)' { $env:FB5_PROPS = "-Dfb5.verbose=true -Deng2.fail=$($Matches[1])"; $set = $retry }
  }
  $t0 = Get-Date
  & python "$E\tools\run5-eng2.py" $tag @set *> "$E\logs\run-$tag.txt"
  "{0} rc={1} runs={2} {3:N0}s" -f $tag, $LASTEXITCODE, (Get-Content "$E\logs\run-$tag.txt").Count, ((Get-Date) - $t0).TotalSeconds
}
