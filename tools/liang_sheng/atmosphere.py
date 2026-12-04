"""Screen-safe scene lighting and animated accents for the Liang Sheng gallery."""

from functools import lru_cache
from math import cos, pi, sin, tau

from PIL import Image, ImageChops, ImageDraw, ImageFilter


PROFILES = {
    'mood':      ((255, 186, 105), (129, 73, 58), 'spark'),
    'gesture':   ((151, 216, 255), (45, 99, 151), 'sweep'),
    'voice':     ((105, 238, 224), (42, 115, 123), 'wave'),
    'music':     ((210, 153, 255), (106, 56, 155), 'beat'),
    'comfort':   ((138, 235, 176), (41, 111, 99), 'breeze'),
    'drive':     ((121, 181, 255), (44, 80, 154), 'lanes'),
    'holiday':   ((255, 173, 105), (152, 56, 52), 'confetti'),
    'effects':   ((145, 187, 255), (105, 59, 157), 'orbit'),
    'unknown':   ((176, 198, 229), (70, 82, 113), 'grid'),
    'signature': ((255, 206, 121), (146, 82, 53), 'spark'),
}
MOODS = {
    'angry': ((255, 126, 108), (141, 39, 57)),
    'sad': ((117, 169, 242), (49, 66, 132)),
    'sleep': ((147, 157, 232), (66, 65, 117)),
    'love': ((255, 161, 194), (133, 62, 102)),
}
SCALE = 2
SMALL_SIZE = (224,192)


def smooth(value):
    value = max(0, min(1, value))
    return value * value * (3 - 2 * value)


def tint(rgb, strength):
    return tuple(max(0, min(255, round(channel * strength))) for channel in rgb)


@lru_cache(maxsize=40)
def glow(main, secondary):
    background = Image.new('RGB', SMALL_SIZE)
    draw = ImageDraw.Draw(background)
    draw.ellipse((24,33,193,164), fill=tint(secondary,.40))
    draw.ellipse((31,96,188,183), fill=tint(main,.16))
    return background.filter(ImageFilter.GaussianBlur(28))


def point(draw,x,y,r,colour):
    draw.ellipse((x-r,y-r,x+r,y+r),fill=colour)


def accents(draw, kind, phase, colour, intensity):
    bright=tint(colour,intensity)
    dim=tint(colour,intensity*.47)
    if kind in ('sweep','wave','orbit'):
        offset=18*sin(phase)
        for side in (-1,1):
            x=112+62*side
            if kind=='wave':
                for i in range(3):
                    draw.arc((x-16-i*3,65-i*4,x+16+i*3,119+i*4),
                             -48 if side>0 else 132,48 if side>0 else 228,fill=dim,width=1)
            elif kind=='orbit':
                draw.arc((x-21,32,x+21,152),-80 if side>0 else 101,80 if side>0 else 259,fill=dim,width=1)
                point(draw,x+side*18,92+49*sin(phase+side),1.5,bright)
            else:
                draw.line((x+side*11,69+offset,x+side*28,69+offset),fill=bright,width=1)
                draw.line((x+side*16,72+offset,x+side*28,72+offset),fill=dim,width=1)
    elif kind=='beat':
        for side in (-1,1):
            for i in range(5):
                x=112+side*(64+i*6)
                height=5+16*(.5+.5*sin(3*phase+i*.82))
                draw.rounded_rectangle((x-1,144-height,x+2,144),radius=1,fill=bright if i<3 else dim)
    elif kind in ('breeze','lanes'):
        for side in (-1,1):
            for i in range(4):
                progress=(phase/tau+i/4)%1
                level=sin(progress*pi)**2
                if kind=='breeze':
                    x=112+side*(62+8*sin(progress*pi))
                    y=154-101*progress
                    draw.arc((x-9,y-9,x+21,y+8),195,315,fill=tint(colour,intensity*level),width=1)
                else:
                    y=157+30*progress
                    x=112+side*(44+39*progress)
                    draw.line((x,y,x+side*11,y+7),fill=tint(colour,intensity*level),width=2)
    elif kind=='grid':
        for side in (-1,1):
            x=112+side*81
            for i in range(5):
                point(draw,x,57+i*15,1,bright if i==round(2+2*sin(phase)) else dim)
    else:
        for i in range(12):
            side=1 if i%2 else -1
            x=112+side*(58+(i*13)%31)+3*sin(phase+i)
            progress=(phase/tau+i*.223)%1
            y=165-progress*130
            col=tint(colour,intensity*sin(progress*pi)**2)
            if kind=='confetti':
                draw.line((x-2,y-2,x+2,y+2),fill=col,width=2)
            elif i%3==0:
                draw.line((x-3,y,x+3,y),fill=col,width=1)
                draw.line((x,y-4,x,y+4),fill=col,width=1)
            else:
                point(draw,x,y,1,col)


def add_atmosphere(frame, entry, t, expression_strength):
    main, secondary, kind = PROFILES[entry['category']]
    main, secondary = MOODS.get(entry['face'], (main,secondary))
    phase=t*tau
    scene=entry.get('screen_state')
    if scene=='startup':
        light=smooth((t-.02)/.39)
        intensity=light*(.46+.16*sin(pi*t)**2)
    elif scene=='idle':
        light=.64+.17*(.5-.5*cos(phase))
        intensity=.31+.10*sin(phase)**2
    else:
        light=.53+.32*expression_strength
        intensity=.35+.30*expression_strength
    layer=glow(main,secondary).point(lambda value: round(light*value))
    draw=ImageDraw.Draw(layer)
    accents(draw,kind,phase,main,intensity)
    if scene=='startup':
        arc=smooth(t/.64)
        draw.arc((20,15,204,174),210,210+300*arc,fill=tint(main,.68*light),width=2)
        bloom=smooth((t-.25)/.16)*(1-smooth((t-.54)/.38))
        draw.arc((16,11,208,178),210,210+300*arc,fill=tint(main,.27*bloom),width=2)
        for i in range(10):
            x=77+i*7
            draw.rounded_rectangle((x,180,x+4,182),radius=1,
                                   fill=tint(main,.79*light if arc>(i+1)/11 else .12*light))
    if scene=='idle':
        for i in range(3):
            pulse=.5+.5*cos(phase-i*.95)
            point(draw,103+i*9,181,1.25,tint(main,.24+.32*pulse))
    return ImageChops.screen(frame,layer.resize(frame.size,Image.Resampling.BILINEAR))
