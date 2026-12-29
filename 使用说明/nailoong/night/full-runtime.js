'use strict';
(() => {
  function pair(c,pose,opacity=1,opening=1){
    const {x=0,y=0,h=31,w=60,tilt=0,smile=0,asym=0,squint=0,wink=0}=pose;
    const eyes=[];
    c.save();c.translate(224+x,192+y);c.rotate(tilt);c.globalAlpha*=opacity;
    for(const side of [1,-1]){
      const lid=Math.max(.05,(1-squint)*(1-Math.max(0,side*wink)));
      const height=Math.max(2.6,opening*(h+side*asym)*lid);
      const bend=Math.max(0,Math.min(1,smile));
      const mix=(a,b)=>height*(a+(b-a)*bend);
      c.save();c.translate(-82*side,0);c.scale(side,1);
      c.beginPath();c.moveTo(-w,mix(-1,.35));
      c.bezierCurveTo(-w*.64,mix(-.73,-.66),-w*.27,mix(-.62,-.84),0,mix(-.48,-.84));
      c.bezierCurveTo(w*.43,mix(-.27,-.84),w*.62,mix(.05,-.39),w,mix(.38,.65));
      c.bezierCurveTo(w*.6,mix(.7,.38),w*.34,mix(.75,-.18),0,mix(.59,-.18));
      c.bezierCurveTo(-w*.39,mix(.46,-.18),-w*.77,mix(.06,.30),-w,mix(-1,.35));c.closePath();
      const light=c.createLinearGradient(0,-height,0,height);
      light.addColorStop(0,'#fffef8');light.addColorStop(.55,'#fff');light.addColorStop(1,'#cdddec');
      c.fillStyle=light;c.fill();c.restore();
      eyes.push({x:224+x-82*side*Math.cos(tilt),y:192+y-82*side*Math.sin(tilt)});
    }
    c.restore();
    return eyes;
  }
  window.drawInterlude=(c,p,seconds)=>{
    const {opacity,openness,surround}=evaEntrance.frame(p);
    c.fillStyle='#020203';c.fillRect(0,0,448,384);
    evaBatEffects.drawBats(c,seconds,{strength:surround});
    const eyes=pair(c,{},opacity,openness);
    evaEntrance.gather(c,p,eyes);
  };

  const props=document.createElement('canvas');props.width=448;props.height=384;
  const pc=props.getContext('2d',{willReadFrequently:true});
  window.nightDAT=(ctx,id,t,secs)=>{
    if(id===26){
      window.drawInterlude(ctx,Math.min(1,t*1.09),secs);return;
    }
    pc.clearRect(0,0,448,384);pc.save();
    const perform=(id>=76 && id<=99)||id===103||(id>=110&&id<=116)?window.magicProps:window.stageProps;
    const pose=perform(pc,id,t,window.evaMoods);pc.restore();
    if(!pose || Object.values(pose).some(v=>typeof v==='number'&&!isFinite(v))) throw Error('check pose '+id);
    ctx.fillStyle='#020203';ctx.fillRect(0,0,448,384);
    const alert=[38,67,75].includes(id);
    evaBatEffects.drawBats(ctx,secs+id*.372,{strength:alert?.26:.93,
      occlusion:(x,y,r)=>{
        const px=Math.max(0,Math.floor(x-r)),py=Math.max(0,Math.floor(y-r));
        const a=pc.getImageData(px,py,Math.ceil(2*r),Math.ceil(2*r)).data;
        let sum=0;for(let j=3;j<a.length;j+=12)sum+=a[j];
        return Math.max(0,1-sum/(a.length*1.85));
      }});
    pair(ctx,pose);
    ctx.drawImage(props,0,0);
  };
})();
