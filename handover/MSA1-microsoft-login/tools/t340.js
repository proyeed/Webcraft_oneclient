// t340: checks recipe 340 in a built bridge. Usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t340.js <js_bridge.js>
// 1) each site is present once and the offline expression is still there as the fallback;
// 2) the helper, cut from the built file and run with stand-ins, returns the real UUID only when the vault is
//    linked AND its name is the player's name, else null (so the offline UUID path runs unchanged).
const fs = require("fs");
const src = fs.readFileSync(process.argv[2], "utf8");
let fails = 0;
const ok = (n, c, x) => { console.log((c ? "ok   " : "FAIL ") + n + (c ? "" : "  " + (x || ""))); if (!c) fails++; };
const marks = ["msa1Name)||ht[$m+\"UUID\"]", "(l[$m+\"UUID\"].staticMethods,e)||l[$m+\"UUID\"]",
  "(ht[$m+\"UUID\"].staticMethods,e)||ht[$m+\"UUID\"].staticMethods.nameUUIDFromBytes(sg.encodeUtf8(\"OfflinePlayer:\"+e)),ot._cachedUuidName=e",
  "(ht[$m+\"UUID\"].staticMethods,t)||ht[$m+\"UUID\"].staticMethods.nameUUIDFromBytes(sg.encodeUtf8(\"OfflinePlayer:\"+t)),ot._mcGameProfile="];
marks.forEach((m, i) => ok("site " + i + " present x1", src.split(m).length - 1 === 1, src.split(m).length - 1));
ok("getAccessToken still redacted (User)", src.includes('getAccessToken(){return wg("bridge_read","User.getAccessToken","redacted")'));
ok("helper copies = 4", src.split("((msa1S,msa1N)=>{").length - 1 === 4);
const start = src.indexOf("((msa1S,msa1N)=>{");
const end = src.indexOf("return null}})", start) + "return null}})".length;
const helper = eval(src.slice(start, end));
const S = { fromString: (s) => ({ uuid: s }) };
const logs = []; const oldInfo = console.info; console.info = (m) => logs.push(m);
globalThis.__webcraftAuthVault = undefined;
ok("no vault -> null", helper(S, "Player") === null);
globalThis.__webcraftAuthVault = { getPublicProfile: () => ({ linked: false, username: "", uuid: "" }) };
ok("not linked -> null", helper(S, "Player") === null);
globalThis.__webcraftAuthVault = { getPublicProfile: () => ({ linked: true, username: "JJsRealName", uuid: "01234567-89ab-cdef-0123-456789abcdef", authMode: "relay" }) };
ok("linked, other name -> null", helper(S, "Player") === null);
const u = helper(S, "JJsRealName");
ok("linked, same name -> real UUID", u && u.uuid === "01234567-89ab-cdef-0123-456789abcdef", JSON.stringify(u));
helper(S, "JJsRealName");
ok("one [MSA1] log line, no token", logs.length === 1 && /^\[MSA1\] mods see the signed-in account JJsRealName \(01234567-/.test(logs[0]), logs.join("|"));
globalThis.__webcraftAuthVault = { getPublicProfile: () => { throw new Error("x"); } };
ok("vault throws -> null", helper(S, "JJsRealName") === null);
console.info = oldInfo;
console.log(fails ? fails + " FAIL" : "t340 ALL PASS");
process.exit(fails ? 1 : 0);
