# SRC2: GitHub repo updated to the b93-15 / b93-16 source

Written 2026-12-27, about 3:17 PM PST.

## Repo (read live from the GitHub API with git's saved credential, token in memory only)

| | |
|---|---|
| canonical repo | https://github.com/proyeed/Webcraft_oneclient |
| owner | `proyeed` (transfer accepted; the repo was also **renamed** from `webcraft-oneclient-b93` to `Webcraft_oneclient`) |
| private | **`false`: the repo is now PUBLIC.** It was private when SRC1 made it; proyeed changed it. See the note below. |
| this PC's account | `User123456789012345678901234567890`, collaborator with `push: true` (`admin: false`) |
| old URLs | `github.com/User123456789012345678901234567890/webcraft-oneclient-b93` and `github.com/proyeed/webcraft-oneclient-b93` both redirect to repository id 1514285150 = `proyeed/Webcraft_oneclient` |
| `origin` in `SRC1-b93-11-src\tree` | set to `https://github.com/proyeed/Webcraft_oneclient.git` |

## Push

- Previous head: `b85f38301ebc3cd1cce4adda6b9cda327f5c0063` (b93-11 source). Nobody else had pushed (fetch showed `origin/main` = b85f383).
- New commit: **`4087bdb67a9c9b0b4dcdf9b31fbf3961aa75fd2f`**, "b93-15 source: B93-12 lobby avatar, NET1 PolyPlus connection, LAG1, B93-13, S11, B93-14, S13 (296 held), S14 compile cache, B93-15, B93-16 squish size log, reapply.py REAPPLY_TAG_MODE=jvm".
- `git push origin main`: `b85f383..4087bdb  main -> main`.
- Check: `git ls-remote origin refs/heads/main` = `4087bdb67a9c9b0b4dcdf9b31fbf3961aa75fd2f` = local `HEAD`. `GET /repos/proyeed/Webcraft_oneclient/commits/main` also returns 4087bdb.
- Files: **1096** in `git ls-files` (was 972). The commit changed 126 files (8,688 insertions, 19 deletions).

## Dirs added (under `handover/`)

- `B93-12-lobby-avatar` (recipes, tools, `xmldom` source and test; not the jar, recipe 272 embeds its bytes)
- `NET1-polyplus-connection` (recipes, ports, src, test `.java`, tools, `work/*.txt` evidence)
- `LAG1-lobby-lag` (recipes, tools, `work/t_lag1.txt`; the build uses B93-13's renumbered copies 282/283)
- `B93-13`, `B93-14` (HANDOVER, recipes, mkcheck scripts, test results)
- `S11-startup-freezes` (recipe 290, tools)
- `S13-long-calls` (recipe 295, tools; `recipes-hold/296` kept and marked held in `recipes-hold/HELD.md`, on no build line)
- `S14-compile-cache` (recipe 300, tools, `scan_plugins.json`)
- `B93-15` (recipe 301, `tools/mk301.py`)
- `B93-16-squish` (its HANDOVER existed at push time: recipe 310, `tools/mk310.py`, `tools/tsize.js`, `tsize.txt`, `SDLBrowser93.java.txt`). Its HANDOVER section 5 (build results) was not filled yet when copied.
- Changed: `B90-beta90/tools/reapply.py` (B93-15's `REAPPLY_TAG_MODE=jvm`).
- `README.md`: retitled for b93-15/b93-16, 19-step plain and Lithium apply orders, port order with NET1 ports, b93-15 build commands (`B93_EXTRA_PORTS=$P1\ports;$NET1\ports`, `REAPPLY_TAG_MODE=jvm`), the b93-16 line, and expected results (199/0/1, 645 ports, ok 10 scripts, tags, sha256).

Left out on purpose: HTML builds, jars, `.class` files, logs, `p1x`/`x1x` build folders, `scratch`, `tmp`, `cls`, `lib`, `build`, LAG1's extracted Webcraft `work/*.js` dumps, Chrome profiles, the stock HTML and the toolchain. JJ's Desktop files and the SRC1 zip were not touched. Copy script: `SRC2-github-update\stage2.py` (file list in `stage2.txt`).

## Credential scan

- `SRC1-b93-11-src\scan2.py` on the 126 staged files: **hits 2**, both the `Authorization:` rule matching prose, not a credential:
  - `NET1-polyplus-connection/HANDOVER.md` line 24: "the `Authorization: Bearer` header PolyPlus adds"
  - `NET1-polyplus-connection/src/webcraft/compat/NET1Http.java` line 57: a comment, `"Authorization: Bearer <token>"`
- `SRC2-github-update\scan3.py` = scan2 with only that rule tightened (the header value must be 16+ token characters): **`scanned 126 hits 0`**. Every other rule is unchanged. The commit was made after this result.

## Note on visibility

The repo is public now. Earlier (about 1:33 PM PST) JJ was told that making it public could conflict with some mods' licenses, because the ports are rebuilt from PolyPlus, Polydium, C2ME and others. proyeed made the change, and this account has no admin rights to change it back. This push added more files of the same kind to that public repo.
