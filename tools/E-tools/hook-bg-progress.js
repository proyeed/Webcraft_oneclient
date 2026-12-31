,((V,q)=>{try{
// E4 033: background Java threads (translator fibers) must keep running while the game's main thread is blocked.
// Webcraft steps the fibers only from Minecraft.runTick (client) / MinecraftServer.tickServer (server) and from a main-thread
// CompletableFuture wait. When the main thread itself waits inside a tick or a frame for work that a fiber has to do (C2ME's
// managedBlock on c2me-sched's tasks; the client's first TitleScreen frame, E-fp2: 48 fibers RUNNABLE and frozen from 121.7 s on),
// runTick/tickServer never comes round again, no fiber runs, and the game stops with every JS thread idle.
// On a JVM those threads run concurrently with the blocked main thread. Here, whenever no fiber step has happened for 50 ms and
// no fiber or native call is running, the same scheduler step Webcraft uses at runTick is taken from a timer, so RUNNABLE fibers
// and timed waits progress. Nothing is skipped: it is Webcraft's own stepBackgroundThreads with its own budget.
if(!q||typeof q.stepBackgroundThreads!=="function"||q.__e033)return;q.__e033=1;
const os=q.stepBackgroundThreads;let last=Date.now(),n=0,logged=0;
q.stepBackgroundThreads=function(...a){last=Date.now();return os.apply(this,a)};
const side=(()=>{try{return typeof document==="undefined"?"server/worker":"client/page"}catch(x){return"?"}})();
const tick=()=>{try{if(Date.now()-last>=50&&!q._bgSteppingFromMain&&!q._bgActiveFiber&&!(q._bgNativeDepth>0)&&!(q._execDepth>0)&&q.hasBackgroundWork()){
q._bgSteppingFromMain=!0;try{os.call(q,10)}finally{q._bgSteppingFromMain=!1}last=Date.now();n++;
if(n===1||n===100||n===1000||n%10000===0){logged++;console.info("[E-033] "+side+": background threads stepped from the timer "+n+" time(s) while the main thread did not step them")}}}catch(x){console.warn("[E-033] background step failed: "+x)}
setTimeout(tick,25)};
setTimeout(tick,25);
}catch(__x){console.warn("[E-033] install failed: "+__x)}})(V,ee)
