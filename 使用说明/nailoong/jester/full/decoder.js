'use strict';
// Single decoder for the live viewer and the exported GIFs. Read the actual device payloads.
window.cardDecoder=async function(row,signal){
 const data=await fetch(row.src,{signal});
 if(!data.ok)throw Error('读取表情失败，请重试');
 let frame,destroy=()=>{},warm=()=>{};
 if(!row.type){
  const json=await data.json();signal.throwIfAborted();
  const surface=document.createElement('canvas');surface.width=json.w;surface.height=json.h;
  const inst=lottie.loadAnimation({animationData:json,renderer:'canvas',autoplay:false,loop:false,
    rendererSettings:{context:surface.getContext('2d'),clearCanvas:true}});
  destroy=()=>inst.destroy();
  let last=-1;
  await new Promise((ok,fail)=>{
    const timer=setTimeout(()=>fail(Error('矢量动画加载超时')),10000);
    const stop=()=>{clearTimeout(timer);destroy();fail(new DOMException('Closed','AbortError'))};
    signal.addEventListener('abort',stop,{once:true});
    function finish(e){signal.removeEventListener('abort',stop);clearTimeout(timer);e?fail(e):ok()}
    inst.addEventListener('DOMLoaded',()=>finish());
    inst.addEventListener('data_failed',()=>finish(Error('动画格式错误')));
  });
  frame=async i=>{if(i!==last){inst.goToAndStop(i,true);last=i}return surface};
 }else{
  const bytes=await data.arrayBuffer();signal.throwIfAborted();
  const view=new DataView(bytes),n=view.getUint32(4,true),cache=new Map();
  if(n!==row.frames||view.getUint32(0,true)!==8+8*n)throw Error('索引与帧数不一致');
  const load=i=>{
    if(cache.has(i))return cache.get(i);
    let p=8+i*8, start=view.getUint32(p,true),size=view.getUint32(p+4,true);
    if(start+size>bytes.byteLength||!size)throw Error('图像数据超出索引范围');
    const task=createImageBitmap(new Blob([new Uint8Array(bytes,start,size)],{type:'image/jpeg'}));
    cache.set(i,task);return task;
  };
  const drop=i=>{cache.get(i).then(img=>img.close(),()=>{});cache.delete(i)};
  destroy=()=>Array.from(cache.keys()).forEach(drop);
  warm=i=>{for(let j=0;j<Math.min(7,n);j++)load((i+j)%n).catch(()=>{})};
  frame=async i=>{
    for(const k of cache.keys())if((k-i+n)%n>=7)drop(k);
    warm(i);return load(i)
  };
 }
 if(signal.aborted){destroy();signal.throwIfAborted()}
 signal.addEventListener('abort',destroy,{once:true});warm(0);
 return {row,async draw(c,i,x=0,y=0,w=448,h=384){
   signal.throwIfAborted();const src=await frame(i);signal.throwIfAborted();
   c.save();c.fillStyle='black';c.fillRect(x,y,w,h);
   c.translate(x+w*.5,y+h*.5);c.rotate(-Math.PI/2);c.imageSmoothingQuality='high';c.drawImage(src,-h*.5,-w*.5,h,w);c.restore()
 }};
};
