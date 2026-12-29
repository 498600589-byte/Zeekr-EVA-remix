'use strict';
(() => {
  const el=id=>document.getElementById(id);
  const canvas=el('face'), ctx=canvas.getContext('2d',{alpha:false});
  const rows=(window.fullCatalog||[]).map(row=>({...row,id:Number(row.id),type:Number(row.type)})).sort((a,b)=>a.id-b.id);
  const number=id=>String(id).padStart(3,'0');
  const inScope=(row,value)=>value==='all'||(value==='hands'?row.hands:(row.id<=116?'main':'extras')===value);
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  const narrow=matchMedia('(max-width: 800px)');
  const entrySeconds=window.evaEntrance?.seconds||3.35;
  const cards=new Map();
  let selected,visible=[],scope=new URLSearchParams(location.search).has('hands')?'hands':'all',request,source;
  let playing=!reduced.matches,t=0,last=0,raf=0,cycles=0,interlude=false;
  let resumeTime=0,afterEntry=false;
  el('automatic').checked=!reduced.matches;

  function status(text=''){
    el('status').textContent=text;
    el('status').hidden=!text;
  }
  if(!rows.length){
    status('表情目录尚未就绪，请稍后刷新。');
    return;
  }

  // Both file formats store a portrait picture rotated 90° clockwise.
  function upright(image){
    ctx.save();
    ctx.fillStyle='#000';ctx.fillRect(0,0,448,384);
    ctx.translate(224,192);ctx.rotate(-Math.PI/2);
    ctx.drawImage(image,-192,-224,384,448);
    ctx.restore();
  }

  async function vector(response,signal) {
    const data=await response.json();
    signal.throwIfAborted();
    const raw=document.createElement('canvas');
    raw.width=data.w;raw.height=data.h;
    const anim=lottie.loadAnimation({animationData:data,renderer:'canvas',autoplay:false,loop:false,
      rendererSettings:{context:raw.getContext('2d'),clearCanvas:true}});
    signal.addEventListener('abort',()=>anim.destroy(),{once:true});
    await new Promise((resolve,reject)=>{
      const fail=()=>reject(Error('动画加载失败'));
      signal.addEventListener('abort',fail,{once:true});
      anim.addEventListener('DOMLoaded',resolve);
      anim.addEventListener('data_failed',fail);
      anim.addEventListener('error',fail);
    });
    const length=Math.round(data.op-data.ip);
    if(!(length>0&&data.fr>0))throw Error('动画帧数无效');
    let previous=-1;
    return {length,fps:data.fr,draw(frame,force){
      if(previous===frame&&!force)return;
      if(previous!==frame)anim.goToAndStop(frame,true);
      upright(raw);previous=frame;
    }};
  }

  // Decode only the current JPEG and a short look-ahead, not the whole DAT.
  async function frames(response,signal,fps){
    const bytes=await response.arrayBuffer(),index=new DataView(bytes);
    signal.throwIfAborted();
    const offset=index.getUint32(0,true),length=index.getUint32(4,true);
    if(!length||offset!==8+8*length||offset>=bytes.byteLength)throw Error('帧索引无效');
    const images=new Map();
    let current=-1;
    signal.addEventListener('abort',()=>{
      images.forEach(item=>item.image?.close());
      images.clear();
    },{once:true});
    const count=Math.min(length,8);
    function start(i){
      if(images.has(i))return images.get(i);
      const a=index.getUint32(8+i*8,true),size=index.getUint32(12+i*8,true);
      if(a<offset||size<2||a+size>bytes.byteLength)throw Error('帧数据无效');
      const item={};
      images.set(i,item);
      const blob=new Blob([new Uint8Array(bytes,a,size)],{type:'image/jpeg'});
      item.promise=createImageBitmap(blob).then(bitmap=>{
        if(images.get(i)!==item||signal.aborted){bitmap.close();return;}
        item.image=bitmap;
        if(current===i&&!interlude)upright(bitmap);
      }).catch(()=>{
        item.failed=true;
        if(current===i&&!signal.aborted)status('有一帧未能解码');
      });
      return item;
    }
    for(let i=0;i<count;i++)start(i);
    await images.get(0).promise;
    signal.throwIfAborted();
    if(!images.get(0).image)throw Error('首帧未能解码');
    return {length,fps:fps||25,draw(frame,force){
      if(current===frame&&!force)return;
      current=frame;
      for(const [i,item] of images){
        if((i-frame+length)%length>=count){item.image?.close();images.delete(i);}
      }
      const item=start(frame);
      if(item.image)upright(item.image);
      if(item.failed)status('有一帧未能解码');
      for(let j=1;j<count;j++)start((frame+j)%length);
    }};
  }

  function duration(){return interlude?entrySeconds:source.length===1?2:source.length/source.fps;}
  function draw(force=false){
    if(!source)return;
    const d=duration();
    if(interlude)window.drawInterlude(ctx,t/d,t);
    else source.draw(Math.min(source.length-1,Math.floor(t*source.fps)),force);
    el('progress').value=Math.round(1000*t/d);
    el('time').textContent=t.toFixed(2)+' / '+d.toFixed(2);
  }
  function queue(){
    if(playing&&source&&!document.hidden&&!raf)raf=requestAnimationFrame(step);
  }
  function play(value){
    playing=value;last=performance.now();
    el('toggle').ariaLabel=el('toggle').title=value?'暂停':'播放';
    el('playIcon').setAttribute('d',value?'M6 5h4v14H6ZM14 5h4v14h-4Z':'M7 5 19 12 7 19Z');
    queue();
  }
  function setEntry(value){
    interlude=value;
    el('entry').setAttribute('aria-pressed',String(value));
    el('detail').textContent=value?'飞蝠聚成徽标，散开后继续播放。':selected.description||selected.name;
  }
  function enter(manual){
    if(!interlude)resumeTime=manual?t:0;
    afterEntry=!manual&&el('follow').checked;
    setEntry(true);cycles=0;t=0;
    play(true);draw(true);
  }
  function step(now){
    raf=0;
    if(!playing||!source||document.hidden)return;
    t+=Math.max(0,Math.min(.2,(now-last)/1000));last=now;
    if(t>=duration()){
      t-=duration();
      if(interlude){
        setEntry(false);
        if(afterEntry&&!el('next').disabled&&el('follow').checked){skip(1,true);return;}
        t=(t+resumeTime)%duration();
        draw(true);queue();return;
      }
      cycles=selected.id===26?0:cycles+1;
      if(cycles>=3&&el('automatic').checked){enter(false);return;}
      if(el('follow').checked&&!el('next').disabled){
        skip(1,true);return;
      }
    }
    draw();queue();
  }
  function updateSkip(){
    const disabled=!visible.length||(visible.length===1&&visible[0]===selected);
    el('prev').disabled=el('next').disabled=disabled;
  }
  function skip(direction,continuous=false){
    if(!visible.length)return;
    const i=visible.indexOf(selected);
    const next=i<0?(direction===1?0:visible.length-1):(i+direction+visible.length)%visible.length;
    choose(visible[next],continuous);
  }
  function enable(ready){
    for(const id of ['toggle','progress','entry'])el(id).disabled=!ready;
  }
  async function choose(row,continuous=false){
    if(!row)return;
    request?.abort();
    request=new AbortController();
    const {signal}=request;
    source=null;enable(false);t=0;
    if(!continuous)cycles=0;
    if(selected)cards.get(selected.id).removeAttribute('aria-current');
    selected=row;
    cards.get(row.id).setAttribute('aria-current','true');
    history.replaceState(null,'','#'+row.id);
    updateSkip();setEntry(false);
    el('title').textContent=row.label;
    el('id').textContent=(row.id<=116?'EVA / ':'兼容 / ')+number(row.id);
    el('group').textContent=row.category;
    el('format').textContent=row.type===1?'DAT':'Lottie';
    el('frames').textContent=row.frames+' 帧';
    el('progress').value=0;el('time').textContent='0.00 / —';
    el('face').ariaLabel=row.label+'动画';
    el('id').title=row.name;
    const img=cards.get(row.id).querySelector('img');
    if(img.naturalWidth)ctx.drawImage(img,0,0,448,384);
    status('加载中…');
    try{
      const response=await fetch(row.src,{signal});
      if(!response.ok)throw Error(String(response.status));
      const media=row.type===1?await frames(response,signal,row.fps):await vector(response,signal);
      signal.throwIfAborted();
      source=media;last=performance.now();
      el('frames').textContent=media.length===1?'静帧':media.length+' 帧';
      if(!playing)t=.43*duration();
      enable(true);status();draw(true);queue();
    }catch(error){
      if(signal.aborted)return;
      source=null;enable(false);
      status(location.protocol==='file:'?'请从本地预览服务打开表情库。':'未能载入此动作，点卡片重试。');
      console.error(row.name,error);
    }
  }

  for(const group of new Set(rows.map(r=>r.category)))el('category').add(new Option(group,group));
  for(const row of rows){
    const card=document.createElement('button');
    card.className='card';card.dataset.id=row.id;
    card.title=number(row.id)+' · '+row.label+' / '+row.name;
    card.innerHTML='<span class="poster"><img alt="" loading="lazy" decoding="async"></span><span class="row"><span class="serial"></span><span class="label"></span></span>';
    card.querySelector('.serial').textContent=(row.id>116?'兼':'')+number(row.id);
    card.querySelector('.label').textContent=row.label;
    card.querySelector('img').src=row.poster;
    card.addEventListener('click',()=>{
      choose(row);
      if(narrow.matches||document.querySelector('.player').getBoundingClientRect().top<0){
        document.querySelector('.player').scrollIntoView({block:'start',behavior:reduced.matches?'instant':'smooth'});
      }
    });
    cards.set(row.id,card);
    el('grid').appendChild(card);
  }
  function filter(){
    const term=el('query').value.trim().toLowerCase().replace(/^#/,'');
    const category=el('category').value;
    visible=rows.filter(row=>{
      const match=/^\d+$/.test(term)?row.id===Number(term):
        [row.label,row.name,row.category,row.description].join(' ').toLowerCase().includes(term);
      const show=match&&(!category||row.category===category)&&inScope(row,scope);
      cards.get(row.id).hidden=!show;
      return show;
    });
    el('count').textContent=visible.length+' / '+rows.length;
    el('empty').hidden=visible.length>0;
    document.querySelectorAll('[data-scope]').forEach(button=>button.setAttribute('aria-pressed',String(scope===button.dataset.scope)));
    updateSkip();
  }
  document.querySelectorAll('[data-scope]').forEach(button=>{
    const value=button.dataset.scope;
    button.querySelector('b').textContent=rows.filter(row=>inScope(row,value)).length;
    button.addEventListener('click',()=>{setScope(value);});
  });
  function setScope(value){
    scope=value;
    const url=new URL(location.href);
    if(value==='hands')url.searchParams.set('hands','1');
    else url.searchParams.delete('hands');
    history.replaceState(null,'',url);
    filter();
    if(value==='hands'&&visible.length&&!visible.includes(selected))choose(visible[0]);
  }
  el('query').addEventListener('input',filter);
  el('category').addEventListener('change',filter);
  el('reset').addEventListener('click',()=>{el('query').value='';el('category').value='';setScope('all');});
  el('prev').addEventListener('click',()=>skip(-1));
  el('next').addEventListener('click',()=>skip(1));
  el('toggle').addEventListener('click',()=>play(!playing));
  el('progress').addEventListener('input',()=>{
    play(false);t=duration()*Number(el('progress').value)/1000;draw(true);
  });
  el('entry').addEventListener('click',()=>enter(true));
  el('automatic').addEventListener('change',()=>{cycles=0;});
  reduced.addEventListener('change',()=>{el('automatic').checked=!reduced.matches;play(!reduced.matches);});
  document.addEventListener('visibilitychange',()=>{last=performance.now();queue();});
  const rowFromHash=()=>rows.find(row=>row.id===Number(location.hash.slice(1)));
  window.addEventListener('hashchange',()=>choose(rowFromHash()));
  filter();play(playing);
  choose(rowFromHash()||rows.find(row=>row.id===(scope==='hands'?12:26))||rows[0]);
})();
