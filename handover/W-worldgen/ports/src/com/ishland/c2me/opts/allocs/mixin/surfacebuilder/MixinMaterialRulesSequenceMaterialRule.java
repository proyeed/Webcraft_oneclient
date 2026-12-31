package com.ishland.c2me.opts.allocs.mixin.surfacebuilder;

// W port (26.2 -> 26.3) of C2ME opts-allocs surfacebuilder.MixinMaterialRulesSequenceMaterialRule (one of the
// C2ME mixins 26.2's loader dropped silently: its target SurfaceRules$SequenceRuleSource is gone in 26.3).
// 26.2: SequenceRuleSource.apply(Context) built the sequence from the List<RuleSource> through an iterator every
// time; C2ME cached the rules as an array at construction, short-cut 0/1-element sequences, and built the result
// list with an exact-size builder.
// 26.3: SequenceRuleSource is material.rule.SequenceRule (record, List<MaterialRule> sequence); compile(context)
// already short-cuts one element and builds a RuleEvaluator[], but reads the list with get(i) each compile.
// This port applies C2ME's change to compile: the rules are cached as an array when the record is constructed, and
// compile walks that array (size 1 -> the single rule's compile, as 26.3 does). The evaluator returned is the same
// array-iterating evaluator 26.3 builds, so results are unchanged.
import java.util.List;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import net.minecraft.world.level.levelgen.material.rule.SequenceRule;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(SequenceRule.class)
public class MixinMaterialRulesSequenceMaterialRule {
   @Shadow
   @Final
   private List<MaterialRule> sequence;
   @Unique
   private MaterialRule[] sequenceArray;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void onInit(CallbackInfo info) {
      this.sequenceArray = this.sequence.toArray(MaterialRule[]::new);
   }

   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason compile from the cached rule array */
   @Overwrite
   public RuleEvaluator compile(final MaterialRuleContext context) {
      MaterialRule[] rules = this.sequenceArray;
      if (rules.length == 1) {
         return rules[0].compile(context);
      }
      RuleEvaluator[] compiled = new RuleEvaluator[rules.length];
      for (int i = 0; i < compiled.length; i++) {
         compiled[i] = rules[i].compile(context);
      }
      return (blockX, blockY, blockZ) -> {
         for (RuleEvaluator rule : compiled) {
            BlockState state = rule.tryApply(blockX, blockY, blockZ);
            if (state != null) {
               return state;
            }
         }
         return null;
      };
   }
}
