"""Contact sheet and real animated signature previews from the final renderer."""
from pathlib import Path
import json
import subprocess
from PIL import Image, ImageDraw, ImageFont
from render_liang import render_entry

ROOT=Path(__file__).resolve().parent
CAT=json.loads((ROOT/'catalog.json').read_text(encoding='utf-8'))
BY={str(e['id']):e for e in CAT['entries']}
FONT='C:/Windows/Fonts/msyhbd.ttc'
REGULAR='C:/Windows/Fonts/msyh.ttc'

def draw_frame(ids,t,cols=3):
    rows=(len(ids)+cols-1)//cols
    cellw,cellh=336,326
    out=Image.new('RGB',(cols*cellw+32,rows*cellh+112),'#0b0d12')
    d=ImageDraw.Draw(out)
    d.text((24,17),'梁圣 · EVA 全表情',font=ImageFont.truetype(FONT,32),fill='#f8e5be')
    d.text((26,64),'嘘声 / 单挑眉 / 坏笑  ·  角色动效预览',font=ImageFont.truetype(REGULAR,17),fill='#9da8ba')
    for i,key in enumerate(ids):
        e=BY[str(key)]; x=16+i%cols*cellw; y=100+i//cols*cellh
        d.rounded_rectangle((x,y,x+cellw-8,y+cellh-8),radius=17,fill='#151922',outline='#403b31',width=1)
        im=render_entry(e,t).resize((322,276),Image.Resampling.LANCZOS)
        mask=Image.new('L',im.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,321,275),radius=13,fill=255)
        out.paste(im,(x+3,y+3),mask)
        label=e['name'].replace('梁圣 · ','').replace('（编号补位）','')
        d.text((x+15,y+287),label,font=ImageFont.truetype(FONT,21),fill='#e8e0d3')
    return out

def main():
    featured=['shush','eyebrow','sly']
    poster=draw_frame(featured,.46)
    poster.save(ROOT/'signature-preview.png',optimize=True)
    w,h=poster.size
    proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','60','-i','-',
                           '-an','-c:v','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'signature-preview.mp4')],stdin=subprocess.PIPE)
    for i in range(240): proc.stdin.write(draw_frame(featured,i/240).tobytes())
    proc.stdin.close()
    if proc.wait(): raise RuntimeError('Preview encode failed')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(ROOT/'signature-preview.mp4'),
                    '-filter_complex','fps=25,scale=780:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle',
                    '-loop','0',str(ROOT/'signature-preview.gif')],check=True)
    showcase=['shush','eyebrow','sly',50,105,99,45,65,70,76,24,51]
    contact=draw_frame(showcase,.46,4)
    d=ImageDraw.Draw(contact)
    d.rectangle((22,60,contact.width-15,90),fill='#0b0d12')
    d.text((26,64),'139 项动态预览 · 精选 12 项',font=ImageFont.truetype(REGULAR,18),fill='#9da8ba')
    contact.save(ROOT/'contact.png',optimize=True)
    print('Exported signature GIF25fps / MP460fps / PNG and 12-scene contact',flush=True)

def screen_contact():
    sheet=Image.new('RGB',(1152,1430),'#0b0d12')
    draw=ImageDraw.Draw(sheet)
    draw.text((28,20),'梁圣 · 各分类的开机与待机',font=ImageFont.truetype(FONT,35),fill='#f4d699')
    draw.text((30,73),'左侧开机点亮，右侧循环待机',font=ImageFont.truetype(REGULAR,19),fill='#b9c4d8')
    for i,category in enumerate(CAT['categories']):
        x=24+(i%2)*558; y=115+(i//2)*260
        draw.rounded_rectangle((x,y,x+546,y+245),radius=17,fill='#181d27')
        draw.text((x+13,y+8),category['label'],font=ImageFont.truetype(FONT,19),fill='#e9dfce')
        for j,(state,label,t) in enumerate((('startup','开机',.70),('idle','待机',.46))):
            left=x+10+j*267
            tile=render_entry(BY[f"{category['key']}-{state}"],t).resize((259,191),Image.Resampling.LANCZOS)
            sheet.paste(tile,(left,y+39))
            draw.text((left+8,y+45),label,font=ImageFont.truetype(REGULAR,13),fill='#cbbfa9')
    sheet.save(ROOT/'screen-states.png',optimize=True)

if __name__=='__main__':
    import sys
    if '--states-only' not in sys.argv:
        main()
    screen_contact()
