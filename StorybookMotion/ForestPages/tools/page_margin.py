"""Finish a verified fixed-header master with a small paper margin. Keep the AAC stream and original timing."""
from pathlib import Path
import hashlib
import json
import subprocess as sp
import sys
import tempfile
import numpy as np
import cv2 as cv

D = Path(__file__).resolve().parents[1]

# Origin and size in 1080 x 1920 output pixels. Keep the series default unchanged.
LAYOUTS = {'header-v2': (36, 64, 1008, 1792), 'header-v3': (72, 156, 936, 1664),
           'header-v4': (144, 284, 792, 1408), 'header-v5': (90, 216, 900, 1600),
           # 4:2:0 requires an even offset. Shift one pixel toward the spine.
           'header-v6': (62, 164, 954, 1696)}

def layout(ep, version):
    if version in ('header-v3','header-v4','header-v5','header-v6') and ep != 1:
        raise ValueError('This layout is currently a first-episode review only')
    return LAYOUTS[version]


def paper(path, bounds=LAYOUTS['header-v2']):
    left, top, width, height = bounds
    # Static uncoated cream stock with a soft contact shadow under the sheet.
    rng = np.random.default_rng(32)
    y,x = np.mgrid[:1920,:1080].astype(np.float32)
    base = np.zeros((1920,1080,3),np.float32)
    base[:] = [212,231,246]
    light = 5-6*y/1920-2*x/1080
    for length, strength in [(72,1.3),(10,1),(3,1.6),(1,1.7)]:
        sample = rng.normal(0,strength,(1920//length,1080//length)).astype(np.float32)
        light += cv.resize(sample,(1080,1920),interpolation=cv.INTER_CUBIC)
    for dx,dy,sigma,strength in [(2,7,17,66),(1,2,3,58)]:
        shade = np.zeros_like(x)
        shade[top+dy:top+height+dy,left+dx:left+width+dx] = strength
        light -= cv.GaussianBlur(shade,(0,0),sigma)
    img = np.clip(base+light[:,:,None],0,255).astype(np.uint8)
    if not cv.imwrite(str(path),img):
        raise OSError(path)

def finalize(dest):
    # The overlay filter can report zero duration for the very last frame.
    # Remux the existing packets and let the muxer recover its 40 ms duration.
    for file in [dest/'video.mp4',dest/'phone.mp4']:
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            fixed=Path(tmp)/file.name
            sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(file),'-map','0','-c','copy',
                    '-movflags','+faststart',str(fixed)],check=True)
            fixed.replace(file)


def encode(ep, dest):
    bounds = layout(ep, dest.name)
    left, top, width, height = bounds
    d = D/f'FR{ep:03}'
    src = d/'header-v1/video.mp4'
    check = json.loads((src.parent/'checks.json').read_text())
    if hashlib.sha256(src.read_bytes()).hexdigest()!=check.get('videos',check)['video']['sha256']:
        raise ValueError('Check source master')
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        stock = Path(tmp)/'paper.png'
        paper(stock, bounds)
        graph = ('[1:v]format=yuv420p,loop=loop=-1:size=1:start=0,setpts=N/(25*TB)[bg];'
                 f'[0:v]scale={width}:{height}:flags=lanczos,setsar=1[page];'
                 f'[bg][page]overlay={left}:{top}:shortest=1,setsar=1,split[hd][half];'
                 '[half]scale=540:960:flags=lanczos[mobile]')
        cmd = ['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','2','-i',str(src),
               '-framerate','25','-i',str(stock),'-filter_complex_threads','2','-filter_complex',graph]
        for kind,stream,threads,quality,rate in [('video','hd',3,16,2400),('phone','mobile',1,19,980)]:
            cmd += ['-map','['+stream+']','-map','0:a:0','-c:a','copy','-c:v','libx264',
                    '-pix_fmt','yuv420p','-preset','veryfast','-threads',str(threads),'-crf',str(quality),
                    '-g','150','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-colorspace','smpte170m',
                    '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(dest/(kind+'.mp4'))]
        sp.run(cmd,check=True)
        finalize(dest)

if __name__=='__main__':
    cv.setNumThreads(1)
    episode = int(sys.argv[1])
    version = sys.argv[2] if len(sys.argv)>2 else 'header-v2'
    encode(episode, D/f'FR{episode:03}'/version)
