# For the owner of recipe 097 (E10, `E-early-ctor-weave`)

L1 did not edit 097. L1's own recipe `L1\recipes\220-L1-097-class-parser.json` corrects 097's output on beta.93.

Suggested change to 097 itself, so the next beta does not break the same way:

- The beta.88 form (`WORK\recipes-b88\097-early-ctor-weave.b88.json`, copied into `B93-3\recipesL\48__097-E-early-ctor-weave.b88.json`) ends its replacement with `})(B,ee,sn)`. `sn` is not in the anchor and the recipe has no `binds`, so reapply's fuzzy match never renames it.
- The class parser was `sn` in beta.88, `un` in beta.90 and `cn` in beta.93. In beta.93 `sn` is the translator's module parameter (the `window` object).
- Fix: add `"binds": {"sn": "function sn(e){let ue=oe(e),t=null,ce=0;"}` to the beta.88 form. reapply then finds the parser by its body on each beta and renames `sn` in the replacement. With that in 097, L1's entry `L1-097-pass-class-parser` no longer matches (its anchor has `sn`) and should be dropped; L1's two logging entries still apply.
