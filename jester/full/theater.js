'use strict';
(()=>{
const el=id=>document.getElementById(id),rows=window.fullCatalog;
const stage=el('face').getContext('2d',{alpha:false}),reduce=matchMedia('(prefers-reduced-motion:reduce)').matches;
const num=i=>String(i).padStart(3,'0');
const suites=[['听歌',58,59,60],['萨克斯',18,19,20],['打鼓',61,62,63],['唱歌',64,65,66],['充电',33,34,35,36],['主驾',6,7,8],['副驾',9,10,11],['跳舞',15,16,17],['手势',82,83,84],['珠串',85,86,87],['星串',88,89,90],['金串',91,92,93],['喊话',111,112,113],['应援',114,115,116],['独奏',127,128,129]];
const isExtra=r=>r.id>116, fallback=r=>r.source==='后补规格';
const label=r=>num(r.id)+' '+r.label;
let which='main',visible=[],active=26,part=null,playing=!reduce,controller,clock=0,last=0,seq=[],total=1,joined=false,playingFrame=-1,pending=false,ver=0;
const q=el('q'),opt=el('kind'),deck=el('list'),slider=el('progress');
const all=rows.map(r=>{
 let b=document.createElement('button');b.className='tile';b.title=label(r);b.dataset.id=r.id;
 const im=new Image();im.loading='lazy';im.src=r.poster;im.alt='';im.decoding='async';
 const name=document.createElement('span');name.innerHTML='<em>'+num(r.id)+'</em>';name.append(r.label);
 b.append(im,name);
 if(fallback(r)){let info=document.createElement('small');info.textContent='补位';b.append(info)}
 b.onclick=()=>change(r.id,false,true);return b
});
function updateActive(){
 all.forEach(b=>b.setAttribute('aria-current',String(+b.dataset.id===active)));
 document.querySelectorAll('#chains button').forEach(b=>b.setAttribute('aria-pressed',String(joined&&+b.dataset.first===active)))
}
function filtered(){
 let term=q.value.toLowerCase().trim();
 visible=rows.filter(r=>isExtra(r)===(which==='extra')&&(!opt.value||r.category===opt.value)&&
   (!term||(label(r)+' '+r.name+' '+r.description).toLowerCase().includes(term)));
 el('count').textContent=(which==='extra'?'兼容资源':'主表情')+' · '+visible.length+' 项';
 deck.replaceChildren(...visible.map(r=>all[r.id-1]));deck.scrollTop=0;
 if(!visible.length){let clear=document.createElement('button');clear.textContent='没有匹配项，清除筛选';clear.onclick=()=>scope(which);deck.append(clear)}
 updateActive()
}
function scope(value){
 which=value;q.value='';opt.replaceChildren(new Option('全部场景',''));
 for(const name of [...new Set(rows.filter(r=>isExtra(r)===(value==='extra')).map(r=>r.category))])opt.add(new Option(name,name));
 opt.hidden=value==='extra';
 document.querySelectorAll('[data-scope]').forEach(b=>b.setAttribute('aria-pressed',String(value===b.dataset.scope)));
 filtered()
}
function status(s=''){el('status').textContent=s;el('status').hidden=!s}
function caption(r){
 if(part===r.id)return;
 part=r.id;
 el('serial').textContent=num(r.id);el('label').textContent=r.label;
 el('desc').textContent=r.description;
 let x=suites.find(s=>s.includes(r.id));
 el('info').replaceChildren((fallback(r)?'原创补位 · ':isExtra(r)?'兼容文件 · ':'')+(r.type?'JPEG 帧序列':'矢量动画')+' · '+r.frames+' 帧'+(joined?' · 分段连播':''));
 if(x&&!joined){
    const a=document.createElement('button');a.textContent='连播'+x[0]+' ↗';a.onclick=()=>change(x[1],true,false);
    a.style.cssText='padding:2px 10px;margin-left:12px;color:var(--mint)';el('info').append(a)
 }
}
function controls(){
 const fixed=seq.length===1&&seq[0].row.frames===1;
 el('play').textContent=fixed?'单帧':playing?'暂停':'播放';
 el('play').disabled=slider.disabled=!seq.length||fixed;
}
function problem(err){
 if(err.name==='AbortError')return;
 playing=false;controls();status('载入中断，点这里重试');el('status').onclick=()=>change(active,joined,false)
}
async function show(){
 if(pending||!seq.length)return;
 const stamp=ver;
 let tick=Math.min(total-1,Math.floor(clock*25));
 slider.value=Math.round(1000*clock*25/total);
 el('duration').textContent=total===1?'1 帧':clock.toFixed(2)+' / '+(total/25).toFixed(2)+'s';
 if(playingFrame===tick)return;
 let f=tick;
 let item=seq.find(it=>{if(f<it.row.frames)return true;f-=it.row.frames;return false});
 pending=true;
 try{
   await item.draw(stage,f);
   if(stamp===ver){playingFrame=tick;el('hold').hidden=true;caption(item.row)}
 }catch(e){if(stamp===ver)problem(e)}
 finally{if(stamp===ver)pending=false}
}
async function change(id,chain=false,scroll=false){
 const group=chain?suites.find(s=>s.includes(id)):null;
 const ids=group?group.slice(1):[id],r=rows[ids[0]-1]||rows[25];
 if(isExtra(r)!==(which==='extra')||!visible.includes(r))scope(isExtra(r)?'extra':'main');
 active=r.id;joined=!!group;part=null;clock=0;last=0;playingFrame=-1;seq=[];pending=false;
 if(controller)controller.abort();controller=new AbortController();const {signal}=controller;
 const token=++ver;
 el('hold').src=r.poster;el('hold').hidden=false;el('status').onclick=null;
 el('duration').textContent='';slider.value=0;controls();caption(r);status('正在读牌…');updateActive();
 const frag='#'+(joined?'set-':'')+active;
 if(location.hash!==frag)history.replaceState(null,'',frag);
 if(scroll&&innerWidth<=780)el('stage').scrollIntoView({behavior:reduce?'instant':'smooth',block:'start'});
 if(innerWidth>780){
   const bb=all[active-1].getBoundingClientRect(),rect=deck.getBoundingClientRect();
   if(bb.top<rect.top||bb.bottom>rect.bottom)deck.scrollTop+=bb.top-rect.top-6;
 }
 try{
  const items=await Promise.all(ids.map(i=>cardDecoder(rows[i-1],signal)));
  if(signal.aborted||token!==ver)return;
  seq=items;total=items.reduce((a,it)=>a+it.row.frames,0);
  if(!playing)clock=(Math.floor(total*.54))/25;
  controls();status();last=0;await show()
 }catch(err){if(token===ver)problem(err)}
}
function toggle(){if(!seq.length||total===1)return;playing=!playing;controls();last=0}
function loop(now){
 const dt=last?Math.min(.09,(now-last)/1000):0;last=now;
 if(!document.hidden&&seq.length){
   if(playing&&total>1)clock=(clock+dt)%(total/25);
   show()
 }
 requestAnimationFrame(loop)
}
el('face').onclick=el('play').onclick=toggle;
el('face').onkeydown=e=>{if([' ','Enter'].includes(e.key)){e.preventDefault();toggle()}};
el('next').onclick=()=>{if(visible.length)change(visible[(visible.findIndex(r=>r.id===active)+1)%visible.length].id)};
slider.oninput=()=>{playing=false;controls();clock=(total-1)*slider.value/25000;show()};
document.querySelectorAll('[data-scope]').forEach(b=>b.onclick=()=>scope(b.dataset.scope));
q.oninput=opt.onchange=filtered;
for(const x of suites.slice(0,7)){
 const b=document.createElement('button');b.textContent=x[0];b.dataset.first=x[1];b.onclick=()=>{playing=true;change(x[1],true,true)};el('chains').append(b)
}
function route(){
 const m=location.hash.match(/^#(set-)?(\d+)$/);
 let id=m?+m[2]:26; if(!rows[id-1])id=26;
 scope(id>116?'extra':'main');change(id,!!m?.[1])
}
addEventListener('hashchange',route);route();requestAnimationFrame(loop);
})();
