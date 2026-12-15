"""BAR禅 コラムのページを作る道具。
使い方: python build_column.py SITE_DIR ARTICLE_JSON
ARTICLE_JSON: {"slug","title","description","date","body"} 原稿は column/src/*.md （先頭に title/description/date/slug、本文は ## 見出し・空行で段落）
"""
import json, sys, os, html, datetime, re
BASE="https://syuzi0717-pixel.github.io/bar-zen-kobe/"
CSS='''body{margin:0;background:#0F0E0C;color:#EAE3D2;font-family:"Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",sans-serif;line-height:2;letter-spacing:.04em;-webkit-font-smoothing:antialiased}
a{color:#E7CB8A;text-decoration:none}a:hover{color:#F6E6BE}
.head{display:flex;justify-content:space-between;align-items:center;padding:18px clamp(20px,5vw,64px);border-bottom:1px solid #2D2920}
.logo{font-family:"Zen Old Mincho",serif;font-size:22px;letter-spacing:.18em;color:#EAE3D2}
.head nav a{font-size:12px;letter-spacing:.14em;color:#B4AB98;margin-left:18px}
main{max-width:760px;margin:0 auto;padding:64px 24px 90px}
.label{font-family:"Zen Old Mincho",serif;font-size:13px;letter-spacing:.3em;color:#C9A35A;margin:0}
h1{font-family:"Zen Old Mincho",serif;font-weight:500;font-size:clamp(24px,4.4vw,34px);line-height:1.6;color:#E7CB8A;margin:10px 0 6px}
.date{font-size:12px;color:#8F877A;margin:0 0 40px}
h2{font-family:"Zen Old Mincho",serif;font-weight:500;font-size:21px;color:#EAE3D2;margin:48px 0 10px;padding-left:14px;border-left:2px solid #C9A35A}
p{font-size:15.5px;color:#CFC6B2;margin:0 0 1.4em}
.list a{display:block;padding:22px 0;border-bottom:1px solid #2D2920}
.list .t{font-family:"Zen Old Mincho",serif;font-size:18px;color:#EAE3D2}.list .d{display:block;font-size:12px;color:#8F877A;margin-top:4px}
.shop{margin-top:56px;padding:24px 26px;border:1px solid #2D2920;background:#17150F;font-size:14px;color:#B4AB98;line-height:1.9}
.shop b{color:#E7CB8A;font-weight:500}
.back{margin-top:40px;font-size:14px}
footer{text-align:center;padding:30px 0 40px;font-size:11px;color:#6F685D;border-top:1px solid #2D2920}'''
FONTS='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Zen+Old+Mincho:wght@400;500&family=Zen+Kaku+Gothic+New:wght@400;500&display=swap" rel="stylesheet">'
SHOP='''<div class="shop"><b>BAR禅（バー禅）</b><br>兵庫県神戸市中央区北長狭通1-20-9 館ビル1階（ビルの西側、青い木の引き戸）<br>各線三宮駅から徒歩5分／月〜土 18:00〜翌3:00・日祝 18:00〜終電頃／不定休<br>10席（ローカウンター）／チャージ500円／ご予約はお電話で <a href="tel:078-392-2199">078-392-2199</a></div>'''
HEAD='''<header class="head"><a class="logo" href="../">BAR 禅</a><nav><a href="../">TOP</a><a href="./">COLUMN</a><a href="../#bz-reserve">RESERVE</a></nav></header>'''
FOOT='<footer>© BAR ZEN All Rights Reserved.</footer>'
def md(body):
    out=[]
    for blk in re.split(r'\n\s*\n',body.strip()):
        blk=blk.strip()
        if blk.startswith('## '): out.append(f'<h2>{html.escape(blk[3:].strip())}</h2>')
        else: out.append('<p>'+html.escape(blk).replace('\n','<br>')+'</p>')
    return '\n'.join(out)
def page(title,desc,url,body_html,ld):
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{url}"><meta property="og:type" content="article"><meta property="og:image" content="{BASE}images/counter.webp"><meta property="og:site_name" content="BAR禅"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">{FONTS}<link rel="stylesheet" href="column.css">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script></head><body>{HEAD}<main>{body_html}</main>{FOOT}</body></html>'''
def read_md(path):
    t=open(path,encoding='utf-8').read().replace('\r\n','\n')
    m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S)
    meta={}
    for line in m.group(1).splitlines():
        if ':' in line: k,v=line.split(':',1); meta[k.strip()]=v.strip()
    meta['body']=m.group(2).strip(); meta.setdefault('slug',os.path.basename(path)[:-3])
    return meta
def write_md(site,a):
    d=os.path.join(site,'column','src'); os.makedirs(d,exist_ok=True)
    p=os.path.join(d,a['slug']+'.md')
    open(p,'w',encoding='utf-8').write(f"---\ntitle: {a['title']}\ndescription: {a['description']}\ndate: {a['date']}\nslug: {a['slug']}\n---\n{a['body'].strip()}\n")
    return p
def build_all(site):
    cdir=os.path.join(site,'column'); os.makedirs(cdir,exist_ok=True)
    open(os.path.join(cdir,'column.css'),'w',encoding='utf-8').write(CSS)
    src=os.path.join(cdir,'src')
    arts=[read_md(os.path.join(src,f)) for f in sorted(os.listdir(src)) if f.endswith('.md')] if os.path.isdir(src) else []
    arts.sort(key=lambda x:x['date'],reverse=True)
    for a in arts:
        url=f"{BASE}column/{a['slug']}.html"
        ld={"@context":"https://schema.org","@type":"BlogPosting","headline":a['title'],"description":a['description'],"datePublished":a['date'],"dateModified":a['date'],
            "author":{"@type":"Person","name":"BAR禅 店主"},"publisher":{"@id":BASE+"#bar"},"mainEntityOfPage":url,"image":BASE+"images/counter.webp","about":{"@id":BASE+"#bar"}}
        body=f'<p class="label">COLUMN</p><h1>{html.escape(a["title"])}</h1><p class="date">{a["date"]}　BAR禅 店主</p>{md(a["body"])}{SHOP}<p class="back"><a href="./">← コラム一覧へ</a>　<a href="../">BAR禅トップへ</a></p>'
        open(os.path.join(cdir,a['slug']+'.html'),'w',encoding='utf-8').write(page(a['title']+'｜BAR禅 店主のコラム',a['description'],url,body,ld))
    lst=''.join(f'<a href="{x["slug"]}.html"><span class="t">{html.escape(x["title"])}</span><span class="d">{x["date"]}</span></a>' for x in arts)
    lbody=f'<p class="label">COLUMN</p><h1>BAR禅 店主のコラム</h1><p class="date">神戸・三宮の路地裏にある10席のバーから、季節のことやお酒のことを。</p><div class="list">{lst}</div>{SHOP}'
    lld={"@context":"https://schema.org","@type":"Blog","name":"BAR禅 店主のコラム","url":BASE+"column/","publisher":{"@id":BASE+"#bar"}}
    open(os.path.join(cdir,'index.html'),'w',encoding='utf-8').write(page('BAR禅 店主のコラム｜神戸・三宮のバー','神戸・三宮の路地裏にある10席のバー「BAR禅」店主によるコラム。季節の花、ウイスキーやカクテル、三宮の夜のこと。',BASE+'column/',lbody,lld))
    old=os.path.join(cdir,'articles.json')
    if os.path.exists(old): os.remove(old)
    newest=arts[0]['date'] if arts else datetime.date.today().isoformat()
    urls=[(BASE,newest),(BASE+'column/',newest)]+[(f"{BASE}column/{x['slug']}.html",x['date']) for x in arts]
    sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u,d in urls)+'</urlset>\n'
    open(os.path.join(site,'sitemap.xml'),'w',encoding='utf-8').write(sm)
if __name__=='__main__':
    # python build_column.py SITE [ARTICLE_JSON]  ARTICLE_JSON があれば原稿(.md)を作ってから全部作り直す
    site=sys.argv[1]
    if len(sys.argv)>2: write_md(site,json.load(open(sys.argv[2],encoding='utf-8')))
    build_all(site)
