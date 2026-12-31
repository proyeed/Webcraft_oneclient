// T36 test-side sampler (measures only): once a second, log the loading-screen countdown box (#s7-load-note: its
// aria-label carries the plain text that S11 paints as digit wheels; hidden -> "") and any BLK2 (recipe 790) card text,
// each when it changes. Lines start with [T36cd] / [T36card] and carry performance.now() in seconds.
(()=>{try{if(window.top!==window)return;let lastCd=null,lastCard=null;
function cdText(){try{const d=document.getElementById('s7-load-note');if(!d||d.hidden)return '';return (d.getAttribute('aria-label')||d.textContent||'').replace(/\s+/g,' ').trim().slice(0,300)}catch(e){return 'err:'+e}}
function tick(){try{const s=(performance.now()/1e3).toFixed(1);const c=cdText();if(c!==lastCd){lastCd=c;console.info('[T36cd] t='+s+' text='+JSON.stringify(c))}
const b=document.querySelector('[data-blk2]');let k='';if(b){const st=getComputedStyle(b);k=(st.display==='none'||st.visibility==='hidden'||b.hidden)?'':(b.innerText||b.textContent||'').replace(/\s+/g,' ').trim().slice(0,400)}
if(k!==lastCard){lastCard=k;console.info('[T36card] t='+s+' text='+JSON.stringify(k))}}catch(e){}}
setInterval(tick,1000)}catch(e){}})();
// T36: presented-frame counter (pass-through wrappers, same this/args/return): frames drawn on #game_frame via WebGPU
// getCurrentTexture or WebGL2 clear; one [T36fr] line every 10 s with the count in that window, backend and visibility.
(()=>{try{if(window.top!==window)return;let n=0,be='-';const G=c=>{try{return !!c&&c.id==='game_frame'}catch(e){return false}};
if(window.GPUCanvasContext){const o=GPUCanvasContext.prototype.getCurrentTexture;GPUCanvasContext.prototype.getCurrentTexture=function(){if(G(this.canvas)){n++;be='webgpu'}return o.apply(this,arguments)}}
if(window.WebGL2RenderingContext){const o=WebGL2RenderingContext.prototype.clear;WebGL2RenderingContext.prototype.clear=function(){if(G(this.canvas)){n++;be='webgl2'}return o.apply(this,arguments)}}
let t0=performance.now();setInterval(()=>{const t=performance.now();console.info('[T36fr] t='+(t/1e3).toFixed(1)+' frames='+n+' in '+((t-t0)/1e3).toFixed(1)+'s backend='+be+' vis='+document.visibilityState);n=0;t0=t},10000)}catch(e){}})();
