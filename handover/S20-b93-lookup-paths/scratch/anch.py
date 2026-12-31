b=open(r'src\s19L\jvm_js_bridge.js',encoding='utf-8').read()
for a in ['isDirectory(e){e=Dr(e);return g?!M(e)&&2===g.kind(e):!!b()[e]},isFile(e){e=Dr(e);return g?!M(e)&&1===g.kind(e):null!==O(e)},exists(e){e=Dr(e);return g?!M(e)&&0!==g.kind(e):null!==O(e)||!!b()[e]}',
 'R.resolve=function(e){var t=!(!e||"object"!=typeof e||void 0===e._path),r=t?String(e._path||""):Zm(e).replace(/\\\\/g,"/");return r&&"."!==r?t&&e._relative||"/"!==r.charAt(0)?(e=(t=2<(t=this._path||(this._relative?"":"/")).length&&"/."===t.slice(-2)?t.slice(0,-2):t)?t+"/"+r:r,(this._relative?T:L)(e)):L(r):this},',
 'rel:e.replace(/^\\/+|\\/+$/g,"")}:null;"string"==typeof k&&(ae.__k=k',
 '{normalize:Dr,']:
    print(b.count(a), a[:60])
