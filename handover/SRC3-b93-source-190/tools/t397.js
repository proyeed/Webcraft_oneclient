const fs=require('fs');globalThis.window=globalThis;
const code=fs.readFileSync(process.argv[2],'utf8');eval(code);
for(const [nm,p] of [['src classes263m',process.argv[3]],['release',process.argv[4]]]){
 window.__rld1Wasm.patched=0;window.__rld1Wasm.already=0;
 const u=new Uint8Array(fs.readFileSync(p));const v0=WebAssembly.validate(u);
 window.__rld1FixWasm(u);const W=window.__rld1Wasm;
 console.log(nm,'patched',W.patched,'at',W.at,'valid before',v0,'after',WebAssembly.validate(u));
 window.__rld1FixWasm(u);console.log(nm,'second pass already',window.__rld1Wasm.already);
}
