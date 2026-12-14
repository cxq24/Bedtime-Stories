from pathlib import Path
import json,subprocess as sp,numpy as np
P=Path(__file__).resolve().parent
out=P.parents[2]/'Outputs/2026-12-14/fr002-v003'
raw=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',out/'FR002_v003.mp4','-vn','-ar','48000','-f','f32le','-']),'<f4')
units=json.loads((P/'audio/timeline.json').read_text())['units']
slices=[];cursor=0
notes=['# 逐句听音卡','','从编码后的带字视频取音。下表列出目标音，核听状态均为待审。','', '|试听秒数|正片秒数|原文片段|重点读音|','|---|---|---|---|']
for n,lo,hi,word,say in [(1,None,None,'树枝硌着我','gè zhe'),(2,9.2,None,'稳稳地挨在一起','de āi'),(5,26.64,28.18,'碰着蛋','pèng zháo dàn'),(7,None,38.4,'软一点的地方','dì fang'),(10,None,None,'它们可没长腿','zhǎng tuǐ'),(11,53.52,57.5,'他还得留在巢里','hái děi'),(21,None,114.96,'爸爸小心地站起来','de'),(28,None,None,'硌人的树枝','gè rén')]:
    u=units[n-1]
    start=lo or u['start_s'];end=hi or u['end_s']
    wave=raw[round(start*48000):round(end*48000)]
    notes.append(f'|{cursor:.2f}|{start:.2f}|{word}|{say}|')
    slices.extend([wave,np.zeros(24000,dtype='<f4')]);cursor+=len(wave)/48000+.5
sp.run(['ffmpeg','-y','-v','error','-ar','48000','-ac','1','-f','f32le','-i','-','-b:a','160k',out/'readings.mp3'],input=np.concatenate(slices).tobytes(),check=True)
(out/'听音卡.md').write_text('\n'.join(notes)+'\n')
