"""FR004 proof 2. Speech is printed in paper coordinates before lighting and curling."""
import subprocess as sp
import sys
from pathlib import Path
from functools import lru_cache
from math import pi, sin
import cv2 as cv
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import sample as base

FPS, OFFSET, STOP = base.FPS, base.LEAD, base.STOP
TURNS = base.TURNS
LINES = {0: (0, 1), 1: (6, 7), 2: (14, 15)}
CUES = base.cuts[:22]
assert set(sum(LINES.values(), ())) == {i for i,c in enumerate(CUES) if c['speaker_id'] != 'narrator'}

def speech(page, f):
    for i in LINES.get(page, ()):
        c = CUES[i]
        if c['start'] <= f < c['end']:
            return i
        # A final line still on the page at lift stays there until covered.
        if page < len(TURNS):
            start, end = TURNS[page]
            if c['start'] <= start < c['end'] <= f < end:
                return i
    return None

@lru_cache(None)
def printed(page, cue):
    blank = base.page(page)
    if cue is None:
        return blank
    assert cue in LINES[page] and CUES[cue]['speaker_id'] != 'narrator'
    paper = blank.copy()
    x, y, card, mask = base.card(cue)
    base.blend(paper[y:y+mask.shape[0], x:x+mask.shape[1]], card, mask)
    return paper

def bend(printed_face, u):
    # Slight foreshortening as the outer edge lifts. Spine remains fixed.
    # Pass the whole printed front, including dots, into the cylindrical turn.
    h,w = printed_face.shape[:2]
    y,x = np.mgrid[0:h:4,0:w:4].astype('f')
    v = np.clip(x/w,0,1)
    t = sin(pi*min(1,u/.91))**2
    reach = v*v*(1.0 + .22*y/h)*t
    sx = x + 83*reach
    sy = y + (16 + 21*(.5-y/h))*reach
    # Bilinear maps on a 4px grid, correcting the half-pixel offset at resize.
    dx = cv.resize(sx-x,(w,h))
    dy = cv.resize(sy-y,(w,h))
    xx,yy = base.grid()
    return cv.remap(printed_face,xx+dx,yy+dy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)

def frame(f):
    if f < 22:  # First spoken word starts on frame 22 of original audio.
        return base.compose(f)
    page = sum(f>=end for _,end in TURNS)
    face = printed(page,speech(page,f))
    if page < len(TURNS):
        a,b = TURNS[page]
        if a < f < b:
            u=(f-a)/(b-a)
            return base.turn(bend(face,u),printed(page+1,speech(page+1,f)),u)
    if (f+OFFSET)/FPS < 5.75:
        # Original red leaf / ripples and first two dialogue cards, on a flat page.
        assert page == 0 and f < CUES[2]['start']
        return base.compose(f)
    return face

def check():
    for idx,(a,b) in enumerate(TURNS):
        assert speech(idx+1,b) is None
        assert np.array_equal(frame(b),base.page(idx+1))
    for i,c in enumerate(CUES):
        m = (c['start']+c['end'])//2
        p = sum(m>=b for _,b in TURNS)
        if c['speaker_id']=='narrator':
            assert speech(p,m) is None
            if not any(a<m<b for a,b in TURNS):
                assert np.array_equal(frame(m),base.page(p))
        else:
            assert speech(p,m)==i
    for p in [1,2]:
        a,b = TURNS[p]
        assert speech(p,a)==speech(p,b-1)==LINES[p][-1]
    print('Cue routing and landing checks passed.',flush=True)

def render():
    check()
    source = HERE.parent/'FR004-turn.mp4'
    target = HERE/'FR004-paper.mp4'
    args = ['ffmpeg','-nostdin','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24',
            '-s','1080x1920','-r','25','-i','-','-i',str(source),'-map','0:v','-map','1:a',
            '-filter_threads','1','-vf','scale=out_color_matrix=bt709,format=yuv420p',
            '-c:v','libx264','-threads','3','-preset','veryfast','-crf','16','-g','75',
            '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-c:a','copy','-movflags','+faststart',str(target)]
    pr=sp.Popen(args,stdin=sp.PIPE)
    try:
        for f in range(-OFFSET,STOP):
            if f%100==0: print(f,flush=True)
            pr.stdin.write(frame(f))
    finally:
        pr.stdin.close()
        if pr.wait(): raise RuntimeError('Encoding failed')
    sp.run(['ffmpeg','-y','-v','error','-xerror','-i',str(target),'-vf','scale=540:960:flags=lanczos',
            '-c:v','libx264','-preset','veryfast','-crf','20','-threads','3','-c:a','copy',
            '-movflags','+faststart',str(HERE/'FR004-paper-phone.mp4')],check=True)

if __name__ == '__main__':
    render()
