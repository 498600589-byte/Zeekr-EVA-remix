'use strict'
const $ = name => document.getElementById(name)
const viewer = $('viewer'), player = $('focusVideo'), wall = $('wall'), play = $('play')
const scenes = new Map([['boot','开机'],['idle','待机'],['welcome','迎宾'],['music','听歌'],['question','疑惑'],['happy','开心']])
const order = ['kitten','yellow','night','blue','orange','medic','fire','manga','jester']
const params = new URLSearchParams(location.search)
const reduced = matchMedia('(prefers-reduced-motion: reduce)')
let running = !reduced.matches, scene = scenes.has(params.get('scene')) ? params.get('scene') : 'music'
let night = params.get('night') === 'trial' ? 'trial' : 'classic'
let clips, originals, detail, slow = false
const selected = (role, id) => role === 'night' && night === 'classic' ? originals.find(d=>d.id===id) : clips.find(d=>d.role===role && d.id===id)
const label = d => {
  if(d.role==='night')return night==='classic' ? '夜巡 · 经典版' : '夜巡 · 新版试作'
  if(d.role==='manga')return d.roleTitle+' · 六幕概念版'
  return d.roleTitle
}
function setupJojoPreview(){
  const motion=$('jojo-motion'), still=$('jojo-still'), toggle=$('jojo-toggle')
  if(!motion || !still || !toggle)return
  const context=still.getContext('2d')
  if(!context)return
  function display(stopped){
    // A GIF drawn into a canvas supplies its default frame.
    if(stopped)context.drawImage(motion,0,0,still.width,still.height)
    motion.hidden=stopped
    still.hidden=!stopped
    toggle.textContent=stopped?'看动图':'看静帧'
  }
  function ready(){
    display(reduced.matches)
    toggle.hidden=false
    toggle.onclick=()=>display(!motion.hidden)
    reduced.addEventListener('change',e=>display(e.matches))
  }
  if(motion.complete && motion.naturalWidth)ready()
  else motion.addEventListener('load',ready,{once:true})
}
setupJojoPreview()
function persist(){
  const url = new URL(location.href)
  url.searchParams.set('scene',scene)
  if(night==='classic')url.searchParams.delete('night')
  else url.searchParams.set('night',night)
  url.searchParams.delete('role')
  history.replaceState(null,'',url)
}
function runVideo(v){
  if(!running || document.hidden || viewer.open || v.dataset.visible!=='1'){
    v.pause()
  }else if(v.paused && v.isConnected){
    if(!v.hasAttribute('src')) v.src=v.dataset.src
    v.play().catch(err=>{
      if(err.name==='NotAllowedError' && running && v.isConnected){
        running=false
        showState()
      }
    })
  }
}
const monitor = new IntersectionObserver(items=>{
  for(const item of items){
    item.target.dataset.visible=item.isIntersecting?'1':'0'
    runVideo(item.target)
  }
},{rootMargin:'120px 0px'})
function showState(){
  play.textContent = running ? '暂停全部' : '播放全部'
  play.classList.toggle('stopped',!running)
  wall.querySelectorAll('video').forEach(runVideo)
}
function changeCard(card,role){
  const d=selected(role,scene)
  const preview=card.querySelector('.preview'),old=preview.querySelector('video')
  const clip=document.createElement('video')
  clip.loop=true
  clip.muted=true
  clip.playsInline=true
  clip.preload='none'
  clip.setAttribute('aria-hidden','true')
  clip.poster=d.poster
  clip.dataset.src=d.source
  if(old){
    old.dataset.visible="0"
    old.pause()
    monitor.unobserve(old)
  }
  const swap=()=>{
    if(old && old.isConnected)old.remove()
    clip.style.opacity='1'
  }
  if(old && running && old.dataset.visible==='1'){
    old.style.position='absolute'
    clip.style.opacity='0'
    clip.addEventListener('loadeddata',swap,{once:true})
    clip.addEventListener('error',swap,{once:true})
    setTimeout(swap,1200)
  }else old?.remove()
  preview.append(clip)
  monitor.observe(clip)
  preview.setAttribute('aria-label','放大查看'+label(d)+' · '+d.name)
  preview.onclick=()=>openViewer(d)
  card.querySelector('strong').textContent=role==='manga' ? 'JOJO · 概念版' : d.roleTitle
  if(role!=='night')card.querySelector('small').textContent=d.name
  else card.querySelectorAll('.tags button').forEach(b=>b.setAttribute('aria-pressed',b.value===night))
}
function showScene(){
  $('scenes').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.value===scene))
  wall.querySelectorAll('.card').forEach(card=>{
    // Dispose of any earlier outgoing video if the visitor switches tabs quickly.
    const previews=card.querySelectorAll('video')
    for(let i=0;i<previews.length-1;i++)previews[i].remove()
    changeCard(card,card.dataset.role)
  })
  showState()
}
function build(){
  for(const [id,action] of scenes){
    const btn=document.createElement('button')
    btn.type='button'
    btn.textContent=action
    btn.value=id
    btn.onclick=()=>{
      if(scene===id)return
      scene=id
      persist()
      showScene()
    }
    $('scenes').append(btn)
  }
  wall.replaceChildren()
  for(const role of order){
    const card=document.createElement('article')
    card.className='card'
    card.dataset.role=role
    card.innerHTML='<button class="preview"></button><div class="eyeName"><strong></strong><small></small></div>'
    if(role==='night'){
      card.querySelector('small').outerHTML='<div class="tags" role="group" aria-label="夜巡版本"><button value="classic">经典版</button><button value="trial">新版试作</button></div>'
      card.querySelectorAll('.tags button').forEach(btn=>btn.onclick=()=>{
        if(night===btn.value)return
        night=btn.value
        persist()
        const list=card.querySelectorAll('video')
        for(let i=0;i<list.length-1;i++)list[i].remove()
        changeCard(card,role)
      })
    }
    wall.append(card)
  }
  play.disabled=false
  play.onclick=()=>{running=!running;showState()}
  showScene()
  if(order.includes(params.get('role')))openViewer(selected(params.get('role'),scene))
}
function openViewer(d){
  detail=d
  if(!viewer.open){
    viewer.showModal()
    showState()
  }
  $('detailName').textContent=label(d)+' · '+d.name
  $('explain').textContent=d.note
  $('spec').textContent=d.frames+' 帧 · '+d.fps+' fps · '+(d.frames/d.fps).toFixed(2)+' s'
  $('save').href=d.source
  $('save').download='EVA-'+d.role+(d.role==='night'?'-'+night:'')+'-'+d.id+'.mp4'
  player.poster=d.poster
  player.src=d.source
  player.playbackRate=slow ? 0.5 : 1
  player.play().catch(()=>{})
}
function step(n){
  const ids=[...scenes.keys()]
  openViewer(selected(detail.role,ids[(ids.indexOf(detail.id)+n+ids.length)%ids.length]))
}
$('prev').onclick=()=>step(-1)
$('next').onclick=()=>step(1)
$('speed').onclick=()=>{
  slow=!slow
  player.playbackRate=slow ? 0.5 : 1
  $('speed').textContent=slow?'0.5× 慢放':'1× 原速'
}
$('close').onclick=()=>viewer.close()
viewer.onclose=()=>{
  player.pause()
  player.removeAttribute('src')
  player.load()
  showState()
  if(new URL(location.href).searchParams.has('role'))persist()
}
viewer.addEventListener('click',e=>{
  const b=viewer.getBoundingClientRect()
  if(e.target===viewer && (e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom))viewer.close()
})
viewer.onkeydown=e=>{
  if(e.target===player)return
  if(e.key==='ArrowLeft')step(-1)
  if(e.key==='ArrowRight')step(1)
}
document.addEventListener('visibilitychange',showState)
reduced.addEventListener('change',e=>{running=!e.matches;showState()})
async function load(dir,file){
  const r=await fetch(dir+file)
  if(!r.ok)throw Error(r.status)
  return (await r.json()).map(d=>({role:'night',roleTitle:'夜巡',...d,source:dir+d.video,poster:dir+d.image}))
}
function revealArchive(){
  const target=$(location.hash.slice(1))
  if(target?.tagName==='DETAILS') target.open=true
  if(target && target.id!=='gallery')requestAnimationFrame(()=>target.scrollIntoView())
}
window.addEventListener('hashchange',revealArchive)
Promise.all([load('remix/','catalog.json'),load('remix/classic/','manifest.json')]).then(data=>{
  ;[clips,originals]=data
  build()
  revealArchive()
}).catch(err=>{
  console.error(err)
  wall.innerHTML='<p class="msg">动作清单加载失败。<a href="">重新加载</a>，或使用上方的离线预览包。</p>'
})
