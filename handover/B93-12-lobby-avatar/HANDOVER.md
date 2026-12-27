# B93-12 (L5): squish, "60 FPS feels like 1", empty icon buttons; b93-12 + Lithium (item it_90dc6929)

Written 2026-12-27, about 1:30 PM PST. `B` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-12-lobby-avatar`. Static only: no browser run. b93-11 and older files were not touched.

## 1. Empty icon buttons: cause found, fixed (recipe 272)

**Cause:** Webcraft's in-browser Java has no `javax.xml`, `org.w3c.dom` or `org.xml.sax`. PolyCompose renders every OneClient SVG icon through `org.polyfrost.compose.host.svg.SvgDoc`:
- `Mixin_ComposeSvgResources` sends `loadSvgPainter` to `OversampledSvgPainter`, which uses `SvgMask` and `SvgDoc`.
- `SvgDoc$Companion.parse(String)` calls `DocumentBuilderFactory.newInstance()...newDocumentBuilder().parse(new InputSource(new StringReader(svg)))` (javap of `polycompose-core-3.0.10.jar`).

Evidence that these classes are missing:
- JJ's log (`uploads\da07fe8c...log`) has `Soft-stubbing unknown class:` for `javax/xml/parsers/DocumentBuilderFactory`, `javax/xml/parsers/DocumentBuilder`, `org/w3c/dom/Document`, `org/w3c/dom/Element`, `org/xml/sax/InputSource` and `org/xml/sax/ErrorHandler`.
- The passing b90-5 run has the same lines (`CHK-b90-5\logs\chk5.console.log` at 195.4 s). Its screenshot `chk5-esc.png` shows the same empty box next to the name card.

So no SVG icon has ever drawn on Webcraft. The list icon is not an SVG, which is why it shows. The SVG files themselves are all in the PolyPlus jar (`B\tools\svgrefs.py`: only `stars.svg` and some non-icon textures are missing from it).

**Fix:**
- **The stand-in jar:** `B\webcraft-xml-dom.jar` (22,630 bytes, sha256 `09DE73730BB8193D2EFBFF3C686381BC60667A93C8F5588C75C7676C3D559D0C`, mod id `webcraft_xml_dom`, environment `*`).
  - Pure Java, built from `B\xmldom\src` by `javac --release 8`; sources of the small classes come from `B\xmldom\gen.py`.
  - It provides `javax.xml.parsers.DocumentBuilderFactory/DocumentBuilder/ParserConfigurationException`, the `org.w3c.dom` interfaces (`Node`, `Element`, `Document`, `Attr`, `Text`, `CDATASection`, `Comment`, `CharacterData`, `NodeList`, `NamedNodeMap`) and `org.xml.sax` (`InputSource`, `EntityResolver`, `ErrorHandler`, `SAXException`, `SAXParseException`).
  - These cover every member PolyCompose's SVG code uses. The full list of XML members all 140 jars reference is in `B\xmlrefs.txt`.
  - The parser, `webcraft.xml.MiniXml`, handles elements, attributes, namespaces, text, CDATA, comments, PIs, the XML declaration, DOCTYPE (skipped; nothing external is ever loaded), entities and CRLF normalisation.
- **Recipe `B\recipes\272-B93-12-bundle-xml-dom.json`** (sha256 `9C0171B201C48F12CCB06B45185AB868CAA982771798DF215E5765F8CD7F7074`): it adds the jar to the start's jar list the same way 260 adds the AWT stand-ins. A jar the player installed is used as is; one switched off in the mod list stays off; a start with no mods stays vanilla.
  - Its anchor is the same `modFiles` tail as 260, and 272 inserts its code just before it. 260's code and the anchor are each still x1 in both builds (`B\tools\count12.py`).
  - `t260.js`'s "replacement present" check now fails for that reason only; all its behaviour checks pass.
- Nothing is switched off: PolyCompose's own SVG code runs unchanged.

**Offline checks:**
- `B\xmldom\test\MiniXmlCheck.java` parses **every `.svg` and `.xml` in all 140 jars and their nested jars (376 files)** with MiniXml and with the JDK's own DOM parser, then compares element names, local names, namespaces, every attribute (also by namespace) and leaf text.
  - Result `B\xmldom\minixml-check.txt`: `files 376 same 376 diff 0`, with no parse failures on either side.
  - The first run had 1 diff, a CRLF in a pom.xml. That was fixed with XML 1.0's line-end rule.
- `B\tools\t27x.js` on the BUILT translators, `B\t27x-x12.txt` and `B\t27x-x12L.txt`, **ALL PASS**:
  - 272 adds the jar, and its bytes hash to the jar's sha256;
  - a jar switched off in the mod list is respected;
  - no add with zero mods.

## 2. Squish and "60 FPS but feels like 1 FPS": cause not found statically, data line added (recipe 271)

What the code and JJ's log show:
- **Graphics fallback:** JJ's tab runs WebGL2 because "WebGL2 forced after a WebGPU failure earlier in this tab" (b93-7 log, line 2586). That was the frame failure fixed in b93-10. The forced flag is kept for the tab, so even after the fix his game draws through WebGL2, not WebGPU.
- **Canvas size:** at WebGL init the canvas backing was `300x911` (line 2587). 300 is the HTML default width. The page's resize function (`js_boot_main` `It()`) skips sizing while `clientWidth` or `clientHeight` is 0, and otherwise sets both width and height. The game `Window` is created from the canvas's `clientWidth/clientHeight` (`WebMain.java` 427).
  - So a backing size that differs from the CSS size, or from the Window framebuffer, would stretch the picture. If the canvas is resized while rendering, frames can also be dropped.
  - I could not show from the code which of these happens on JJ's page.
- **GUI scale:** the "GUI Scale: Not a number" option error only affects GUI scale, not the 3D picture.
- **OutputTargets:** it only routes PolyPlus's offscreen feature passes (player preview, lobby holograms) to a texture. The world and the whole game view never go through it.

Recipe `B\recipes\271-B93-12-view-and-present-log.json` (sha256 `408D36967367957CAE59DB39EE60E2EBF985AA167C3BB2FAFF2D28BF4F927A61`):
- **When:** it starts at Webcraft's title hook and writes one line every 10 s for 10 minutes.
- **What it prints:** `[B93-12] view: canvas backing WxH, CSS WxH, devicePixelRatio, Webcraft pixel ratio | Window framebuffer WxH, screen WxH, GUI scale | aspect backing/CSS/framebuffer | last 10 s: game N FPS, browser frames F, frames that drew to the canvas P (WebGL2/WebGPU)`.
- **How it counts:** "frames that drew to the canvas" counts browser animation frames in which a draw, clear or blit hit the default framebuffer (WebGL2) or `getCurrentTexture` was called (WebGPU). It only wraps the call and passes the arguments through.
- **How to read it:**
  - if the three aspects differ, that is the squish;
  - if the game says 60 FPS while about 10 frames per 10 s reach the canvas, that is the 1-FPS look.
- The real fix follows from that one line.

## 3. Builds (about 1:25 PM PST)

b93-11's two lines (`B93-11\tools\build93_11.py`, `B93_EXTRA_PORTS=P1-pruned-injectors\ports`) plus `B93-12-lobby-avatar\recipes` at the end.

| | b93-12 | b93-12-lithium |
|---|---|---|
| file | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-12.html` | `C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-12-lithium.html` |
| bytes | 135,117,277 | 135,117,281 |
| sha256 | `C67DEA0C98E2B066AAFD62D678CA8AE8D159AF1E11E56A0A7538489D51745391` | `D84AC1BBABE1090DC936DF3A5AAC38C5B41AF58FA2CB24ECC216ED1149E4BB05` |
| recipes ok / FAIL / skip | 178 / 0 / 1 (`S1-023`) | 178 / 0 / 1 |
| 271, 272 | both `exact x1` | both `exact x1` |
| ports | 644 | 644 |
| syntax check | `ok 10 scripts` | `ok 10 scripts` |
| log | `B\p12\build.log` | `B\p12L\build.log` |

Checklist: `C:\Users\JJ\Desktop\Webcraft\v31-preview-b93-12-WHAT-TO-TEST.txt` (84,726 bytes, sha256 `4581C2993929D0A9EF8D9D9ACF33B8EE03DCD71624F5CD84E1F866E192572887`).
- First check: the avatar's and blocks' proportions, and copying 3 `[B93-12] view` lines, then one more after a window resize, plus the `graphics:` and `GL ... canvas` lines.
- Second check: the icons, the `[B93-12]` XML line, no javax/xml soft-stubs, and screenshots of both buttons.
- Then b93-11's checklist.

## 4. Untested

- No browser run. Not shown: the icons drawing (PolyCompose's SvgDoc on the new classes), the 271 line in JJ's page, or the cause of the squish and the 1-FPS look.
- `shortcut:` MiniXml is a non-validating DOM that covers what the pack's XML users call. A mod calling a DOM member outside `xmlrefs.txt` gets a missing-method error where it got a soft stub before. Extend the interfaces if one shows up.
