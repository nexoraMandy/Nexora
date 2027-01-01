// Who owns each liquidity position of the $RUBBO pool, read on-chain.   node check/liquidity.cjs
const R=__dirname+'/../../../api/',L=require(R+'_scan_lib.cjs'),PO=require(R+'_scan_pool.cjs');
const P='0xcab337cbfac8b47ea9bc19c0a2831b8dd1928869e3961ea169f9e0bbb6a02efb',DEV='0xcff3a08e96942e10fc3fc58cffbea0545489a9b0',M='0xf208f4912782fd25c7f114ca3723a2d5dd6f3bcc3ac8db5af63baa85f711d5ec';
L.on('ink',async()=>{ const v=await PO.vaultOf(P); console.log('pool manager',v.pm,'position manager',v.posm); const head=await L.head(), b0=head-Math.round((Date.now()/1000-1798644997)+600);
  const lg=await L.logs(b0,head,[M,P],{address:v.pm}); console.log(lg.length,'liquidity events since block',b0);
  const pos={}; for(const l of lg){ const s='0x'+l.topics[2].slice(26), w=i=>BigInt.asIntN(256,BigInt('0x'+l.data.slice(2+64*i,66+64*i))); const k=s+':'+BigInt('0x'+l.data.slice(2+64*3,66+64*3)); (pos[k]??={d:0n,lo:w(0),hi:w(1),n:0,tx:l.transactionHash}).d+=w(2); pos[k].n++; }
  for(const [k,x] of Object.entries(pos)){ const [s,id]=k.split(':'); let own='?'; try{ own='0x'+(await L.call('eth_call',[{to:s,data:'0x6352211e'+BigInt(id).toString(16).padStart(64,'0')},'latest'])).slice(26);}catch(e){own='none ('+String(e.message).slice(0,40)+')';}
    const t=await L.call('eth_getTransactionByHash',[x.tx]); console.log('sender',s,'id',id,'liquidity left',x.d.toString(),'range',x.lo.toString(),x.hi.toString(),'events',x.n,'owner',own,own===DEV?'= the dev':'','| added in',x.tx,'signed by',t.from); }
  const S=Object.values(pos).filter(x=>x.d>0n).length; console.log('positions open',S);
}).then(()=>process.exit(0),e=>{console.error(e);process.exit(1)});
