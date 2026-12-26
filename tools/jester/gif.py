"""Compose homepage motion cards directly from files which passed the decoder tests."""
from pathlib import Path
import base64, json, subprocess, sys, mimetypes
from urllib.parse import urlsplit,unquote
from playwright.sync_api import sync_playwright
import build
HERE=build.HERE
def local(route):
    p=(HERE/unquote(urlsplit(route.request.url).path).lstrip('/')).resolve()
    if not p.is_relative_to(HERE) or not p.is_file():return route.fulfill(status=404,body='')
    return route.fulfill(path=p,content_type={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.dat':'application/octet-stream'}.get(p.suffix,mimetypes.guess_type(p.name)[0] or 'application/octet-stream'))
def home(p):
    p.route("**/*",local)
    p.goto('http://stage.local/spec.json')
    for f in ['lottie.min.js','decoder.js']:p.add_script_tag(path=str(build.ASSETS/f))
def reel(p,rows,title,groups,frames=128):
    p.evaluate("""async ({rows,groups,frames})=>{
      if(window.unmount)unmount();
      const base=new AbortController();window.unmount=()=>base.abort();
      const grid=document.createElement('canvas');grid.width=840;grid.height=295;const ctx=grid.getContext('2d',{alpha:false});
      const clips=await Promise.all(groups.map(async ([label,...ids])=>{
        const bank=await Promise.all(ids.map(i=>cardDecoder(rows[i-1],base.signal)));
        return {label,bank,total:bank.reduce((s,c)=>s+c.row.frames,0)}
      }));
      window.pose=async n=>{
       ctx.fillStyle='#15101f';ctx.fillRect(0,0,840,295);
       for(let i=0;i<3;i++){
         const x=i*277+10,{bank,total,label}=clips[i];
         let frame=Math.floor(n*total/frames);
         let clip=bank.find(c=>{if(frame<c.row.frames)return true;frame-=c.row.frames;return false});
         ctx.save();ctx.beginPath();ctx.roundRect(x,11,266,228,15);ctx.clip();
         await clip.draw(ctx,frame,x,11,266,228);ctx.restore();
         ctx.lineWidth=1.6;ctx.strokeStyle='#554269';ctx.stroke();
         ctx.fillStyle=['#acffd7','#ddb1ff','#ffda7c'][i];ctx.font='bold 21px "Microsoft YaHei",sans-serif';ctx.textAlign='center';ctx.fillText(label,x+133,275);
       }
       return grid.toDataURL().split(',')[1]
      }
    }""",dict(rows=rows,groups=groups,frames=frames))
    cmd=['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','25','-i','pipe:0','-vf','split[a][b];[a]palettegen=stats_mode=diff:max_colors=220[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle','-loop','0',str(HERE/(title+'.gif'))]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(frames):
            data=base64.b64decode(p.evaluate('i=>pose(i)',i))
            if i==frames//2:(HERE/(title+'.png')).write_bytes(data)
            proc.stdin.write(data)
        proc.stdin.close()
        assert proc.wait()==0
    print(title,(HERE/(title+'.gif')).stat().st_size,flush=True)
if __name__=='__main__':
 with sync_playwright() as w:
    b=w.chromium.launch()
    p=b.new_page()
    home(p)
    rows=build.catalog()
    reel(p,rows,'music',[['听歌 · 节拍耳机',58,59,60],['萨克斯 · 黄铜独奏',18,19,20],['打鼓 · 双槌落拍',61,62,63]],123)
    reel(p,rows,'stage',[['开机 · 鬼牌登场',26],['主驾 · 礼帽迎宾',12],['充电 · 电量翻牌',33,34,35,36]],118)
    b.close()
