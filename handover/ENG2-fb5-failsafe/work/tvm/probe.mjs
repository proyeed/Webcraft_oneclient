// ENG2: run eng2.Probe (javac bytes) inside Webcraft b93's own JVM translator + bridge, as hidden_class_and_executor.test.mjs does.
import fs from "node:fs";
import vm from "node:vm";
const SRC = "C:/Users/JJ/.kiro/crew/workspace/webcraft-b93src/target_teavm_263/wasm-gc/";
const ctx = vm.createContext({ console, TextEncoder, TextDecoder, URL, URLSearchParams, performance, setTimeout, clearTimeout, atob, btoa, crypto: globalThis.crypto });
ctx.window = ctx.self = ctx;
vm.runInContext(fs.readFileSync(SRC + "minecraft-web-jvm-translator.js", "utf8"), ctx, { filename: "minecraft-web-jvm-translator.js" });
vm.runInContext(fs.readFileSync(SRC + "minecraft-web-jvm-bridge.js", "utf8"), ctx, { filename: "minecraft-web-jvm-bridge.js" });
const rt = ctx.EaglerJvmTranslator.getSharedRuntime();
const dir = process.argv[2];
for (const n of ["Holder", "Probe"]) rt.defineClass(ctx.EaglerJvmTranslator.parseClass(new Uint8Array(fs.readFileSync(dir + "/eng2/" + n + ".class"))));
let out;
try {
  out = rt.invokeStatic("eng2/Probe", "run", "()Ljava/lang/String;", []);
} catch (e) {
  console.log("THREW", e && (e.__cls || e.message || String(e)));
  process.exit(1);
}
const s = typeof out === "string" ? out : (rt._jsString ? rt._jsString(out) : String(out));
console.log("translator sha256", (await import("node:crypto")).createHash("sha256").update(fs.readFileSync(SRC + "minecraft-web-jvm-translator.js")).digest("hex").slice(0, 16));
console.log("result:", s);
