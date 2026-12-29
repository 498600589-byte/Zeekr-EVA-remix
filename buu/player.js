'use strict';
(()=>{
const $=id=>document.getElementById(id), all=window.emojiCatalog, three=i=>String(i).padStart(3,'0');
const face=$('canvas'),slider=$('seek'),query=$('query'),field=$('category'),deck=$('tiles'),scroll=$('scroll');
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
const small=matchMedia('(max-width:860px)');
const groups=[[6,7,8],[9,10,11],[15,16,17],[18,19,20],[33,34,35,36],[58,59,60],[61,62,63],[64,65,66],[82,83,84],[85,86,87],[88,89,90],[91,92,93],[111,112,113],[114,115,116],[127,128,129]];
const featured=[26,12,110,108,40,62,92,104,34,44,97,4,98,109,59,70,105];
const ordered=featured.map(n=>all[n-1]).concat(all.filter(r=>!featured.includes(r.id)));
const byID=id=>all[id-1];
const title=r=>three(r.id)+' '+r.label;
const poster=id=>'media/'+three(id)+'.jpg';
const tags={1:'绑定 断开连接',4:'待机',26:'启动 登场',59:'音乐',62:'鼓手',51:'可爱',97:'吃',98:'生气 鼓腮 喷气',99:'哭',105:'哭',109:'笑脸'};
const clean=t=>t.normalize('NFKC').toLowerCase().replace(/[\s·、#]+/g,'');
const allNames=all.map(r=>clean([three(r.id),r.label,r.stock_label,r.name,r.detail,r.category,tags[r.id]||'',r.missing?'补位':'',r.id>116?'兼容':'主表情'].join(' ')));
let scope='all',view=[],selected=26,playing=!reduced,controller,clips=[],count=0,pointer=0,shown=-1,velocity=1,advance=false,waiting=false,slot=0,latest=0,busy=false,listHash='',failed=false;
const tiles=all.map(r=>{
 const b=document.createElement('button');b.type='button';b.className='tile';b.dataset.id=r.id;
 b.setAttribute('aria-label',title(r));b.title=title(r)+' · '+r.detail;
 const img=new Image();img.alt='';img.loading='lazy';img.decoding='async';img.src=poster(r.id);
 const badge=document.createElement('span');badge.className='id';badge.textContent=three(r.id);
 const name=document.createElement('strong');name.textContent=r.label;
 b.append(img,badge,name);
 b.onclick=()=>{playing=true;open(r.id,false,true)};
 return b;
});
function mark(id,reveal=false){
 for(const b of tiles)b.setAttribute('aria-current',+b.dataset.id===id?'true':'false');
 if(reveal&&!small.matches&&tiles[id-1].isConnected){
   const item=tiles[id-1].getBoundingClientRect(),box=scroll.getBoundingClientRect();
   if(item.top<box.top||item.bottom>box.bottom)scroll.scrollTop+=item.top-box.top-(box.height-item.height)/2;
 }
}
function suits(r){return scope==='all'||(scope==='main'?r.id<=116:r.id>116)}
function filter(){
 const needle=clean(query.value),key=field.value;
 const source=needle||key||scope!=='all'?all:ordered;
 view=source.filter(r=>suits(r)&&(!key||r.category===key)&&(!needle||allNames[r.id-1].includes(needle)));
 $('total').textContent=view.length+' 项';$('empty').hidden=view.length>0;
 deck.replaceChildren(...view.map(r=>tiles[r.id-1]));
 scroll.scrollTop=0;
 mark(selected);
}
function scopeTo(k,reset=false){
 scope=k;
 if(reset)query.value='';
 for(const b of document.querySelectorAll('[data-kind]'))b.setAttribute('aria-pressed',String(k===b.dataset.kind));
 field.replaceChildren(new Option('全部场景',''));
 for(const category of new Set(all.filter(suits).map(r=>r.category)))field.add(new Option(category,category));
 field.disabled=field.options.length===2;
 filter();
}
function describe(r){
 selected=r.id;
 $('title').textContent=r.label;
 $('detail').textContent=r.detail;
 $('serial').textContent=three(r.id);
 $('format').textContent=(r.id>116?'兼容 · ':r.missing?'补位 · ':'')+(r.frames===1?'静态':r.type?'DAT':'矢量')+(r.frames===1?'':' · '+r.fps+' fps');
 $('group').hidden=!groups.some(g=>g.includes(selected));
 $('group').textContent=joined()?'仅播此段':'整段播放';
 mark(selected,true);
}
function display(n){
 const total=count||1;
 slider.value=n;slider.style.setProperty('--pos',(100*n/Math.max(1,total-1))+'%');
 slider.setAttribute('aria-valuetext','第 '+(n+1)+' 帧');
 $('clock').textContent=total===1?'单帧':((n===total-1?total:n)/25).toFixed(2)+' / '+(total/25).toFixed(2)+' s';
 $('counter').textContent=three(n+1)+' / '+three(total)+' 帧';
}
function joined(){return listHash.startsWith('set-')}
function playState(){
 const ready=clips.length>0&&count>1&&!failed;
 for(const b of [$('back'),$('forward'),$('play'),$('rewind'),slider,$('rate')])b.disabled=!ready;
 $('screen').disabled=!ready&&!failed;
 $('group').disabled=waiting;
 const active=playing&&ready;
 const name=active?'暂停':'播放';
 $('play').querySelector('use').setAttribute('href',active?'#i-pause':'#i-play');
 $('play').title=name;
 $('play').setAttribute('aria-label',name);
 $('screen').setAttribute('aria-label',failed?'重试':name);
 $('repeat').querySelector('use').setAttribute('href',advance?'#i-list':'#i-loop');
 $('repeat').querySelector('span').textContent=advance?'连播':'循环';
 $('repeat').title=advance?'播放筛选列表，点击切换到单项循环':'单项循环，点击连播筛选列表';
 $('repeat').setAttribute('aria-label',advance?'切换到单项循环':'切换到列表连播');
}
function failure(err){
 console.error(err);failed=true;waiting=false;playing=false;
 $('error').textContent=(err?.message||'无法读取文件')+'\n点击重试';$('error').hidden=false;playState();
}
async function redraw(){
 if(busy||!clips.length||failed)return;
 const n=Math.min(count-1,Math.floor(pointer));
 if(shown===n)return;
 let i=n;
 const piece=clips.find(c=>{if(i<c.row.frames)return true;i-=c.row.frames;return false});
 const stamp=slot;
 busy=true;
 try{
  await piece.draw(face,i,()=>stamp===slot);
  if(stamp===slot){
   if(selected!==piece.row.id)describe(piece.row);
   shown=n;display(n);$('still').hidden=true;
   if(waiting){waiting=false;latest=0;playState()}
  }
 }catch(err){if(stamp===slot)failure(err)}
 finally{if(stamp===slot)busy=false}
}
async function open(id,chain=false,move=false){
 const stamp=++slot;
 controller?.abort();controller=new AbortController();const signal=controller.signal;
 pointer=0;clips=[];latest=0;shown=-1;busy=false;waiting=true;failed=false;
 const ids=(chain&&groups.find(g=>g.includes(id)))||[id];
 listHash=(ids.length>1?'set-':'')+three(ids[0]);
 if(location.hash!=='#'+listHash){try{history.replaceState(null,'','#'+listHash)}catch{}}
 $('error').hidden=true;
 const row=byID(ids[0]);
 $('still').src=poster(row.id);$('still').hidden=false;
 count=ids.reduce((n,v)=>n+byID(v).frames,0);slider.max=count-1;
 describe(row);playState();display(0);
 if(small.matches&&move)$('stage').scrollIntoView({behavior:reduced?'instant':'smooth',block:'start'});
 try{
   const bundle=await Promise.all(ids.map(i=>openClip(byID(i),signal)));
   if(signal.aborted)return;
   clips=bundle;
   if(!playing&&bundle.length===1)pointer=row.pose;
   await redraw();
 }catch(err){if(!signal.aborted)failure(err)}
}
function selectNext(){
 if(!view.length)return false;
 const index=view.findIndex(r=>r.id===selected);
 const next=view[(index+1)%view.length];
 if(next.id===selected)return false;
 open(next.id);return true;
}
function tick(t){
 const delta=latest?Math.max(0,Math.min(.10,(t-latest)/1000)):0;
 latest=t;
 if(!document.hidden&&!waiting&&clips.length&&!failed){
   if(playing&&(count>1||advance)){
     pointer+=25*velocity*delta;
     const end=count>1?count:50;
     if(pointer>=end){
       if(!advance||!selectNext())pointer%=end;
     }
   }
   redraw();
 }
 requestAnimationFrame(tick);
}
function seek(n){
 if(!clips.length||waiting)return;
 pointer=Math.max(0,Math.min(count-1,n));
 playing=false;latest=0;playState();redraw();
}
function toggle(){
 if(failed){open(selected,joined());return}
 if(waiting||count<=1)return;
 playing=!playing;latest=0;playState();
}
$('play').onclick=$('screen').onclick=toggle;
$('rewind').onclick=()=>{pointer=0;playing=true;latest=0;playState();redraw()};
$('back').onclick=()=>seek(shown-1);
$('forward').onclick=()=>seek(shown+1);
$('rate').onclick=()=>{velocity=velocity===1 ? .5 : velocity===.5 ? .25 : 1;$('rate').textContent=velocity+'×';latest=0};
$('group').onclick=()=>{playing=true;advance=false;open(selected,!joined())};
$('repeat').onclick=()=>{advance=!advance;if(advance)playing=true;latest=0;playState()};
slider.oninput=()=>seek(+slider.value);
for(const b of document.querySelectorAll('[data-kind]'))b.onclick=()=>scopeTo(b.dataset.kind);
$('clear').onclick=()=>scopeTo('all',true);
query.oninput=field.onchange=filter;
query.onkeydown=e=>{if(e.key==='Escape'){query.value='';filter();query.blur()}
 if(e.key==='Enter'&&view.length){query.blur();playing=true;open(view[0].id,false,true)}};
$('jump').onclick=e=>{
 e.preventDefault();
 const tile=tiles[selected-1],focus=tile.isConnected&&tile.getBoundingClientRect().top-$('collection').getBoundingClientRect().top>innerHeight*.75;
 (focus?tile:$('collection')).scrollIntoView({block:focus?'center':'start',behavior:reduced?'instant':'smooth'});
};
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.altKey||e.metaKey||e.target===query||e.target===field)return;
 if(e.code==='Space'&&(e.target.tagName!=='BUTTON'||e.target.matches('.tile'))){e.preventDefault();if(!e.repeat)toggle()}
 if(e.key==='/'){e.preventDefault();query.focus()}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();seek(shown+(e.key==='ArrowRight'?1:-1))}
});
document.addEventListener('visibilitychange',()=>{latest=0});
function route(){
 const match=location.hash.match(/^#(set-)?(\d{1,3})$/);
 const n=match&&byID(+match[2])?+match[2]:26;
 scopeTo('all',true);open(n,!!match?.[1]);
}
window.addEventListener('hashchange',route);
route();requestAnimationFrame(tick);
})();
