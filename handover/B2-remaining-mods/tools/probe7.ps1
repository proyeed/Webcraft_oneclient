$J = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\tools\jp.py'
$M = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\tools\mc.py'
function show($cls, $m, $pat) { "== $cls :: $m"; python $J $cls $m -c | Select-String $pat | ForEach-Object { $_.Line.Trim().Substring(0, [Math]::Min(200, $_.Line.Trim().Length)) } | Select-Object -First 16 }
show 'net.minecraft.client.renderer.GameRenderer' 'checkEntityPostEffect' 'invoke'
show 'net.minecraft.client.renderer.entity.LivingEntityRenderer' 'getRenderType' 'invoke'
"== 26.2 GameRenderer nausea"; python $M 26.2 net.minecraft.client.renderer.GameRenderer "renderLevel" | Select-String "getEffectBlendFactor|NAUSEA" | ForEach-Object { $_.Line.Trim() }
"== 26.3 vanilla nausea users"; python $M 26.3 net.minecraft.client.renderer.GameRenderer "." | Select-String "getEffectBlendFactor|NAUSEA|^  [a-z].*\(" | Select-String -Context 1,0 "getEffectBlendFactor" | ForEach-Object { $_.Context.PreContext; $_.Line } | ForEach-Object { "$_".Trim().Substring(0, [Math]::Min(200, "$_".Trim().Length)) }
"== port GameRenderer extractCamera"; python $J net.minecraft.client.renderer.GameRenderer 'extractCamera|extract\(' -c | Select-String "getEffectBlendFactor|NAUSEA|spinning" | ForEach-Object { $_.Line.Trim() }
"== locals TreeFeature 26.3"; $tmp=python -c "print(1)"; python $M 26.3 net.minecraft.world.level.levelgen.feature.TreeFeature "getMaxFreeTreeHeight" | Select-String "ineg|iload|istore" | Select-Object -First 12 | ForEach-Object { $_.Line.Trim() }
