# PACK1: test mod pack matching JJ's real pack

Written 2026-12-28 about 4:40 PM PST. Offline only, no test browsers.

New folder: `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods` (148 jars).
`C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` was only read (still 140 jars, nothing written).

## Source of JJ's list

JJ's Console log `C:\Users\JJ\.kiro\crew\uploads\e8f6e958ca634657921ebbdfc7fdd2a3_webcraft-console-webcraft-v31-preview-b93-36s-lithium-20261228-1436-now.log`
says `[mods] client ... 150 mod file(s)` (4.825 s). At 71.223-71.227 s it prints one
`[webmods] Java mod translated offline (<file>.jar): <id> <version>` or `Java mod translation error (<file>.jar)` line per jar:
148 jar file names, all exact (none inferred). The other 2 of the 150 files are the build's own stand-ins
(`webcraft-awt-standins.jar` sha256 7850A4123C501BFC..., which equals the FRZ1 copy; `webcraft-xml-dom.jar` 09DE73730BB8193D...),
which the page brings itself ([B93-10], [B93-12] lines).
Full parsed list: `jj-log-jars.csv` in this folder (jar, kind, id+version from the log).

The 6 `translation error` jars (sodium, sodium-extra, iris, sodium-shadowy-path-blocks, NBTac, ukulib-2.2.1) are in JJ's storage too, so they are in testpack-jj.

## Difference table (JJ's pack vs input_mods)

122 jars have the same file name in both and were copied from input_mods. Their content is assumed equal: JJ's copies
cannot be hashed (they live in his Chrome storage), but every jar in testpack-jj has the `id` and `version` in its
fabric.mod.json that JJ's log prints (checked for all 142 translated jars; macos-input-fixes has a BOM and was not parsed, same-name copy).

| Mod | input_mods (test pack) | JJ's pack | Kind |
|---|---|---|---|
| AppleSkin | appleskin-fabric-mc26.2-3.0.10.jar | appleskin-fabric-mc26.3-3.0.10.jar | other build |
| Better Screens | betterscreens-4.0.4+26.2-fabric.jar | betterscreens-4.1.3+26.3-fabric.jar | version |
| Cloth Config | cloth-config-26.2.155.jar | cloth-config-fabric-26.3.172.jar | version |
| Cubes Without Borders | cwb-5.0.0+26.2.jar | cwb-5.0.1+26.3.jar | version (the WebGPU bug) |
| Fabric API | fabric-api-0.161.0+26.2.jar | fabric-api-0.170.0+26.3.jar | version |
| Freelook | freelook-2.3.5+mc26.2.jar (Modrinth S1v2ASLQ, freelook-oneconfig) | freelook-1.4.4.jar (Modrinth g4pR0Fmy, `freelook` by Celibistrial) | different project, same mod id `freelook` |
| Gamma Utils | Gamma-Utils-Fabric-3.1.3+mc26.2.jar | Gamma-Utils-Fabric-3.2.3+mc26.4.jar | version |
| Lithium | lithium-fabric-0.25.3+mc26.2.jar | lithium-fabric-0.26.6+mc26.3.jar | version |
| Mod Menu | modmenu-20.0.3.jar | modmenu-21.0.3.jar | version |
| ukulib | ukulib-fabric-2.1.1+26.2.jar | ukulib-fabric-2.2.1+26.3.jar | version |
| uku's Armor HUD | ukus-armor-hud-fabric-0.12.0+mc26.2.jar | ukus-armor-hud-fabric-0.14.1+mc26.3.jar | version |
| Simple Voice Chat | voicechat-fabric-2.6.27+26.2.jar | voicechat-fabric-2.6.28+26.3.jar | version |
| WalksyLib | WalksyLib-2.0.7+26.2.jar | WalksyLib-2.0.12+26.3.jar | version |
| YACL | yet_another_config_lib_v3-3.9.7+26.2-fabric.jar | yet_another_config_lib_v3-3.9.12+26.3-fabric.jar | version |
| Anchor Optimizer | - | AnchorOptimizer-1.3.1+26.3.jar | only JJ |
| Better Clouds | - | better-clouds-1.15.2+26.3-fabric.jar | only JJ |
| Consumable Optimizer | - | ConsumableOptimizer-2.2.4+26.3.jar | only JJ |
| Force Close Loading Screen | - | forcecloseloadingscreen-2.3.7.jar | only JJ |
| Marlow's Crystal Optimizer | - | marlows-crystal-optimizer-2.0.0+mc26.1-26.3.jar | only JJ |
| More Chat History | - | morechathistory-2.0.0.jar | only JJ |
| More Culling | - | moreculling-fabric-26.3-1.9.2.jar | only JJ |
| Placeholder API | - | placeholder-api-3.2.0+26.3.jar | only JJ |
| Shulker Box Tooltip | - | shulkerboxtooltip-fabric-5.4.3+26.3.jar | only JJ |
| Status Effect Timer | - | statuseffecttimer-2.0.0+26.3.jar | only JJ |
| TotemCounter | - | totemcounter-fabric-1.14.0+mc26.3.jar | only JJ |
| Totem Tweaks | - | totemtweaks-1.3.0+mc26.3-fabric.jar | only JJ |
| Resourcify | Resourcify (26.2-fabric)-1.8.7.jar | same | same (listed because the name has parentheses) |
| ServerCore | servercore-fabric-1.5.19+26.2.jar | - | only test pack |
| Structure Layout Optimizer | structure_layout_optimizer-1.1.4+26.1-fabric.jar | - | only test pack |
| zfastsurface | zfastsurface-1.0.0+26.2.jar | - | only test pack |
| zmatcomp | zmatcomp-1.1.2+26.2.jar | - | only test pack |

Totals: 26 JJ jars not in input_mods (14 swaps for the old file + 12 mods the test pack lacks);
18 input_mods jars not in JJ's pack (the 14 old files + 4 mods JJ does not run).

Extra jars harnesses add: T29 and T36 `tools\gate.ps1` pass `$extra` into `EXTRA_JARS`, and their runs seeded
`handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar` (VERDICT.md: `seeded 141 jars`). JJ's page uses the same
stand-ins jar (sha256 prefix matches), so keep that EXTRA_JARS value. `webcraft-xml-dom.jar` ships inside the page and needs no seeding.

## Where each new jar came from

All 26 come from Modrinth's public API (`api.modrinth.com/v2`), matched by exact file name inside the project's
version list. Each download's sha1 and sha512 were checked against Modrinth's hashes; all 26 matched.
Full sha512 values and download URLs: `testpack-jj-manifest.csv` in this folder. Script: `fetch.py` (rerunnable; it reuses files whose sha1 already matches).

| Jar | Project | Version id + number | sha1 | sha512 (start) |
|---|---|---|---|---|
| AnchorOptimizer-1.3.1+26.3.jar | KvhelBPU | n5J8sjO9 1.3.1+26.3 | 2692a29812ebf1f88440ae539f28c62c4d5e6384 | b5fc1b75c962a43e... |
| ConsumableOptimizer-2.2.4+26.3.jar | 4alTd2ag | MeUs0PQu 2.2.4+26.3 | 8eddab3309c83bcb02de7e5ec80f6c67a52003aa | e0d643fc1680776c... |
| Gamma-Utils-Fabric-3.2.3+mc26.4.jar | wdLuzzEP | 23ioFWTR 3.2.3+Fabric | 991f7d960fad6987e146c95f53dcfaeaa9a9f397 | 7be011d7dc04f185... |
| WalksyLib-2.0.12+26.3.jar | 7P86n6Vg | 9dyTlVik 2.0.12+26.3 | 50dfb64a00365c202263604aba4cd8dddbe365ee | d470ca7da217f341... |
| appleskin-fabric-mc26.3-3.0.10.jar | EsAfCjCV | PHjDtQay 3.0.10+mc26.3 | 3d19e40c5f97186857db98e622c01c2cd0030497 | 17d257af419b7530... |
| better-clouds-1.15.2+26.3-fabric.jar | 5srFLIaK | naDsko0N 1.15.2 | 191662c1040cf181d5bc0d7c43ba14713e39e1ab | 27bbf2ca11eb23f5... |
| betterscreens-4.1.3+26.3-fabric.jar | PBbfPJZN | BmRpVYmZ 4.1.3 | 167fee6cb433c6de94e0b5f5326d649ce2a90cc9 | 29cab71d1f9f17a2... |
| cloth-config-fabric-26.3.172.jar | 9s6osm5g | vlfDgGDj 26.3.172+fabric | 83eca40de4d9fa74ea5c4963ac580493934480d3 | cc6b872837c1c908... |
| cwb-5.0.1+26.3.jar | ETlrkaYF | CGyl1P7E 5.0.1+26.3 | 89051995b7ee6d6f6868b9dd1456c8b554198679 | 092912598128f93d... |
| fabric-api-0.170.0+26.3.jar | P7dR8mSH | uim1dISX 0.170.0+26.3 | da692dc95948b14896fa9b1dc1e16b6dcfeff7c9 | a6788f663f7ab374... |
| forcecloseloadingscreen-2.3.7.jar | blWBX5n1 | 6XQXbIMc 2.3.7 | 9e7fcba8155ef97062d77a5c8929900674740258 | ff095f0f74850888... |
| freelook-1.4.4.jar | g4pR0Fmy | YT42PXTm 1.4.4 | 8ae77404a0a4dbcdf8708029deb5077b21ea7ff6 | 686c982072441f15... |
| lithium-fabric-0.26.6+mc26.3.jar | gvQqBUqZ | W9og9eYF mc26.3-0.26.6-fabric | c76412bbfb645652ca53e5d44c9419b431f18cd0 | 4c607a6088867b42... |
| marlows-crystal-optimizer-2.0.0+mc26.1-26.3.jar | ozpC8eDC | bGsf0NJz 2.0.0+mc26.1-26.3 | 31c04918aedf6879d6ad10cd8307b644ab67ae44 | 48bc70ee562d6be9... |
| modmenu-21.0.3.jar | mOgUt4GM | l3vdx2pJ 21.0.3 | fbab367242194b331a0b143e668a4bd6a0e30278 | 571e6426c5b1c1ef... |
| morechathistory-2.0.0.jar | 8qkXwOnk | qpDhYv1Y 2.0.0 | 6ce97845f93090dd7556b6e64bb7d63e126b83b4 | e85558f3effe8bae... |
| moreculling-fabric-26.3-1.9.2.jar | 51shyZVL | loquqFkT 1.9.2 | 4acecf7b1414950c6eb853a8ff2820a7eb2b0069 | af1671ac30eee64b... |
| placeholder-api-3.2.0+26.3.jar | eXts2L7r | lXytLqWj 3.2.0+26.3 | 4c455faa6333dbaef72cedbb91fe4a2a03176741 | eb2bb31e51068aad... |
| shulkerboxtooltip-fabric-5.4.3+26.3.jar | 2M01OLQq | 60krd8u8 5.4.3+26.3-fabric | e81054001c0899e5c0689418f4272977fe6b0bf6 | e5c5dc22e1a7eb38... |
| statuseffecttimer-2.0.0+26.3.jar | T9FDHbY5 | NfHPutHW 2.0.0+26.3 | a3447fee0a1fc1401e580bc727a1ac617951c181 | 7dc22d4295a6733e... |
| totemcounter-fabric-1.14.0+mc26.3.jar | T9R7YTnA | 5ntZQO4t 1.14.0+mc26.3-fabric | 1ee02483841cf5e77e7dc8a5c0f6c619fd7f6c0c | 8631db2dcfc2894d... |
| totemtweaks-1.3.0+mc26.3-fabric.jar | 1cfO6J6t | yTsVz6Kt 1.3.0+mc26.3-fabric | bff97c4ff9f7e59dfb2e3e6cb98ee49c40e3c01e | 3fd20317ec545b7f... |
| ukulib-fabric-2.2.1+26.3.jar | Y8uFrUil | CzNkLp0r 2.2.1+26.3-fabric | 8a2fe6b71fef02315af4484b9d9f25a743e15c00 | dfbab76c1f42bc16... |
| ukus-armor-hud-fabric-0.14.1+mc26.3.jar | wF189hn9 | KcW732s4 0.14.1+mc26.3-fabric | 578fd553fa9a2ede9861e48edee48749266b85ac | 06c78ef113f89b14... |
| voicechat-fabric-2.6.28+26.3.jar | 9eGKb6K1 | 6mgv79ZZ fabric-2.6.28+26.3 | e61125ab74c9e7fc9b00ed7e585508710516e623 | 51393686a3bb7a7f... |
| yet_another_config_lib_v3-3.9.12+26.3-fabric.jar | 1eAoo2KR | GAdyZJj9 3.9.12+26.3-fabric | f653be8298b329fb5c9a46b79a3116f62359e500 | 1972859c87846bcc... |

## Still missing

Nothing. All 148 of JJ's jar files are in testpack-jj; no stand-in was swapped in.
Limit: the 122 same-name copies are assumed byte-equal to JJ's (name, id and version match; hashes cannot be checked without his storage).

## How a test harness uses testpack-jj

The current harness (`handover\T36-b93-36-test\tools\p4-run.py` line 17, and the same line in T29's copy and in `nocdp.py` line 16)
hard-codes the folder; there is no variable or argument for it today:

    mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')

Steps for a new test item (in its own copy of the tools, not in T29/T36):
1. Change that line to read an env variable, defaulting to the old folder:
   `mods = Path(os.environ.get('MODS_DIR', r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'))`
   (p4-run.py already imports os). Do the same in nocdp.py if it is used.
2. Before running gate.ps1, set `$env:MODS_DIR='C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\testpack-jj\mods'`
   (gate.ps1 starts python in the same shell, so the variable is passed on), or add `$env:MODS_DIR=...` to gate.ps1 line 7.
3. Keep the `$extra` argument of gate.ps1 (it becomes `EXTRA_JARS`) as
   `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar`.
   Expect `seeded 149 jars` in the run output (148 + stand-ins) instead of 141.
4. A `<subset.json>` spec instead of `--all` names jars relative to MODS_DIR, so old subset files that name 26.2 jars
   (for example cwb-5.0.0+26.2.jar) must be updated to the names in the table above.
5. Tools that open a jar from input_mods by path (for example `mk-fbevent-port.py` line 11, OneConfig) are unaffected:
   OneConfig-26.2-fabric-1.9.5.jar is the same in both packs.

Not checked: no browser run with testpack-jj was made (offline item); whether Webcraft's recipes still match the newer
jars (Fabric API 0.170, Lithium 0.26.6, cwb 5.0.1, Cloth Config 26.3, YACL 3.9.12, etc.) is for the next test item.
