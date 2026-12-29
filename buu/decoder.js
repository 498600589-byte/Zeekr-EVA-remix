/* Decode the original EVA payload locally. Every archive entry is wrapped as a
   separate base64 script so that neither a web server nor fetch() is required. */
'use strict';
(function(){
  const waiting=new Map();
  const code=id=>String(id).padStart(3,'0');
  window.emojiData=(id,encoded)=>{
    let job=waiting.get(id);
    if(!job)return;
    try{
      const binary=atob(encoded),data=new Uint8Array(binary.length);
      for(let i=0;i<binary.length;i++)data[i]=binary.charCodeAt(i);
      job.resolve(data);
    }catch(err){job.reject(err)}
  };
  function loadData(id){
    if(waiting.has(id))return waiting.get(id).promise;
    const script=document.createElement('script'),job={};
    const promise=new Promise((resolve,reject)=>{
      Object.assign(job,{resolve,reject});waiting.set(id,job);
      script.onerror=()=>reject(Error('请先完整解压画廊，再打开 index.html'));
      script.onload=()=>reject(Error('未能读取该编号的资源'));
      script.src='media/'+code(id)+'.js';
      document.head.appendChild(script);
    });
    job.promise=promise.finally(()=>{script.remove();waiting.delete(id)});
    return job.promise;
  }
  const imageOf=async blob=>{
    if(window.createImageBitmap)return createImageBitmap(blob);
    const im=new Image(),url=URL.createObjectURL(blob);
    try{im.src=url;await im.decode();return im}finally{URL.revokeObjectURL(url)}
  };
  async function makeJPEG(row,bytes){
    const index=new DataView(bytes.buffer),n=index.getUint32(4,true),cache=new Map();
    if(n!==row.frames||index.getUint32(0,true)!==8+8*n)throw Error('帧数不符');
    function prep(i){
      if(cache.has(i))return cache.get(i);
      const start=index.getUint32(i*8+8,true),size=index.getUint32(i*8+12,true);
      if(start+size>bytes.length||!size)throw Error('帧索引超出了文件长度');
      const job=imageOf(new Blob([bytes.subarray(start,start+size)],{type:'image/jpeg'}));
      cache.set(i,job);
      return job;
    }
    function drop(i){
      cache.get(i).then(b=>b.close?.(),()=>{});
      cache.delete(i);
    }
    return {
      get(i){
        for(const k of cache.keys())if((k-i+n)%n>=6)drop(k);
        for(let j=0;j<Math.min(n,6);j++)prep((i+j)%n).catch(()=>{});
        return prep(i);
      },
      dispose(){for(const k of cache.keys())drop(k)}
    };
  }
  async function makeVector(row,bytes){
    const data=JSON.parse(new TextDecoder().decode(bytes));
    const surface=document.createElement('canvas');
    surface.width=data.w;surface.height=data.h;
    const inst=lottie.loadAnimation({animationData:data,renderer:'canvas',autoplay:false,loop:false,
      rendererSettings:{context:surface.getContext('2d',{willReadFrequently:true}),clearCanvas:true}});
    let problem;
    inst.addEventListener('error',()=>{problem=Error('矢量绘制失败')});
    try{
      await new Promise((ok,fail)=>{
        const timeout=setTimeout(()=>fail(Error('矢量加载超时')),8000);
        const done=()=>{clearTimeout(timeout);ok()};
        inst.addEventListener('DOMLoaded',done);
        inst.addEventListener('data_failed',()=>{clearTimeout(timeout);fail(Error('矢量数据不完整'))});
        if(inst.isLoaded)done();
      });
    }catch(err){inst.destroy();throw err}
    return {
      get(i){
        // goToAndStop expects an offset from the in point, including for multi-part clips.
        inst.goToAndStop(i,true);
        if(problem)throw problem;
        return surface;
      },
      dispose(){inst.destroy()}
    };
  }
  window.openClip=async(row,signal)=>{
    const bytes=await loadData(row.id);
    if(signal.aborted)return;
    const clip=await (row.type?makeJPEG:makeVector)(row,bytes);
    if(signal.aborted){clip.dispose();return}
    signal.addEventListener('abort',()=>clip.dispose(),{once:true});
    return {row,async draw(canvas,i,valid=()=>true){
      if(signal.aborted)return;
      const raw=await clip.get(i);
      if(signal.aborted||!valid())return;
      const ctx=canvas.getContext('2d'),w=canvas.width,h=canvas.height;
      ctx.save();ctx.setTransform(0,-1,1,0,0,h);
      ctx.fillStyle='#000';ctx.fillRect(0,0,h,w);
      ctx.imageSmoothingQuality='high';ctx.drawImage(raw,0,0,h,w);
      ctx.restore();
    }};
  };
})();
