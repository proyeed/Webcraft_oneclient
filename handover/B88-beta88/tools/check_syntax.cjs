// check_syntax.cjs FILE...: parse each file as a script (what node --check does), print ok or the error
const fs=require('fs'),vm=require('vm');let bad=0;
for(const f of process.argv.slice(2)){try{new vm.Script(fs.readFileSync(f,'utf8'),{filename:f});console.log('syntax ok',f)}catch(e){bad++;console.log('SYNTAX ERROR',f,e.message)}}
process.exitCode=bad?1:0;
