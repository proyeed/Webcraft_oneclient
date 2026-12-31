// check that S2-070's kts "original" text is in TeaVM's generated runtime and the fixed text parses
const fs=require('fs');const rt=fs.readFileSync(process.argv[2],'utf8');const kts=fs.readFileSync(process.argv[3],'utf8');
const m=kts.match(/val takeStackOriginal = """\r?\n([\s\S]*?)""".trimStart\(\)[\s\S]*?val takeStackFixed = """\r?\n([\s\S]*?)""".trimStart\(\)/);
const o=m[1].replace(/\r\n/g,'\n'),f=m[2].replace(/\r\n/g,'\n');
console.log('original found', rt.split(o).length-1,'times');const out=rt.replace(o,f);
try{new Function(out);console.log('patched runtime parses');}catch(e){console.log('PARSE ERROR',e.message)}
