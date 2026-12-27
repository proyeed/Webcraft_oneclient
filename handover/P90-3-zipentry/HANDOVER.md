# P90-3: engine ZipFile.getEntry for mods on every call path (recipe 197), preview b90-3

Written 2026-12-26 about 8:40 PM PST. `N` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P90-3-zipentry`. Static work only: no browser run, no test slot.

## Output

| what | path | check |
|---|---|---|
| **Preview b90-3** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-3.html` (134,664,864 bytes, sha256 `BCD4D7796A739F35...`) | b90-2's set (B90 `p1\recipes`, 61 files incl. A15 196) + 197; build log `N\p3\build.log`: 143 ok lines (b90-2: 141), 197a and 197b exact x1, 0 failures; syntax check ok on 9 scripts; `node --check` rc 0 on all 17 extracted scripts (`N\x3`) |
| **Lithium variant** | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b90-3-lithium.html` (134,666,196 bytes, sha256 `45E20F5BDC2BF748...`) | B90 `p1L\recipes` (+097) + 197; `N\p3L\build.log` 144 ok, 197a/b exact x1; `node --check` rc 0 on all scripts (`N\x3L`) |
| Notes for JJ | `C:\Users\JJ\Desktop\Webcraft\v31-preview-b90-3-WHAT-TO-TEST.txt` | b90-2 notes + clear `minecraft.webmods.engineTries`, `engineTries:*` and `session.fb` first (with a one-line Console command) + what 197 fixes and which Console lines to expect |
| Recipe 197 | `N\recipes\197-P90-zipfile-stubreturn-view.beta90.json` (copies `N\p3\recipes\54__197-...`, `N\p3L\recipes\54__197-...`) | made by `N\mk197.py` from the b90-2 translator, so its anchors are the post-140/191 text |
| Unit test | `N\tools\t197.js` + `N\tools\t197.zip` (made by `N\tools\mkzip.py`) | runs the moved view factory against a real zip: 16/16 ok (getEntry file, "dir" -> "dir/", "dir/", miss -> null, "file/" -> null, null -> NPE, getInputStream deflated + stored, entries() non-null in order, size) |
| Build | `python N\build3.py <recipedir> <stock> <out>` (same as B90 `p1\build.py`, ports from B90 `p1\ports`) | b90-1 and b90-2 files untouched; B90's folders untouched |

## Cause (outcome 2)

getEntry returned null because the method was missing on that call path, not because the name was missing from the zip.

- Recipe 140 (S4) already gives the zip view `getEntry`/`getInputStream`, but the view was only reached from the inline-cache resolver (compiled `invokevirtual`). Every other path to a method the engine lacks (interpreter `invokevirtual`/`invokeinterface`, MethodHandles and lambdas, `t.invokeVirtual`) ends in `_stubReturn`. It printed `The engine has no java.util.zip.ZipFile.getEntry(...)` and returned null, because `ZipEntry` is a known class.
- **Quick Pack** `FilePackResourcesMixin.fastListResources` (wraps `ZipFile.entries()` in `FilePackResources.listResources`) returns `Iterators.asEnumeration(Iterators.transform(fileTree.subSet(...).iterator(), zipFile::getEntry))`. The `zipFile::getEntry` is a `REF_invokeVirtual` method handle (BootstrapMethods #3), so it went to `_stubReturn` -> null, and vanilla `listResources` called `isDirectory()` on it: `Cannot invoke java/util/zip/ZipEntry.isDirectory()Z on null` -> `[26.3-web] construction failed`. The names come from Quick Pack's own tree, which it built from `entries()`, so each is a real entry.
- The `(asked by ...ZipPackIndex.<init>)` text comes from the first time the view's own `entries()` called `t.invokeVirtual(z,"getEntry",...)` while Polydium's `ZipPackIndex.<init>` (`entries()` -> `nextElement` -> `isDirectory`) was on the stack. `lacks` prints once per method. That call was caught, and the view made its own ZipEntry, so Polydium's loop did not get the null. Polydium's `ZipPackIndex` itself calls no `getEntry` (`N\scan\zippackindex.javap.txt`).
- Polydium's ZipPackIndex / MixinZipPackIndex use only `ZipFile.entries()`, `ZipEntry.isDirectory()`, `getName()`, `new ZipEntry(String)`, `new ZipFile(File)`, `close()`. The log has no other zip/ZipEntry "engine has no" line (the only other such lines: `GameConfig$QuickPlayData.isEnabled` and E-095 notes).

## Fix (recipe 197, two edits on `jvm:js_translator.js`)

- **197a** `P90-197a-zipview-shared`: the resolver's `(globalThis.__webcraftZipView||(globalThis.__webcraftZipView=<factory>))(t,n,i+a.d)` becomes `t._wcZipView(n,i+a.d)`. The factory text is byte-identical. It reads only its own parameters (`t`, `n`, `sig`), so it can move.
- **197b** `P90-197b-stubreturn-zipview`: adds translator method `_wcZipView(n,sig)` (holds the factory) before `_stubReturn`. At the start of `_stubReturn`, before the lacks/stub path: when the receiver is an engine object (`__e`) created or tagged as `java/util/zip/ZipFile`/`java/util/jar/JarFile` (B3 alloc tag, C3 `getOrCreateZipFile` tag) or the call names ZipFile/JarFile, `entries`/`stream`/`size`/`getEntry`/`getInputStream` are answered by the same view (archive central directory, via the file the ZipFile was opened on). Other methods go on to the old path unchanged. It prints one line once: `[P90-197] engine ZipFile.<method> for mods answered by the zip view (call path without an inline cache)`.
- getEntry semantics (unchanged from 140, now on every path): exact name; else `name+"/"` when the name has no trailing `/`; else null; null name -> NPE. Directory entries keep their stored `dir/` name, and the translator's `ZipEntry.isDirectory()` reads `_name.endsWith("/")`.
- No mod code changed. No mixin, call or injector is removed.

## Other mods that call ZipFile/JarFile.getEntry (static scan of the 140 jars + nested jars)

Scan: `N\scan\scan1.py`, `N\scan\scan2.py` (constant-pool Methodrefs); full list `N\scan\zip-calls.txt`, `N\scan\zip-methods.json`.

| mod | class | call | gets 197? |
|---|---|---|---|
| Quick Pack | `me/drex/quickpack/mixin/FilePackResourcesMixin` | `ZipFile::getEntry` method ref on the engine pack zip | yes: this is the b90-1 failure |
| ModernFix | `org/embeddedt/modernfix/resources/ZipPackIndex.collectResources` | `ZipFile.getEntry` on the engine pack zip, then `IoSupplier.create(zip, entry)` | yes (compiled path already had 140; interpreted path now too). Not checked: engine `IoSupplier`/`getInputStream` given a view ZipEntry |
| PolyPlus | `LobbyPacks`, `compat/replay/FlashbackReplays`, `ReplayModReplays` | `new ZipFile(File).getEntry` + `getInputStream` | yes (B3 tags mod-created ZipFiles `__wcAs`) |
| WalksyLib | `mods/remote/SupersededJars` | `new ZipFile(File).getEntry` + `getInputStream` | yes |
| wWaypoints | `client/FullBackupArchive` | `new ZipFile(File)`: `getEntry`, `entries`, `size`, `getInputStream` | yes |
| Mod Menu | `gui/ModsScreen` | `new JarFile(File).getEntry` | yes (JarFile included in the gate) |

Other zip users that only call `entries()`/`isDirectory()` (also on the gated path now): OneConfig `ConfigManager`, Quick Pack `QuickPack.initializeFileTrees`, smartsearch djl `ClassLoaderUtils`/`ZipUtils`, kotlinx `FastServiceLoader` (`JarFile.getInputStream`).

## Not checked / risks

- No browser run (JJ is the only tester). The `_stubReturn` gate is checked only by the build anchors, `node --check` and reading the code; the unit test covers the view factory, not the gate.
- If an engine ZipFile reaches the gate with no known archive path (no `__wcZipArg` and no `getName`), the view throws `IOException: zip view: archive path unknown` where `_stubReturn` used to return null. For the b90-1 case, the log shows `[C3-zip] engine ZipFile tagged with its SharedZipFileAccess.file`.
- No beta.88 source patch was made. The ask was a beta.90 recipe only.
