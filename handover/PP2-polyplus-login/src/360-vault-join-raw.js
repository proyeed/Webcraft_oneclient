/* PP2 360: inserted into the sealed vault's public object (inline/0.js), next to joinServer.
   joinServerRaw(serverId, uuid): a mod's own Mojang session join (PolyPlus picks a 32-letter id that
   joinServer's hex check refuses). Same checks as joinServer (UUID must be the vaulted one, 6 joins per 10 s).
   Direct session: the vault posts to sessionserver itself. Relay session: the vault's own sealed relay RPC (fi)
   sends /auth/join {serverId, raw:true} with the account blob injected inside the vault. The caller only gets
   {ok, status, error}; no token leaves the vault. Names are the vault's own minified bindings in that scope:
   G resolve, re seal, Xn uuid32, m vault, ie audit, nr now, jr join stamps, s shift, Y push, $ then, ai refresh,
   ee nullObj, te setProp, ni direct auth http, Ln stringify, v scrub, fi relay RPC, In safe localStorage get, y localStorage. */
},enumerable:!0,writable:!1,configurable:!1},joinServerRaw:{value:function(pp2Sid,pp2Uuid){
var sid="string"==typeof pp2Sid?pp2Sid.trim():"";
if(!/^[A-Za-z0-9_-]{1,64}$/.test(sid))return ie("join_invalid_server_id",sid,"malformed raw serverId rejected"),G(re({ok:!1,status:400,error:"Invalid serverId"}));
var o=Xn(pp2Uuid||m.uuid);
if(!o)return G(re({ok:!1,status:400,error:"Invalid selectedProfile UUID"}));
if(m.uuid&&o!==m.uuid)return ie("join_uuid_mismatch",o,"selectedProfile does not match active vaulted account"),G(re({ok:!1,status:403,error:"selectedProfile UUID mismatch"}));
for(var r=nr();jr.length&&1e4<r-jr[0];)s(jr);
if(6<=jr.length)return ie("join_rate_limit",sid,"joinServer rate limit exceeded"),G(re({ok:!1,status:429,error:"joinServer rate limit exceeded"}));
Y(jr,r);
if(m.mcAccessToken)return $(ai(!1),function(e){if(!e.ok)return re({ok:!1,status:401,error:v(e.error||"Session refresh failed")});var h=ee();te(h,"Content-Type","application/json");te(h,"Accept","application/json");return $(ni("https://sessionserver.mojang.com/session/minecraft/join",{method:"POST",headers:h,body:Ln({accessToken:m.mcAccessToken,selectedProfile:o,serverId:sid})}),function(e){return 204===e.status||200===e.status?re({ok:!0,status:e.status,transport:e.transport}):re({ok:!1,status:0|e.status,error:v(e.error||"Mojang sessionserver join failed (HTTP "+(0|e.status)+")")})})});
if(m.relayAccount){var u=In(y,"minecraft_web:relay.selected")||"";if(!u)return G(re({ok:!1,status:0,error:"No Relay selected -- pick the MSA1 relay in Relays"}));
return $(fi(u,"/auth/join",Ln({serverId:sid,raw:!0,selectedProfile:o})),function(e){return 200===e.status?re({ok:!0,status:204,transport:"relay"}):re({ok:!1,status:0|e.status,error:v(String(e.bodyJson||"").slice(0,300))})})}
return G(re({ok:!1,status:401,error:"Not signed in with a Microsoft account"}))
},enumerable:!0,writable:!1,configurable:!1},signOut:{value:function(){
