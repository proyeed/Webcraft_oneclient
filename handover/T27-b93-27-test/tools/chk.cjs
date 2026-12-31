const fs=require('fs');const s=fs.readFileSync(process.argv[2],'utf8');new Function('return ('+s+')');console.log('syntax ok')
