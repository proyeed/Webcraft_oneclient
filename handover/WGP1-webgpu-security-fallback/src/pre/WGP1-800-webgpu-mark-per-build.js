/* WGP1 (recipe 800): the WebGPU-failed mark of this tab belongs to the page build that set it. Webcraft's engine
   (WebGpuBackend.reloadWithWebGl) writes sessionStorage "minecraft-web.webgpuFailed" and every later load in the tab,
   F5 included, then starts on WebGL2. That mark never expired, so a failure of one build (b93-36s: the
   "createWindow is not for mods" SecurityException) kept every later build in the tab on WebGL2. Here the mark is tied
   to the page that wrote it ("webcraft.wgp1.webgpuFailedBy" = path + file date, written on pagehide), and a mark from
   another page build, or from a page before WGP1, is removed before the engine reads it, so this build tries WebGPU
   once. A mark this same page wrote stays: a real GPU failure keeps WebGL2 on reload, as the engine designed. */
(function(){try{var w1S=window.sessionStorage;if(!w1S)return;var w1F="minecraft-web.webgpuFailed",w1O="webcraft.wgp1.webgpuFailedBy",
w1Id=String(location.pathname||"")+"|"+String(document.lastModified||""),w1M=w1S.getItem(w1F),w1B=w1S.getItem(w1O);
if(null!==w1M){if(w1B!==w1Id){w1S.removeItem(w1F);w1S.removeItem(w1O);console.info("[WGP1] removed the WebGPU-failed mark of an earlier page build in this tab ("+(null===w1B?"written before WGP1":"by "+w1B)+"; reason: "+String(w1M).slice(0,200)+"); this load tries WebGPU")}
else console.info("[WGP1] WebGPU-failed mark from this page build kept (reason: "+String(w1M).slice(0,200)+"); this load stays on WebGL2")}
addEventListener("pagehide",function(){try{null!==w1S.getItem(w1F)&&null===w1S.getItem(w1O)&&w1S.setItem(w1O,w1Id)}catch(w1E){}})}catch(w1E){}})();
