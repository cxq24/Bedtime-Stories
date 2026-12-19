"""Find bibliographic leads. Only the provided queries are sent online."""
import argparse
import html
import json
import re
import sys
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from pathlib import Path
from library import catalog, normalized


def get(url):
    req = Request(url, headers={'User-Agent':'BedtimeStoryStudio/1.0 (https://github.com/cxq24/Bedtime-Stories)'})
    with urlopen(req, timeout=16) as response:
        return response.read(2_000_000).decode('utf-8')


def chinese(query):
    url='https://zh.wikisource.org/w/api.php?action=query&list=search&srsearch='+quote(query)+'&format=json'
    data=json.loads(get(url))['query']['search']
    for hit in data:
        t=hit['title']
        if not re.search('判决书|裁定书|通知书|判決書|裁定書|通知書|判決|公报|公告',t):
            yield t, '', 'https://zh.wikisource.org/wiki/'+quote(t)


def world(query):
    page=get('https://www.gutenberg.org/ebooks/search/?'+urlencode({'query':query}))
    if 'booklink' not in page and 'no records' not in page.lower() and 'no books' not in page.lower():
        raise ValueError('未识别目录，需直接复查网站')
    for block in re.findall(r'<li class="booklink">(.*?)</li>',page,re.S):
        def field(css):
            m=re.search(r'<span class="'+css+r'">(.*?)</span>',block,re.S)
            return html.unescape(re.sub('<[^>]*>','',m[1]).strip()) if m else ''
        code=re.search(r'href="(/ebooks/\d+)"',block)
        if code and field('title'):
            yield field('title'),field('subtitle'),'https://www.gutenberg.org'+code[1]


def used_titles(root):
    titles={}
    for book,_,src,items in catalog(root):
        for s in [book['name'],src['title'],*book.get('aliases',[])]:
            titles[normalized(s)]=book['name']
        for uid,_,e in items:
            for s in [e['title'],e['original_title'],e.get('source',{}).get('title','')]:
                if normalized(s):
                    titles[normalized(s)]=uid
    return titles


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--zh',help='中文维基文库检索词')
    p.add_argument('--world',help='Project Gutenberg 检索词')
    p.add_argument('--limit',type=int,default=6,choices=range(1,21))
    p.add_argument('--root',type=Path,default=Path.cwd())
    a=p.parse_args()
    if not (a.zh or a.world):
        p.error('指定 --zh 或 --world，或同时使用两者')
    known=used_titles(a.root) if (a.root/'workbench/story_catalog.json').is_file() else {}
    results={'说明':'仅书目线索。来源语言不能确定作者国别，须再读原文、核权利和情节。','已加载本地目录':bool(known),
             '候选':[],'已用或近名待复核':[],'异常':[]}
    for label,q,fn in [('中文维基文库',a.zh,chinese),('Project Gutenberg',a.world,world)]:
        if not q:
            continue
        try:
            count=0
            for title,by,url in fn(q):
                hit={'来源':label,'题名':title,'署名线索':by,'链接':url}
                name=normalized(title)
                match=next((v for k,v in known.items() if k==name or (len(k)>=4 and k in name)),None)
                if match:
                    hit['可能重复']=match
                    results['已用或近名待复核'].append(hit)
                elif count<a.limit:
                    results['候选'].append(hit)
                    count+=1
        except (OSError,ValueError,KeyError) as exc:
            results['异常'].append(f'{label} 检索未完成 {exc}')
    print(json.dumps(results,ensure_ascii=False,indent=2))
    return int(bool(results['异常']))


if __name__=='__main__':
    sys.exit(main())
