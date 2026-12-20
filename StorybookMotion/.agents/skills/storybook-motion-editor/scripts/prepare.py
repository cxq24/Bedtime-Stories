"""Export a preproduction plan. Never invent timestamps, media or approval."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / '.agents/skills/bedtime-story-studio/scripts'))
from library import read, plan


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def prepare(series, ep, cast):
    uid = ep['id']
    h = ep['handoff']
    units = ep['utterances']
    ids = [x['id'] for x in units]
    require(len(ids)==len(set(ids)) and ids, f'{uid} 句 ID 重复或为空')
    require(all(h.get(k) for k in ('opening','performance','continuity','shots','wardrobe')), f'{uid} 缺交接信息')
    require(h['status']=='plan_only', f'{uid} 请检查素材版本')
    people = set(h['wardrobe'])
    require(ep['lead_id'] in people, f'{uid} 没有主角')
    require(set(ep['cast'])=={cast[k]['name'] for k in people}, f'{uid} 角色表不匹配')
    actors = {}
    for cid in sorted(people | {'narrator'}):
        item = cast[cid]
        costume = h['wardrobe'].get(cid)
        if cid!='narrator':
            require(costume in [w['id'] for w in item['wardrobe']['variants']], f'{uid} 衣着 {cid}')
            require(item['identity']['reference']['path'], f'{uid} 缺少原始形象 {cid}')
        actors[cid] = dict(name=item['name'], identity=item['identity']['reference'],
                           anchors=item['identity'].get('anchors'), wardrobe_id=costume,
                           wardrobe=next((v for v in item.get('wardrobe',{}).get('variants',[]) if v['id']==costume),None),
                           voice=item['voice'], prosody=item.get('prosody'))
    for row in units:
        cid = row['speaker_id']
        require(cid in actors and row['speaker']==('旁白' if cid=='narrator' else cast[cid]['name'])
                and row['text'].strip(), f'{uid} 检查句子 {row["id"]}')
    pages = []
    pos = 0
    seen = set()
    for n,shot in enumerate(h['shots'],1):
        start,end = ids.index(shot['start_unit']),ids.index(shot['end_unit'])
        sid = shot['id']
        require(start==pos and end>=start and sid==f'S{n:02d}', f'{uid} {sid} 页序不连续')
        visible = set(shot['on_page'])
        speakers = {u['speaker_id'] for u in units[start:end+1]} - {'narrator'}
        require(speakers<=visible<=people, f'{uid} {sid} 说话人与在画角色不符')
        seen.update(visible)
        labels = '、'.join(cast[c]['name'] for c in shot['on_page'])
        prompt = f"竖幅无字水彩，暖色纸纹，画面铺满。{labels}。{shot['action']}。按本页选定瞬间组织视线，保全耳朵与关键道具，留对白净区。不绘字、气泡、页眉或书框。"
        pages.append(dict(**shot, prompt=prompt, previous_action=pages[-1]['action'] if pages else None,
                          units=ids[start:end+1], image=None))
        pos = end+1
    require(pos==len(units) and people==seen, f'{uid} 句子或登场角色未覆盖')
    d=ep.get('story_direction')
    if series.get('revision') or d:
        require(d and d['opening_unit']==ids[0] and d['goodnight_unit']==ids[-1]
                and units[-1]['speaker_id']=='narrator' and units[-1].get('role')=='goodnight',
                f'{uid} 开场或皮皮妈妈寄语错位')
        if d['opening_type']=='倒叙':
            require(d['return_to_start'] in [s['start_unit'] for s in h['shots'][1:]], f'{uid} 倒叙缺回接页')
    return dict(id=uid, title=ep['title'], series=series['series_title'], version=series['version'],
                stage='plan_only', synopsis=ep['synopsis'], lead_id=ep['lead_id'],
                story_direction=ep.get('story_direction'),
                design=series['design'], opening=h['opening'], performance=h['performance'],
                continuity=h['continuity'], cast=actors, units=units, shots=pages,
                still_required=['无字原画及连续性审校','定稿配音与真实词时','读音卡及听审','剪辑授权'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('episode', nargs='?')
    g.add_argument('--check-all', action='store_true')
    p.add_argument('--root', type=Path, default=ROOT)
    args=p.parse_args()
    root=args.root
    profiles=read(root/'workbench/profiles.json')['profiles']
    roster=read(root/'03_素材与参数/角色库/manifest.json')
    cast={r['id']:r for r in roster['characters']}
    require(len(cast)==len(roster['characters']), '重复角色 ID')
    themes={uid:topic for book in read(root/'workbench/story_catalog.json') for uid,topic in book['themes'].items()}
    done=set()
    shots=units=0
    for spec in profiles.values():
        if not spec.get('preproduction'):
            continue
        series=read(root/spec['source'])
        plan(series,roster)
        for ep in series['episodes']:
            uid=ep['id']
            require(uid not in done and re.fullmatch(spec['item_pattern'],uid),f'编号冲突 {uid}')
            done.add(uid)
            material=prepare(series,ep,cast)
            material['theme']=themes[uid]
            material['source_path']=spec['source']
            shots+=len(material['shots'])
            units+=len(material['units'])
            if args.episode and uid==args.episode.upper():
                print(json.dumps(material,ensure_ascii=False,indent=2))
                return
    if args.episode or not done:
        raise ValueError('未查到该前期计划，旧工程请按 RECORD 和实际分镜交接')
    print(f'{len(done)} 篇，{shots} 页，{units} 个配音单元。仅验证计划与参考配置，媒体未制作。')


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError) as exc:
        sys.exit(str(exc))
