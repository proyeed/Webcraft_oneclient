const T=require(process.argv[2]); let R; try{R=T.createRuntime();}catch(e){console.log('createRuntime err',e&&e.stack);process.exit(0)}
const ks=new Set(); let o=R; while(o&&o!==Object.prototype){Object.getOwnPropertyNames(o).forEach(k=>ks.add(k)); o=Object.getPrototypeOf(o);}
console.log([...ks].filter(k=>/define|load|invoke|Class|run|step|Jar|bytes/i.test(k)).join(' '));
