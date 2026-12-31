/* EVA Encore | stage units = 480. Every frame is painted from the rig. */
const canvas=document.createElement('canvas');
canvas.width=canvas.height=720;
let c=canvas.getContext('2d',{alpha:false});const TAU=2*Math.PI, sin=Math.sin, cos=Math.cos;
const clamp=n=>Math.min(1,Math.max(0,n)), ease=n=>(n=clamp(n),n*n*(3-2*n));
function curve(t,...nodes){
 for(let i=2;i<nodes.length;i+=2)if(t<nodes[i])return nodes[i-1]+(nodes[i+1]-nodes[i-1])*ease((t-nodes[i-2])/(nodes[i]-nodes[i-2]));
 return nodes.at(-1)
}
function grad(g,cs){cs.forEach((v,i)=>g.addColorStop(i/(cs.length-1),v));return g}
const L=(x,y,X,Y,...cs)=>grad(c.createLinearGradient(x,y,X,Y),cs);
const R=(x,y,r,...cs)=>grad(c.createRadialGradient(x,y,0,x,y,r),cs);
function wrap(x,y,a,s,h,fn){if(s*h===0)return;c.save();c.translate(x,y);c.rotate(a);c.scale(s,h);fn();c.restore()}
function fade(a,fn){if(a>0){c.save();c.globalAlpha*=clamp(a);fn();c.restore()}}
function D(d,f,s,w=1){
 let p=typeof d==='string'?new Path2D(d):d;
 if(f){c.fillStyle=f;c.fill(p)}if(s){c.strokeStyle=s;c.lineWidth=w;c.stroke(p)}return p
}
function S(d,s,w=1){return D(d,null,s,w)}
function E(x,y,a,b,f,s,w,t=0){let p=new Path2D();p.ellipse(x,y,a,b,t,0,TAU);return D(p,f,s,w)}
function rect(x,y,w,h,r,f,s,l){let p=new Path2D();p.roundRect(x,y,w,h,r);return D(p,f,s,l)}
function clip(p,fn){c.save();c.clip(p);fn();c.restore()}
function glow(x,y,r,f){E(x,y,r,r,R(x,y,r,f,f.slice(0,7)+'00'))}
function sparkle(x,y,r,rot=0,f='#ffdf63'){if(r<=0)return;wrap(x,y,rot,r/20,r/20,()=>{
 glow(0,0,35,f+'70');D('M0 -22Q2 -2 17 0Q2 2 0 22Q-3 2 -17 0Q-2 -2 0 -22',f);D('M0 -12L3 0L0 12L-3 0Z','#fffce8')
})}
function star(x,y,r,a){if(r<=0)return;wrap(x,y,a,r/34,r/34,()=>{
 glow(0,0,62,'#ffaf1566')
 D('M-5 -30Q0 -41 6 -30L14 -15L30 -11Q44 -9 34 1L21 13L23 30Q24 40 13 34L0 26L-18 34Q-28 37 -25 26L-22 11L-34 -2Q-43 -10 -30 -13L-14 -15Z',L(0,-34,0,33,'#ffffc1','#ffe766','#ffb813','#ff7c00'),'#fffdb2',3)
 S('M-23 -7L-10 -10L-1 -26','#fff',4);S('M3 19L14 24','#ffea77',3)
})}
function beat(t){return {
 p:(a,b,l,h)=>ease((t-a)/(b-a))*ease((h-t)/(h-l)),
 b:(...x)=>curve(t,...x),blink:(a,w=.032)=>1-ease(Math.abs(t-a)/w)
}}
function note(x,y,a,angle,col){
 if(a<=0)return;
 wrap(x,y,angle,a,a,()=>{
  glow(0,-12,43,col+'4d');
  S('M-15 9L-15 -27L17 -36L17 0',col,6);S('M-15 -21L17 -30',col,6)
  for(let s of [-1,1])wrap(16*s-6,5-5*s,-.35,1,1,()=>{
   E(0,0,12,8.5,col);E(-2,-3,6,2,'#fff9')
  })
 })
}
/* Manga eye duets — original expressive shapes, hand-inked comic props */
const ink='#070817',paper='#fffae5',acid='#61f6e2',berry='#ff3867',sun='#ffdc3b',iris='#4144e5',violet='#7f56ff';
const Y=(x,y,d,h)=>L(x,y,x+d,y+h,paper,sun,'#ff9624');
function poly(pts){return 'M'+pts.map(p=>p.join(' ')).join('L')+'Z'}
function burst(n,r1,r2,f,s,w=2,a=0){
 const pts=[];for(let i=0;i<n*2;i++){
  let v=i*TAU/(n*2)+a,z=(i%2===0?r1:r2)*(1+.11*sin(i*5.24+.28))
  pts.push([cos(v)*z,sin(v)*z])
 }
 return D(poly(pts),f,s,w)
}
function screenDots(path,x,y,w,h,col,pitch,rad){
 clip(path,()=>{
  const p=new Path2D()
  for(let i=-1;i<=h/pitch+1;i++){
   for(let j=-1;j<=w/pitch+1;j++){
    let r=rad*(.36+.61*clamp(i*pitch/h)),xx=x+j*pitch+(i%2)*pitch/2,yy=y+i*pitch
    p.moveTo(xx+r,yy);p.arc(xx,yy,r,0,TAU)
   }
  }
  D(p,col)
 })
}
function typeHit(text,x,y,sz,rotation,s,col=sun){
 if(s<.01)return;
 wrap(x,y,rotation,s,s,()=>{
   c.transform(1,0,-.16,1,0,0);
   c.font='1000 '+sz+'px "Microsoft YaHei", SimHei, sans-serif'; c.textBaseline='middle';c.textAlign='center';
   c.lineJoin='round';c.lineWidth=sz*.2;c.strokeStyle=ink;c.strokeText(text,5,5)
   c.lineWidth=sz*.13;c.strokeStyle=berry;c.strokeText(text,4,4);
   c.strokeStyle=ink;c.strokeText(text,0,0)
   c.fillStyle=col;c.fillText(text,0,0);c.lineWidth=sz*.025;c.strokeStyle=col;c.strokeText(text,0,0)
 })
}
function streaks(x,y,phase,amt,accent=sun){
 if(amt<.01)return;
 fade(amt,()=>{for(let i=0;i<46;i++){
   let a=i*TAU/46+.029*sin(i*39),dx=cos(a),dy=sin(a),pulse=.5+.5*sin(phase+i);
   let end= Math.min((dx<0?x-22:458-x)/Math.abs(dx),(dy<0?y-22:458-y)/Math.abs(dy),230)-5-9*cos(i*4);
   if(end<40)continue
   let len=end*(.095+.17*pulse)*amt, width=(1.6+.094*len)*(i%3===1?1:.47);
   wrap(x,y,a,1,1,()=>D(`M${end-len} 0L${end} ${-width}L${end-4} ${width}Z`,[berry,accent,paper,iris,accent,accent][i%6]))
 }})
}
function controls(k,t){
 const {p,b,blink}=beat(t),u=t*TAU,w=sin(u),z=cos(u*7);
 let a=0,tilt=-.025*w,h=.93,sq=.1,brow=0,other=0,gx=0,gy=0,lid=0,wink=0,x=0,y=235+w*4,s=.93,joy=0,amp=.15,look=.96;
 if(k==='boot'){
  a=p(.08,.239,.65,.884);s=.81+.18*a;
  h=.27+.73*a;tilt=-.121*a;y+=3+15*a;gx=-.53*p(.22,.28,.39,.484)
  brow=-.27*a;other=.8*p(.36,.44,.59,.73);amp=a;
  look=.7+.34*a;lid=blink(.649);wink=1-p(.139,.25,.72,.916);sq-=.04*a
 }
 if(k==='idle'){
  a=p(.04,.159,.804,.927);gx=b(0,0,.044,0,.122,-.93,.278,-.64,.335,.45,.451,.86,.676,.08,.79,.61,.905,0);
  gy=-.61*a;y+=12*a;tilt=.075*gx;lid=Math.max(blink(.299),blink(.827));
  brow=.9*p(.1,.207,.311,.428);other=1.2*p(.337,.435,.751,.857);amp=.23+.08*w;h-=.12*a
 }
 if(k==='welcome'){
  a=b(0,0,.069,0,.246,1.05,.274,1,.713,1,.921,0);
  x=-22*a;s-=.131*a;y-=20*a;tilt=-.081*a;
  gx=.54*p(.069,.131,.285,.377);wink=p(.344,.417,.505,.59);
  lid=blink(.756);brow=.71*a;other=.23*a;joy=.31*a;amp=.58*a
 }
 if(k==='music'){
  a=p(.04,.205,.802,.953);y+=a*(-53+11*z);
  x+=7*sin(u*3)*a;s-=.11*a;tilt=-.136*sin(u*3)*a;
  gx=-.29*a;gy=.56*a;
  lid=Math.max(blink(.169),p(.268,.31,.387,.455),p(.599,.64,.72,.79))
  joy=.41*a;h-=.27*a;brow=.38*a;other=.23*a;amp=(.48+.26*z)*a
 }
 if(k==='question'){
  a=p(.11,.31,.696,.91);y-=7*a;tilt=.095*a;
  gx=.36*a;gy=-.14*a;lid=blink(.155);wink=blink(.802)
  brow=1.19*a;other=-.38*a;h+=.13*a;s-=.046*a;look=1+.24*a; amp=.35*a;
 }
 if(k==='happy'){
  a=p(.184,.296,.736,.916);joy=a;lid=Math.max(a,blink(.098));x=5*sin(u*3)*a;
  y+=12*z*a;tilt=.11*sin(u*3)*a;brow=.8*a;other=.64*a;h-=.33*p(.025,.112,.246,.39)
  amp=(.84+.14*z)*a;s-=.076*a
 }
 return {k,t,u,w,z,a,tilt,h,brow,other,gx,gy,lid,wink,x,y,s,joy,amp,look}
}
