// node a-list-engine.cjs <regex> [extractDir]  - list (and optionally extract) Webcraft engine classes matching regex
const fs=require('node:fs'),path=require('node:path');require('./unpack-engine-tool.js');const T=EaglerJvmTranslator;
const src=T.classDirectory(new Uint8Array(fs.readFileSync(path.join(__dirname,'engine-classes.wcp'))));
const re=new RegExp(process.argv[2]);const dir=process.argv[3];
for(const n of src.entries.keys()) if(re.test(n)){console.log(n);if(dir){const p=path.join(dir,n);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,T.extractZipEntry(src,src.entries.get(n),true));}}
