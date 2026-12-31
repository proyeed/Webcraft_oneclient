()=>{const g=self.__e8gl;if(!g)return{err:'no __e8gl (E_INIT not loaded or no WebGL2 in page)'};const d=g.dump();console.log('[E8-glwatch] '+JSON.stringify(d));
return{now:d.now,fails:d.fails,firstFail:d.firstFail,nullBinds:d.nullBinds,firstNullBind:d.firstNullBind,deadBinds:d.deadBinds,small:d.small.length,near:d.deletesNearFirstFail.length}}
