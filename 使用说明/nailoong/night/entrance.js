'use strict';

window.evaEntrance = (() => {
  const {drawFlyer,roost,drawEmblem}=window.evaBatEffects;
  const tau=Math.PI*2;
  const mix=(a,b,t)=>a+(b-a)*t;
  const unit=x=>Math.min(1,Math.max(0,x));
  const step=(v,a,b)=>{
    const u=unit((v-a)/(b-a));
    return u*u*(3-2*u);
  };
  const pulse=(x,a,b,c,d)=>step(x,a,b)*(1-step(x,c,d));
  const cx=224, cy=191;

  // Stable points and phases let the timeline run both ways when scrubbing.
  const fraction=n=>n-Math.floor(n);
  const flock=roost(34).map(([x,y],i)=>{
    const seed=fraction(i*.61803399+.12);
    const depth=fraction(i*.7548777+.27);
    const wing=fraction(i*.41421356+.03);
    return {x,y,seed,depth,wing,side:x<0?-1:1,angle:tau*seed};
  }).sort((a,b)=>a.depth-b.depth);

  function glow(ctx,amount,scale){
    if(amount<.001)return;
    ctx.save();ctx.translate(cx,cy);ctx.scale(1,.79);ctx.globalAlpha*=amount;
    const light=ctx.createRadialGradient(0,0,7,0,0,193*scale);
    light.addColorStop(0,'#f9ae33a8');light.addColorStop(.45,'#ffac2854');
    light.addColorStop(.77,'#e9921a12');light.addColorStop(1,'#d2872100');
    ctx.fillStyle=light;ctx.fillRect(-244,-244,488,488);ctx.restore();
  }

  function signal(ctx,t,scale) {
    const power=pulse(t,.34,.45,.695,.795);
    if(power<.002)return;
    ctx.save();
    ctx.translate(cx,cy);ctx.scale(scale,scale);ctx.globalAlpha*=power;
    const lamp=ctx.createLinearGradient(0,-51,0,51);
    lamp.addColorStop(0,'#ffdc84');lamp.addColorStop(1,'#cb872a');
    ctx.beginPath();ctx.ellipse(0,0,102,52,0,0,tau);ctx.fillStyle=lamp;ctx.fill();
    // A circular sweep of light under the flock marks the instant it settles.
    const ring=step(t,.397,.604);
    if(ring>0 && ring<1){
      ctx.save();ctx.globalAlpha*=.62*(1-ring);
      ctx.beginPath();ctx.ellipse(0,0,102+33*ring,52+23*ring,0,0,tau);
      ctx.lineWidth=1.8-1.4*ring;ctx.strokeStyle='#ffd072';ctx.stroke();ctx.restore();
    }
    drawEmblem(ctx,{x:0,y:0,scale:1,opacity:pulse(t,.41,.503,.672,.742)});
    const shine=step(t,.497,.667);
    if(shine>0&&shine<1){
      ctx.beginPath();ctx.ellipse(0,0,102,52,0,0,tau);ctx.clip();
      ctx.rotate(.28);ctx.translate(270*shine-135,0);
      const beam=ctx.createLinearGradient(-29,0,29,0);
      beam.addColorStop(0,'#fff6c800');beam.addColorStop(.59,'#fff6c845');
      beam.addColorStop(.63,'#fff6c860');beam.addColorStop(1,'#fff6c800');
      ctx.fillStyle=beam;ctx.fillRect(-29,-95,58,190);
    }
    ctx.restore();
  }

  function gather(ctx,t,eyes) {
    const scale=1.16+.09*pulse(t,.36,.495,.495,.595)-.06*step(t,.67,.78);
    glow(ctx,pulse(t,.075,.422,.69,.906),.72+.37*step(t,.15,.48));
    signal(ctx,t,scale);
    if(t<.007 || (t>.52&&t<.666) || t>.993)return;
    for(const bat of flock){
      const {side,seed,depth,wing,angle}=bat;
      const source=eyes[side===-1?0:1];
      const sx=source.x+(wing-.5)*78,sy=source.y+6*Math.sin(angle);
      const tx=cx+bat.x*scale,ty=cy+bat.y*scale;
      const lag=.065*wing;
      const emerge=step(t,.004+lag,.093+lag);
      const spread=step(t,.017+lag,.215+lag*.4);
      const pull=step(t,.20+lag,.405+lag);
      const exit=step(t,.666+lag,.916+lag);
      const separate=step(t,.668+lag*.5,.734+lag*.5);
      const opacity=t<.56?emerge*(1-step(t,.448+lag*.5,.491+lag*.41)):separate*(1-step(exit,.65,1));
      if(opacity<=.003)continue;
      const radius=87+depth*94;
      const theta=angle+spread*1.07+pull*1.36;
      const ex=angle+.69*exit;
      const x=mix(mix(sx,cx+Math.cos(theta)*radius,spread),tx,pull)+Math.cos(ex)*298*exit;
      const y=mix(mix(sy,cy+Math.sin(theta)*radius*.76,spread),ty,pull)+Math.sin(ex)*249*exit;
      const bank=(1-pull)*(.41*Math.sin(theta+1.4)+.26*side)+exit*.46*Math.sin(ex);
      const flap=Math.sin(tau*(seed+t*(10.3+wing*3.1)));
      const ink=step(t,.338+lag*.35,.432+lag*.34)*(1-step(t,.73,.812+lag*.38));
      const size=mix(.38+depth*.88,.62+.13*depth,pull)+exit*(.34+depth*.82);
      drawFlyer(ctx,{x,y,size,angle:bank,flap,opacity,ink});
    }
  }

  function frame(t) {
    const retreat=step(t,0,.172),arrival=step(t,.786,.976);
    return {opacity:1-retreat+arrival, openness:1-.94*pulse(t,.001,.16,.805,.963),
      surround:1-.79*pulse(t,.02,.18,.77,.97)};
  }
  return {gather,frame,seconds:3.35};
})();
