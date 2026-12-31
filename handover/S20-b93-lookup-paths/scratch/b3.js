function M0(e){e=String(e||"").toLowerCase();return 0<=e.indexOf("auth-vault")||0<=e.indexOf("auth_vault")||0<=e.indexOf("webcraft_vault")||0<=e.indexOf("ms_token")||0<=e.indexOf("microsoft_token")||0<=e.indexOf("launcher_accounts")}
var NA=/[^\x00-\x7f]/,VR=/auth-vault|auth_vault|webcraft_vault|ms_token|microsoft_token|launcher_accounts/i;
function M1(e){var s=String(e||"");return NA.test(s)?M0(s):VR.test(s)}
var paths=[];for(var i=0;i<500;i++)paths.push("/_modjar/mod-number-"+(i%60)+"/assets/minecraft/sounds/entity/zombie/step"+i+".ogg");
function b(f,N){var t=process.hrtime.bigint(),s=0;for(var k=0;k<N;k++){s+=f(paths[k%500])?1:0}return Number(process.hrtime.bigint()-t)/N}
for(var r=0;r<3;r++)console.log("M old",b(M0,2e6).toFixed(1),"new",b(M1,2e6).toFixed(1),"ns");
