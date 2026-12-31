const fs=require('fs'),vm=require('vm');const t=fs.readFileSync(process.argv[2],'utf8');try{new vm.Script(t);console.log('syntax ok',t.length)}catch(e){console.log('SYNTAX',e.message)}
