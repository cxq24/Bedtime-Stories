"""Build one reading view per used story, check it, or look up prior use."""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import quote


def read(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))


def normalized(value):
    return re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', value).casefold())


def cell(value):
    return value.replace('|', '&#124;').replace('\n', ' ')


def catalog(root):
    profiles = read(root/'workbench/profiles.json')['profiles']
    unique = set()
    for book in read(root/'workbench/story_catalog.json'):
        name = book['name']
        if not name.strip() or name in ('.','..') or '/' in name or chr(92) in name or name in unique:
            raise ValueError(f'系列目录名无效或重复 {name}')
        unique.add(name)
        path = book.get('source') or profiles[book['profile']]['source']
        source = (root/path).resolve()
        if root.resolve() not in source.parents:
            raise ValueError('稿源路径越界')
        data = read(source)
        items = []
        for e in data['episodes']:
            uid = e['id'].upper()
            if not re.fullmatch('[A-Z0-9][A-Z0-9_-]*', uid) or uid in unique or uid=='README':
                raise ValueError(f'篇号无效或重复 {uid}')
            unique.add(uid)
            theme = book['themes'][uid].strip()
            units = e['utterances']
            if not theme or not units or any(not u['text'].strip() or not u['speaker'].strip() for u in units):
                raise ValueError(f'{uid} 缺主题、原文或说话人')
            if len({u['id'] for u in units}) != len(units):
                raise ValueError(f'{uid} 重复句 ID')
            if data.get('revision') or 'story_direction' in e:
                d=e.get('story_direction') or {}
                ids=[u['id'] for u in units]
                rewind=d.get('return_to_start')
                if (not d.get('first_frame') or not d.get('opening_type') or d.get('opening_unit')!=ids[0]
                        or (d['opening_type']=='倒叙')!=bool(rewind) or (rewind and rewind not in ids[1:-1])):
                    raise ValueError(f'{uid} 首帧、开场或倒叙回接点缺失')
                if (len(ids)<3 or d.get('goodnight_unit')!=ids[-1] or units[-1].get('speaker_id')!='narrator'
                        or units[-1]['speaker']!='旁白' or [u['id'] for u in units if u.get('role')=='goodnight']!=ids[-1:]):
                    raise ValueError(f'{uid} 末句须为皮皮妈妈唯一的故事寄语')
            items.append((uid, theme, e))
        if not items or set(book['themes'])!={i[0] for i in items}:
            raise ValueError(f'{name} 主题与集号不一致')
        yield book, path, data['source'], items


def plan(data, roster):
    rows=data['episodes']
    if not rows:
        raise ValueError('缺少分集计划')
    roles={c['id'] for c in roster['characters']} if roster is not None else None
    guests=[]
    ids=set()
    for row in rows:
        uid=row['id'].upper()
        lead=row.get('lead_id','').strip()
        if not uid or uid in ids or not lead or lead in ('narrator','pipi_mother'):
            raise ValueError(f'{uid} 缺少有效主演或篇号重复')
        ids.add(uid)
        if roles is not None and lead not in roles:
            raise ValueError(f'{uid} 主角 {lead} 尚未登记，先核实身份')
        if lead!='pipi':
            if not row.get('lead_reason','').strip():
                raise ValueError(f'{uid} 请说明为何由伙伴主演')
            guests.append(uid)
    if len(guests)>2 or len(guests)*2>=len(rows):
        raise ValueError('皮皮须占多数，伙伴主演全季最多两篇。请复核 '+', '.join(guests))
    return {'皮皮主演':len(rows)-len(guests),'伙伴主演':guests,'核对了角色库':roles is not None,
            '范围':'只检查传入的整季分配。逐篇复核推动故事的是谁。'}


def production_notes(e, roster, design):
    h=e['handoff']
    lines=['', '## 分镜和配音准备', '',
           '**前期稿**　待审。以下为制作提示，未出图、录音或剪辑。句段编号只用于定位，不读出。','',
           f"**首帧与开场**　{h['opening']}",'',f"**系列书装**　{design}",'',
           f"**声音表演**　{h['performance']}",'',f"**连续性**　{h['continuity']}",'',
           '每页选一个瞬间。竖幅水彩铺满，保全耳朵、手势和关键道具。原画不带文字、气泡、页眉和边框，给说话人附近留出对白位置。','',
           '| 页 | 正文句段 | 在画角色 | 无字原画构图 |','|---|---|---|---|']
    for shot in h['shots']:
        first,last=(shot[k].split('_')[-1] for k in ('start_unit','end_unit'))
        span=first if first==last else first+'–'+last
        actors='、'.join(roster[c]['name'] for c in shot['on_page'])
        lines.append(f"| {shot['id']} | {span} | {actors} | {cell(shot['action'])} |")
    lines.extend(['','### 角色与配音表','','| 角色 | 服装版本 | 沿用音色 | 对应句段 |','|---|---|---|---|'])
    for cid in ['narrator',*h['wardrobe']]:
        r=roster[cid]
        name=r['name']
        if cid!='narrator':
            name=f"[{name}](../../{quote(r['identity']['reference']['path'])})"
        cues='、'.join(u['id'].split('_')[-1] for u in e['utterances'] if u['speaker_id']==cid)
        lines.append(f"| {name} | {h['wardrobe'].get(cid,'—')} | {r['voice']['id']} | {cues or '仅出镜'} |")
    lines.extend(['','完整语音参数从[角色库](../../03_素材与参数/角色库/manifest.json)读取。按[剪辑 Skill](../../StorybookMotion/.agents/skills/storybook-motion-editor/SKILL.md)导出交接单。定时以实际配音和词边界为准。','',
                  '```sh',f"python3 StorybookMotion/.agents/skills/storybook-motion-editor/scripts/prepare.py {e['id']}",'```'])
    return lines


def pages(root):
    registry=root/'workbench/video_catalog.json'
    edits=read(registry) if registry.is_file() else {}
    home = ['# 皮皮和小伙伴们 · 已用故事库','',
            '选新故事前先查这里。收录表示已经改写过，不代表稿件已验收或视频已发布。按书名、作者、原章节或情节检索。新系列优先选别的原作。','',
            '正文按系列稿源逐句导出。主题供选题参考，不进入配音。[检索与更新方法](../.agents/skills/bedtime-story-studio/references/library.md)','',
            '| 系列 | 原作 | 作者 | 篇数 |','|---|---|---|---|']
    if edits:
        home[2:2]=['[按系列查成片和封面](../剪辑素材库/README.md)','']
    listing = []
    for book,path,src,items in catalog(root):
        name = book['name']
        title = src['title']
        author = src['author']
        url = src.get('url')
        book_ref = f'[{title}]({url})' if url else title
        home.append(f'| [{name}]({quote(name)}/README.md) | {book_ref} | {author} | {len(items)} |')
        heading = ['| 篇号 | 题目 | 主题 | 角色 | 原篇名 |','|---|---|---|---|---|']
        series = [f'# {name} · {len(items)} 篇','',f'[全部系列](../README.md) · {book_ref} · {author} · [稿源](../../{quote(path)})','']+heading
        if any(e.get('handoff') for _,_,e in items):
            roster={r['id']:r for r in read(root/'03_素材与参数/角色库/manifest.json')['characters']}
            design=read(root/path)['design']
            series[2]+=f" · [系列设计](../../{quote(str(Path(path).parents[1]))}/README.md) · 含分镜与配音计划"
            series[4]=heading[0]=heading[0].replace('原篇名','取材线索')
        if any(uid in edits for uid,_,_ in items):
            series[2]+=f' · [本系列成片](../../剪辑素材库/{quote(name)}/README.md)'
        if any(e.get('story_direction') for _,_,e in items):
            series[4:4]=['**V7.1 改稿待审**　每篇含首帧和皮皮妈妈的故事寄语。已有成片仍为旧稿版本。','']
        listing.extend(['',f'## {name}','']+heading)
        for uid,theme,e in items:
            story = e['title']
            cast = '、'.join(e['cast'])
            chapter = e.get('original_chapter', e['number'])
            original = e['original_title']
            origin = e.get('source',src)
            link = origin.get('url')
            work = origin['title']
            ref = f'[{work}]({link})' if link else work
            by = origin['author']
            for prefix,table in [('',series),(quote(name)+'/',listing)]:
                table.append(f'| {uid} | [{cell(story)}]({prefix}{uid}.md) | {cell(theme)} | {cell(cast)} | {cell(original)} |')
            lines=[f'# {uid} · {story}', '',f'[全部系列](../README.md) / [{name}](README.md) · [原始稿件](../../{quote(path)})','',
                   f'**主题**　{theme}', '',f'**角色**　{cast}　｜　皮皮妈妈旁白','',
                   f'**故事梗概**　{e["synopsis"]}', '', '## 故事正文','']
            if uid in edits:
                lines[2]+=f' · [视频与封面](../../剪辑素材库/{quote(name)}/{uid}.md)'
            h=e.get('handoff')
            if h:
                lines[2]+=' · [分镜和声音](#分镜和配音准备)'
            direction=e.get('story_direction')
            if direction:
                lines[2]=lines[2].replace('原始稿件','本版稿源').replace('视频与封面','历史视频与封面')
                note='V7.1 改稿待审。首句随画入，制作提示与小标题不读。'
                if direction['return_to_start']:
                    cue=direction['return_to_start'].split('_')[-1]
                    note+=f' 从 {cue} 回到事情的起点。'
                lines[-2:-2]=[f"**{direction['opening_type']} · 首帧**　{direction['first_frame']}。",'',note,'']
            for u in e['utterances']:
                label=u['speaker']
                if u.get('role')=='goodnight':
                    lines.extend(['## 皮皮妈妈的故事寄语',''])
                    label='皮皮妈妈'
                if u.get('delivery_hint'):
                    label+='，'+u['delivery_hint']
                cue=f"`{u['id'].split('_')[-1]}` " if h or direction else ''
                lines.extend([f'{cue}**{label}**　{u["text"]}', ''])
            source_line=f'{by} · {ref} · 取材线索为{original}' if h else f'{by} · {ref} · 第 {chapter} 篇 *{original}*'
            lines.extend(['## 原作与改写','',source_line,'',
                          e.get('original_synopsis',''),'',e.get('adaptation_notes','')])
            if h:
                lines.extend(production_notes(e,roster,design))
            yield Path(name)/(uid+'.md'), '\n'.join(lines).rstrip()+'\n'
        yield Path(name)/'README.md','\n'.join(series)+'\n'
    yield Path('README.md'),'\n'.join(home+listing)+'\n'


def matches(root, query):
    q=normalized(query)
    if not q:
        raise ValueError('请提供书名、篇名、作者、角色、主题或情节关键词')
    for book,_,src,items in catalog(root):
        names=[book['name'],src['title'],*book.get('aliases',[])]
        for uid,theme,e in items:
            origin=e.get('source',src)
            fields=names+[origin['title'],origin['author'],src['author'],uid,e['title'],theme,e['original_title'],e['synopsis'],
                          e.get('original_synopsis',''), *e['cast'],*(u['text'] for u in e['utterances'])]
            if any(q in normalized(f) for f in fields):
                yield {'series':book['name'],'id':uid,'title':e['title'],'theme':theme,
                       'chapter':e['original_title'],'path':f'故事库/{book["name"]}/{uid}.md'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['build','check','find','plan'])
    p.add_argument('query',nargs='?')
    p.add_argument('--root',type=Path,default=Path.cwd())
    args=p.parse_args()
    if args.mode=='plan':
        if not args.query:
            p.error('plan 需要全季计划 JSON')
        manifest=args.root/'03_素材与参数/角色库/manifest.json'
        print(json.dumps(plan(read(Path(args.query)),read(manifest) if manifest.is_file() else None),ensure_ascii=False,indent=2))
        return
    if args.mode=='find':
        if not args.query:
            p.error('find 需要检索词')
        print(json.dumps(list(matches(args.root,args.query)),ensure_ascii=False,indent=2))
        return
    dest=args.root/'故事库'
    expected=dict(pages(args.root))
    stale=[]
    for rel,body in expected.items():
        target=dest/rel
        if dest.is_symlink() or target.parent.is_symlink() or target.is_symlink():
            raise ValueError(f'拒绝写入符号链接 {rel}')
        if target.is_file() and target.read_text(encoding='utf-8')==body:
            continue
        if args.mode=='build':
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(body,encoding='utf-8')
        else:
            stale.append(str(rel))
    stale.extend(str(f.relative_to(dest)) for f in dest.rglob('*.md') if f.relative_to(dest) not in expected)
    if stale:
        raise ValueError('缺失、过期或未登记的阅读稿，请复核 '+', '.join(stale))
    print(args.mode, sum(k.name!='README.md' for k in expected),'篇',len(expected),'个 Markdown 文件')


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,TypeError,KeyError) as exc:
        sys.exit(f'故事库检查失败 {exc}')
