"""Read back the finished pack. No device access or source artwork is required."""
import argparse
import base64
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import struct
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

import build

HERE = build.HERE
POSE = {4: .26, 12: .56, 13: .375, 14: .57, 22: .28, 26: .61, 50: .46, 64: .94,
        77: .51, 80: .52, 83: .68, 102: .28, 104: .57, 108: .47, 118: .36}


for i in [6,9,58,61,127]:POSE[i]=.84
for i in [8,11,60,63,129]:POSE[i]=.13
for i in [15,18,33,64,82,85,88,91,111,114]:POSE[i]=.93
for i in [17,20,35,66,84,87,90,93,113,116]:POSE[i]=.07
for i in (2,3,5,29,30,38,47,53,54,56,68,74,81,101,117,119,120,122,126):
    POSE[i]=.57
def require(condition, message):
    if not condition:
        raise ValueError(message)


def jpeg_frames(data, row):
    start, count = struct.unpack_from('<II', data)
    require(count == row['frames'] and count >= 1, 'unexpected frame count')
    require(start == 8 + 8 * count and start < len(data), 'bad index length')
    cursor = start
    for i in range(count):
        offset, length = struct.unpack_from('<II', data, 8 + 8 * i)
        require(offset == cursor and offset + length <= len(data), f'offset mismatch at {i}')
        require(4 <= length <= 14000, f'bad JPEG size at {i} ({length})')
        blob = data[offset:offset + length]
        require(blob[:2] == b'\xff\xd8' and blob[-2:] == b'\xff\xd9', f'bad JPEG markers at {i}')
        with Image.open(io.BytesIO(blob)) as image:
            require(image.format == 'JPEG' and image.size == (row['width'], row['height']),
                    f'dimension or format mismatch at {i}')
            image.load()
            yield image.convert('RGB'), length
        cursor += length
    require(cursor == len(data), 'trailing bytes in DAT')


def read_dat(data, row):
    """Select a representative actual frame that has both visible eyes and a readable cue."""
    scores, visible, hashes = [], [], []
    peak = 0
    for i, (image, size) in enumerate(jpeg_frames(data, row)):
        peak = max(peak, size)
        hashes.append(hashlib.sha256(image.convert('RGBA').tobytes()).hexdigest())
        # Test the full-resolution decoded image. Thumbnail statistics are used for ranking only.
        histogram = image.convert('L').histogram()
        visible.append(sum(histogram[44:]))
        rgb = image.resize((48, 56), Image.Resampling.BOX)
        r, g, b = rgb.split()
        vivid = ImageChops.lighter(ImageChops.difference(r, b), ImageChops.difference(g, b))
        color = sum(vivid.histogram()[60:])
        bright = sum(rgb.convert('L').histogram()[155:])
        phase = i / max(1, row['frames']-1)
        scores.append((bright + color * 1.9) * (1 - .55 * abs(phase - .5)))
    index = max(range(len(scores)), key=scores.__getitem__)
    if row['id'] in POSE:
        index = round((len(scores)-1) * POSE[row['id']])
    start, length = struct.unpack_from('<II', data, 8 + 8 * index)
    with Image.open(io.BytesIO(data[start:start+length])) as image:
        poster = image.convert('RGB')
    return poster, {'hashes': hashes, 'visible': visible, 'poster_frame': index, 'max_jpeg_bytes': peak}


# One offscreen renderer per composition. Frame signatures are taken over exactly
# the same opaque-black RGBA representation as the decoded JPEG sequences.
REPLAY = r"""async ({data, row, pose}) => {
  const width = data.w, height = data.h;
  const make = opaque => {
    const canvas = document.createElement('canvas');
    canvas.width=width; canvas.height=height;
    return canvas.getContext('2d',{alpha:!opaque,willReadFrequently:true});
  };
  const raw=make(false), out=make(true);
  const anim=lottie.loadAnimation({animationData:data,renderer:'canvas',loop:false,autoplay:false,
    rendererSettings:{context:raw,clearCanvas:true}});
  const hashes=[],visible=[];
  let best=-1,poster_frame=0,poster='';
  let error=null;
  anim.addEventListener('error',()=>{error='Lottie rendering error';});
  try {
    await new Promise((resolve,reject)=>{
      const timer=setTimeout(()=>reject(Error('DOMLoaded timeout')),10000);
      anim.addEventListener('DOMLoaded',()=>{clearTimeout(timer);resolve();});
      anim.addEventListener('data_failed',()=>{clearTimeout(timer);reject(Error('data_failed'));});
    });
    for(let f=0;f<row.frames;f++){
      anim.goToAndStop(f,true);
      if(error)throw Error(error+' at '+f);
      out.fillStyle='black';out.fillRect(0,0,width,height);
      out.drawImage(raw.canvas,0,0);
      const pixels=out.getImageData(0,0,width,height).data;
      const hash=new Uint8Array(await crypto.subtle.digest('SHA-256',pixels));
      hashes.push(Array.from(hash,v=>v.toString(16).padStart(2,'0')).join(''));
      let lit=0,bright=0,color=0;
      for(let j=0;j<pixels.length;j+=4) {
        const r=pixels[j],g=pixels[j+1],b=pixels[j+2];
        const lum=.299*r+.587*g+.114*b;
        if(lum>=44)lit++;
        if(lum>=155)bright++;
        if(Math.abs(r-b)>60 || Math.abs(g-b)>60)color++;
      }
      visible.push(lit);
      const t=f/Math.max(1,row.frames-1);
      const score=pose===null?(bright+1.9*color)*(1-.55*Math.abs(t-.5)):1-Math.abs(t-pose);
      if(score>best) {best=score;poster_frame=f;}
    }
    anim.goToAndStop(poster_frame,true);
    out.fillStyle='#000';out.fillRect(0,0,width,height);out.drawImage(raw.canvas,0,0);
    const check=await crypto.subtle.digest('SHA-256',out.getImageData(0,0,width,height).data);
    if(Array.from(new Uint8Array(check),v=>v.toString(16).padStart(2,'0')).join('')!==hashes[poster_frame])
      throw Error('seeked poster differs from sequential playback at '+poster_frame);
    poster=out.canvas.toDataURL('image/png').split(',')[1];
    return {hashes,visible,poster_frame,poster};
  } finally {anim.destroy();}
}"""


def read_vector(page, data, row):
    doc = json.loads(data)
    require(len(data) < 245000, 'oversized vector')
    require(doc['op'] - doc['ip'] == row['frames'] and doc['fr'] == row['fps'],
            'vector frame count or frame rate mismatch')
    require((doc['w'], doc['h']) == (row['width'], row['height']), 'vector dimension mismatch')
    result = page.evaluate(REPLAY, dict(data=doc, row=row, pose=POSE.get(row['id'])))
    with Image.open(io.BytesIO(base64.b64decode(result.pop('poster')))) as image:
        poster = image.convert('RGB')
    return poster, result


def inspect(row, page=None):
    data = (HERE / row['src']).read_bytes()
    image, stats = read_dat(data, row) if row['type'] else read_vector(page, data, row)
    hashes = stats.pop('hashes')
    visible = stats.pop('visible')
    require(len(visible) == len(hashes) == row['frames'], 'not all frames rendered')
    stats.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                 min_visible_pixels=min(visible), distinct_frames=len(set(hashes)),
                 black_frames=[i for i, count in enumerate(visible) if count < 12],
                 sequence_sha256=hashlib.sha256(bytes.fromhex(''.join(hashes))).hexdigest())
    return image.transpose(Image.Transpose.ROTATE_90), stats


def sheet(rows, images):
    columns = 10
    w, h = 156, 154
    surface = Image.new('RGB', (columns*w, ((len(rows)+columns-1)//columns)*h), '#1b1c20')
    draw = ImageDraw.Draw(surface)
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/consolab.ttf', 15)
    except OSError:
        font = ImageFont.load_default()
    for i, row in enumerate(rows):
        x, y = i % columns * w, i // columns * h
        id_ = row['id']
        if id_ in images:
            surface.paste(images[id_], (x+4, y+4))
        draw.text((x+6,y+132), f'{id_:03}', font=font, fill='#a4ffce' if id_<=116 else '#afd5ed')
    surface.save(HERE/'contact.jpg', quality=94, subsampling=0)


def verify(dat_only=False):
    rows = build.catalog()
    require(sorted(r['id'] for r in rows) == list(range(1,130)), 'expected IDs 1 to 129')
    if dat_only:
        rows = [r for r in rows if r['type']]
    labels = build.load(HERE/'dat-labels.json')
    if not dat_only:
        labels.update(build.load(HERE/'vector-labels.json'))
    seen = defaultdict(list)
    results, issues, thumbnails = [], [], {}
    with sync_playwright() as pw:
        page = browser = None
        if not dat_only:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page()
            # Local-only synthetic origin for Web Crypto. No request reaches the network.
            page.route('**/*', lambda route: route.fulfill(content_type='text/html', body='<!doctype html>'))
            page.goto('https://eva-verify.local/')
            page.add_script_tag(path=str(build.ASSETS/'lottie.min.js'))
        for row in rows:
            id_ = row['id']
            row['description'] = labels.get(str(id_), '')
            result = {key:row[key] for key in ('id','name','type','width','height','frames')}
            results.append(result)
            try:
                image, stats = inspect(row, page)
                result.update(stats)
                seen[stats['sequence_sha256']].append(id_)
                if stats['black_frames']:
                    issues.append([id_, 'black frames', stats['black_frames']])
                if stats['distinct_frames'] < 2 and not (id_ == 1 and row['frames'] == 1):
                    issues.append([id_, 'static sequence'])
                if not row['description']:
                    issues.append([id_, 'missing description'])
                if not dat_only:
                    dest = HERE/row['poster']
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    image.save(dest, format='WEBP', quality=94, method=4)
                    image.thumbnail((148,126), Image.Resampling.LANCZOS)
                    thumbnails[id_] = image
                print(f"{id_:03} {row['name']}  {stats['distinct_frames']}/{row['frames']}", flush=True)
            except Exception as exc:
                result['error'] = str(exc)
                issues.append([id_,str(exc)])
                print('ERROR', id_, exc, flush=True)
        if browser:
            browser.close()
    duplicates = [ids for ids in seen.values() if len(ids)>1]
    summary = dict(ok=not (issues or duplicates), checked=sum(len(ids) for ids in seen.values()),
                   dat=sum(r['type']==1 for r in rows), lottie=sum(r['type']==0 for r in rows),
                   total_frames=sum(r['frames'] for r in results if 'sequence_sha256' in r),
                   distinct_sequences=len(seen), duplicates=duplicates, issues=issues)
    print(json.dumps(summary, ensure_ascii=False))
    if not dat_only:
        (HERE/'validation.json').write_text(json.dumps({**summary, 'items':results}, ensure_ascii=False, indent=2), encoding='utf8')
        sheet(rows, thumbnails)
        if summary['ok']:
            (HERE/'catalog-full.js').write_bytes(b'window.fullCatalog='+build.enc(rows)+b';\n')
    return summary['ok']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dat-only', action='store_true', help='Read DATs only without writing any files')
    sys.exit(0 if verify(parser.parse_args().dat_only) else 1)
