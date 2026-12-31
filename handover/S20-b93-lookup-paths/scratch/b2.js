function Zm(e){if(null==e)return"null";if("string"==typeof e)return e;return String(e)}
function Dr(e,t){e=String(null==e?"":e).trim();if(!e||"/"===e)return"/";if(!/(?:\\|^\.|\/[/.]|\/$)/.test(e))return"/"===e[0]?e:"/"+e;for(var r=e.replace(/\\/g,"/").split("/"),n=[],i=0;i<r.length;i++){var a=r[i];if(a&&"."!==a)if(".."===a){if(0<n.length)n.pop();else if(!0===t)return null}else n.push(a)}return"/"+n.join("/")}
function mk(o){return o}
function L(e){return mk({_path:Dr(e),_relative:!1})}function Ee(e){for(var t=String(e||"").replace(/\\/g,"/").split("/"),r=[],n=0;n<t.length;n++){var i=t[n];i&&"."!==i&&(".."===i?0<r.length&&".."!==r[r.length-1]?r.pop():r.push(".."):r.push(i))}return 0<r.length?r.join("/"):""}function T(e){return mk({_path:Ee(e),_relative:!0})}
var R0=function(e){var t=!(!e||"object"!=typeof e||void 0===e._path),r=t?String(e._path||""):Zm(e).replace(/\\/g,"/");return r&&"."!==r?t&&e._relative||"/"!==r.charAt(0)?(e=(t=2<(t=this._path||(this._relative?"":"/")).length&&"/."===t.slice(-2)?t.slice(0,-2):t)?t+"/"+r:r,(this._relative?T:L)(e)):L(r):this};
var R1=function(e){var t=!(!e||"object"!=typeof e||void 0===e._path),r=t?String(e._path||""):(r=Zm(e),r.indexOf("\\")<0?r:r.replace(/\\/g,"/"));return r&&"."!==r?t&&e._relative||47!==r.charCodeAt(0)?(e=(t=2<(t=this._path||(this._relative?"":"/")).length&&46===t.charCodeAt(t.length-1)&&47===t.charCodeAt(t.length-2)?t.slice(0,-2):t)?t+"/"+r:r,(this._relative?T:L)(e)):L(r):this};
function M(e){e=String(e||"").toLowerCase();return 0<=e.indexOf("auth-vault")||0<=e.indexOf("auth_vault")||0<=e.indexOf("webcraft_vault")||0<=e.indexOf("ms_token")||0<=e.indexOf("microsoft_token")||0<=e.indexOf("launcher_accounts")}
var g={kind(e){if("string"==typeof e&&e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8)))return 0;return 1}};
function ex0(e){e=Dr(e);return g?!M(e)&&0!==g.kind(e):null}
function ex1(e){e=Dr(e);return g?(e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8))?0!==g.kind(e)&&!M(e):!M(e)&&0!==g.kind(e)):null}
var bases=[];for(var i=0;i<60;i++)bases.push({_path:"/_modjar/mod-number-"+i,_relative:false});var names=[];for(i=0;i<500;i++)names.push("assets/minecraft/sounds/entity/zombie/step"+i+".ogg");
function bench(f,N){var t=process.hrtime.bigint(),s=0;for(var k=0;k<N;k++){var p=f.call(bases[k%60],names[k%500]);s+=p._path.length}return Number(process.hrtime.bigint()-t)/N}
function bench2(f,N){var t=process.hrtime.bigint(),s=0;for(var k=0;k<N;k++){s+=f(bases[k%60]._path+"/"+names[k%500])?1:0}return Number(process.hrtime.bigint()-t)/N}
for(var r=0;r<3;r++)console.log("resolve old",bench(R0,2e6).toFixed(1),"new",bench(R1,2e6).toFixed(1),"| exists old",bench2(ex0,2e6).toFixed(1),"new",bench2(ex1,2e6).toFixed(1),"ns");
