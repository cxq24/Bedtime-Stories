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
        if any(uid in edits for uid,_,_ in items):
            series[2]+=f' · [本系列成片](../../剪辑素材库/{quote(name)}/README.md)'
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
            for u in e['utterances']:
                label=u['speaker']
                if u.get('delivery_hint'):
                    label+='，'+u['delivery_hint']
                lines.extend([f'**{label}**　{u["text"]}', ''])
            lines.extend(['## 原作与改写','',f'{by} · {ref} · 第 {chapter} 篇 *{original}*','',
                          e.get('original_synopsis',''),'',e.get('adaptation_notes','')])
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
