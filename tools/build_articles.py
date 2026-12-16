"""
把 content/articles/*.md 轉成文章網頁。

用法（在專案資料夾執行）：
    python tools/build_articles.py

會產生：
    articles/<slug>.html   每篇文章的網頁
    articles.html          文章列表頁
    data/articles.json     首頁「最新文章」用的清單

Markdown 支援：## 小標、### 小小標、段落、- 清單、1. 編號清單、| 表格 |、> 提示框、**粗體**、`代碼`。
每篇文章最上面是 --- 包起來的設定（title、slug、category、date、order、summary、cards …）。
"""
import html, json, re, pathlib, yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'content' / 'articles'
OUT = ROOT / 'articles'
IG_URL = 'https://www.instagram.com/shiuan20241117/'

def inline(t):
    t = html.escape(t, quote=False)
    t = t.replace('&lt;br&gt;', '<br>')
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'`(.+?)`', r'<code>\1</code>', t)
    return t

def md(text):
    lines = text.strip('\n').split('\n'); out = []; i = 0; sec = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip(): i += 1; continue
        if ln.startswith('```'):
            buf = []; i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                buf.append(html.escape(lines[i])); i += 1
            i += 1; out.append('<pre>' + '\n'.join(buf) + '</pre>')
        elif m := re.match(r'^!\[(.*?)\]\((.+?)\)$', ln):
            out.append(f'<figure><img src="../{m.group(2)}" alt="{html.escape(m.group(1))}" loading="lazy"><figcaption>{inline(m.group(1))}</figcaption></figure>'); i += 1
        elif ln.startswith('### '):
            out.append(f'<h3>{inline(ln[4:])}</h3>'); i += 1
        elif ln.startswith('## '):
            sec += 1
            out.append(f'<h2><span class="no">{sec:02d}</span>{inline(ln[3:])}</h2>'); i += 1
        elif ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c): rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            out.append('<div class="ar-table"><table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in body) + '</tbody></table></div>')
        elif ln.startswith('> '):
            buf = []
            while i < len(lines) and lines[i].startswith('>'):
                buf.append(inline(lines[i][1:].strip())); i += 1
            out.append('<blockquote>' + '<br>'.join(buf) + '</blockquote>')
        elif re.match(r'^(- |\d+\. )', ln):
            tag = 'ol' if re.match(r'^\d+\. ', ln) else 'ul'; items = []
            while i < len(lines) and (re.match(r'^(- |\d+\. )', lines[i]) or lines[i].startswith('   ')):
                if lines[i].startswith('   '): items[-1] += '<br>' + inline(lines[i].strip())
                else: items.append(inline(re.sub(r'^(- |\d+\. )', '', lines[i])))
                i += 1
            out.append(f'<{tag}>' + ''.join(f'<li>{x}</li>' for x in items) + f'</{tag}>')
        else:
            buf = []
            while i < len(lines) and lines[i].strip() and not re.match(r'^(#{2,3} |\||> |- |\d+\. |```|!\[)', lines[i]):
                buf.append(inline(lines[i].strip())); i += 1
            out.append('<p>' + '<br>'.join(buf) + '</p>')
    return '\n'.join(out)

HEAD = '''<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}｜Shiuan Handmade</title>
<link rel="icon" type="image/png" href="{p}images/brand/favicon.png">
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500&family=Noto+Sans+TC:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}css/site.css?v=75">
<link rel="stylesheet" href="{p}css/article.css">
</head>
<body>
<header class="topnav solid" id="topnav">
  <a class="tn-logo" href="{p}index.html" aria-label="Shiuan Handmade 首頁"><img class="lg-light" src="{p}images/brand/mark-light.png" alt=""><img class="lg-dark" src="{p}images/brand/mark-dark.png" alt="">Shiuan Handmade</a>
  <nav class="tn-links" aria-label="主選單">
    <a href="{p}works.html">作品</a><a href="{p}index.html#custom">客製訂製</a>
    <a href="{p}articles.html" class="on">編織知識</a><a href="{p}index.html#courses">課程</a><a href="{p}index.html#faq">FAQ</a>
  </nav>
  <a class="tn-cta" href="{p}index.html#contact">客製諮詢</a>
  <button class="tn-burger" id="tnBurger" aria-label="開啟選單" aria-expanded="false"><span></span><span></span></button>
  <div class="tn-drop">
    <a href="{p}index.html">首頁<span>00</span></a><a href="{p}index.html#custom">客製訂製<span>01</span></a><a href="{p}works.html">作品<span>02</span></a>
    <a href="{p}articles.html">編織知識<span>03</span></a><a href="{p}index.html#courses">課程<span>04</span></a><a href="{p}index.html#faq">FAQ<span>05</span></a>
    <a class="tn-cta" href="{p}index.html#contact">客製諮詢</a>
  </div>
</header>
'''

FOOT = '''<footer>
  <div class="wrap">
    <div class="top">
      <div class="news"><img src="{p}images/brand/badge-color.png" alt="Shiuan Handmade" style="width:130px;margin-bottom:26px"><h3>來織點什麼吧。</h3></div>
      <div><h4>選單</h4><ul><li><a href="{p}index.html">首頁</a></li><li><a href="{p}index.html#custom">客製訂製</a></li><li><a href="{p}works.html">作品</a></li><li><a href="{p}articles.html">編織知識</a></li><li><a href="{p}index.html#courses">課程</a></li></ul></div>
      <div><h4>聯絡</h4><ul><li><a href="mailto:sharon1062001@gmail.com">sharon1062001@gmail.com</a></li><li><a href="https://www.instagram.com/shiuan20241117/" target="_blank" rel="noopener">Instagram ↗</a></li><li><a href="https://www.threads.com/@shiuan20241117" target="_blank" rel="noopener">Threads ↗</a></li></ul></div>
    </div>
    <div class="giant">Shiuan Handmade</div>
    <div class="bottom"><span>© 2026 Shiuan Handmade · Made with Warmth</span><span>隱私權政策 · 退換貨說明</span></div>
  </div>
</footer>
<script>
(function(){
  const nav=document.getElementById('topnav');let last=scrollY;
  addEventListener('scroll',()=>{const y=scrollY,dy=y-last;if(Math.abs(dy)<5)return;
    nav.classList.toggle('hide',dy>0&&y>120&&!nav.classList.contains('open'));last=y},{passive:true});
  const b=document.getElementById('tnBurger');b.onclick=()=>{const o=nav.classList.toggle('open');b.setAttribute('aria-expanded',o)};
})();
</script>
</body>
</html>
'''

def load():
    arts = []
    for f in sorted(SRC.glob('*.md')):
        raw = f.read_text(encoding='utf-8')
        _, fm, body = raw.split('---', 2)
        a = yaml.safe_load(fm) or {}; a['body'] = body
        if a.get('draft'): continue                                   # 草稿不發布
        a['date'] = str(a.get('date') or '')
        a['slug'] = a.get('slug') or re.sub(r'^(\d{4}-\d{2}-\d{2}-|\d+-)', '', f.stem)    # 編輯後台新增的文章沒填 slug 時，用檔名
        a['category'] = a.get('category') or ''
        a['summary'] = a.get('summary') or ''
        # cards 可以是圖卡資料夾（裡面的 card-*.jpg），也可以是一張張上傳的圖片清單
        c = a.get('cards')
        if isinstance(c, list): a['cards'] = [p.lstrip('/') for p in c if p]
        elif c: a['cards'] = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / c).glob('card-*.jpg'))
        else: a['cards'] = []
        a['read'] = a.get('read') or max(1, round(len(re.sub(r'\s', '', body)) / 400))   # 沒填閱讀時間就用字數估算
        a['cover'] = (a.get('cover') or (a['cards'][0] if a['cards'] else '')).lstrip('/')
        arts.append(a)
    # 先照 order，沒填 order 的排在後面，再照日期
    return sorted(arts, key=lambda a: (a.get('order') if isinstance(a.get('order'), (int, float)) else 9999, a['date']))

CARDS = '''<section class="ar-cards">
  <h2>原 IG 圖卡</h2><p>這篇文章整理自 Instagram 的圖卡，點圖片可以看大圖，也可以存起來對照。</p>
  <div class="ar-strip">{cards}</div>
</section>'''

def build():
    arts = load(); OUT.mkdir(exist_ok=True)
    for k, a in enumerate(arts):
        p = '../'; prev = arts[k-1] if k > 0 else None; nxt = arts[k+1] if k+1 < len(arts) else None
        cards = ''.join(f'<a href="{p}{c}" target="_blank" rel="noopener"><img src="{p}{c}" alt="{html.escape(a["title"])} 圖卡 {i+1}" loading="lazy"></a>' for i, c in enumerate(a['cards']))
        nav = (f'<a class="ar-nav" href="{prev["slug"]}.html"><small>← 上一篇</small><b>{html.escape(prev["title"])}</b></a>' if prev else '<span></span>') \
            + (f'<a class="ar-nav nx" href="{nxt["slug"]}.html"><small>下一篇 →</small><b>{html.escape(nxt["title"])}</b></a>' if nxt else '<span></span>')
        page = HEAD.format(title=html.escape(a['title']), desc=html.escape(a['summary']), p=p) + f'''
<section class="ar-head">
  <div class="wrap">
    <div>
      <a class="ar-back" href="{p}articles.html">← 所有文章</a>
      <div class="ar-meta"><span class="cat">{html.escape(a['category'])}</span><span>{a['date']}</span><span>閱讀約 {a['read']} 分鐘</span></div>
      <h1 class="h-xl">{html.escape(a['title'])}</h1>
      <p class="ar-lead">{inline(a['summary'])}</p>
    </div>
    {f'<div class="ar-cover"><img src="{p}{a["cover"]}" alt="{html.escape(a["title"])}"></div>' if a['cover'] else ''}
  </div>
</section>
<article class="ar-body">
{md(a['body'])}
</article>
{CARDS.format(cards=cards) if cards else ''}
<div class="ar-foot">
  {nav}
  <div class="ar-ig"><div><h3>想看更多小知識？</h3><p>新的圖卡會先發在 Instagram，歡迎追蹤、留言告訴我想看的主題。</p></div><a class="btn light" href="{IG_URL}">追蹤 Instagram<i>↗</i></a></div>
</div>
''' + FOOT.replace('{p}', p)
        (OUT / f"{a['slug']}.html").write_text(page, encoding='utf-8')

    cards = ''.join(f'''<a class="al-card rv in" href="articles/{a['slug']}.html"><div class="ph"><img src="{a['cover']}" alt="{html.escape(a['title'])}" loading="lazy"></div>
      <small>{html.escape(a['category'])} · 閱讀約 {a['read']} 分鐘</small><h3>{html.escape(a['title'])}</h3><p>{inline(a['summary'])}</p></a>''' for a in arts)
    lst = HEAD.format(title='編織知識', desc='Shiuan Handmade 的鉤針小知識：術語對照、縮寫、織圖與選線。', p='') + f'''
<section class="ar-head" style="padding-bottom:30px">
  <div class="wrap" style="display:block">
    <p class="eyebrow">編織知識 · Crochet Notes</p>
    <h1 class="h-xl" style="margin-top:18px">鉤針小知識。</h1>
    <p class="ar-lead">把看圖解、選線時常遇到的問題，整理成一篇篇好查的筆記。</p>
  </div>
</section>
<main class="wrap"><div class="al-grid">{cards}</div></main>
''' + FOOT.replace('{p}', '')
    (ROOT / 'articles.html').write_text(lst, encoding='utf-8')

    data = [{k: a[k] for k in ('slug', 'title', 'category', 'summary', 'read', 'date', 'cover')} | {'url': f"articles/{a['slug']}.html"} for a in arts]
    (ROOT / 'data' / 'articles.json').write_text(json.dumps({'articles': data}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'built {len(arts)} articles')

if __name__ == '__main__':
    build()
