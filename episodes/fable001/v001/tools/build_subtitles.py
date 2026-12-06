from pathlib import Path
import sys,json
REPO=Path('/workspace/Bedtime-Stories')
sys.path.insert(0,str(REPO/'local'))
import build_long_subtitles as m
m.FIX.update({'小桥':['xiǎo','qiáo'],'过不去':['guò','bú','qù'],'跟着':['gēn','zhe'],'按了回去':['àn','le','huí','qù'],'那得我':['nà','děi','wǒ'],'撞疼':['zhuàng','téng'],'抱着':['bào','zhe'],'篮子':['lán','zi'],'挤歪':['jǐ','wāi'],'栗栗':['lì','lì'],'挤出了':['jǐ','chū','le'],'回过头':['huí','guò','tóu'],'回头看看':['huí','tóu','kàn','kan'],'咚':['dōng'],'两只篮子':['liǎng','zhī','lán','zi'],'皮皮看看':['pí','pí','kàn','kan'],'摸摸篮子':['mō','mo','lán','zi']})
p=REPO/'episodes/fable001/v001'
# Keep short phrases semantically whole instead of leaving fragments like “了篮沿”.
splits={
 'u002':['皮皮和栗栗','堵在小桥中间，','谁也过不去。'],
 'u008':['咚！','两只篮子','撞在了一起。'],
 'u013':['皮皮低头一看，','自己的篮子','已经挤歪了。','栗栗那边，','一颗苹果','被挤出了篮沿。'],
 'u015':['栗栗赶紧','把它按了回去。'],
 'u019':['他试着往后','退了一步。'],
 'u024':['栗栗抱着篮子','走下桥，站到一旁。']}
alignment=json.loads((p/'character-alignment.json').read_text())
for uid,phrases in splits.items():
    a=alignment[uid];assert ''.join(phrases)==a['text'];atoms=[];cursor=0
    for text in phrases:
        end=cursor+len(text)
        times=[v for k,v in a['characters'].items() if cursor<=int(k)<end]
        atoms.append({'start_char':cursor,'end_char':end,'text':text,'hanzi':sum(m.is_hanzi(c) for c in text),'start_s':min(t['start_s'] for t in times),'end_s':max(t['end_s'] for t in times)})
        cursor=end
    a['word_atoms']=atoms
(p/'character-alignment.json').write_text(json.dumps(alignment,ensure_ascii=False,indent=2))
sys.argv=['build_long_subtitles.py','--output-dir',str(p)]
m.main()
f=p/'拼音核对表.md';f.write_text(f.read_text().replace('第ble001集','寓言试片01'))
