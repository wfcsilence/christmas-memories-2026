// Historical scenes use their unchanged original bundled renderer. Only transport is split.
(async()=>{
 const tag=document.currentScript,model=tag.dataset.model,target=tag.dataset.target;
 try{
  const res=await fetch(model);if(!res.ok)throw Error('HTTP '+res.status);
  let bytes=new Uint8Array(await res.arrayBuffer());
  if(tag.dataset.format==='raw'&&bytes[0]===31&&bytes[1]===139){
   if(!window.DecompressionStream)throw Error('当前浏览器不支持历史模型的压缩加载');
   bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  }
  if(window.cmLight)return;
  let encoded;if(typeof bytes.toBase64==='function')encoded=bytes.toBase64();else{let chunks=[];for(let i=0;i<bytes.length;i+=32766)chunks.push(btoa(String.fromCharCode(...bytes.subarray(i,i+32766))));encoded=chunks.join('')}
  if(target==='bin')bin=encoded;else document.getElementById('modelbin').textContent=encoded;
  const app=document.createElement('script');app.src=tag.dataset.bundle;app.onerror=()=>{throw Error('渲染器加载失败')};document.body.appendChild(app);
 }catch(e){console.error(e);if(typeof window.cmStartLight==='function'){window.cmStartLight();return}const load=document.getElementById('load');if(load){load.textContent='历史场景加载失败，请刷新或下载离线版。';load.hidden=false}}
})();
