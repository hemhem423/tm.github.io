from pathlib import Path
import re, json, html, shutil, hashlib
import experience as xp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
OUT.mkdir(exist_ok=True)
E = html.escape
BOOKS = {
 'common': {'name':'マーケティング実務', 'short':'実務', 'en':'WEB MARKETING', 'label':'Web制作と運用の基礎', 'desc':'目的を整理し、設計し、確かめる。企画から公開後の改善まで、Web制作に必要な判断を学びます。', 'number':'01', 'pages':46, 'version':'第3版', 'figure':'c_goal', 'groups':[(1,5,'企画と目的'),(6,14,'設計と公開'),(15,20,'計測と分析'),(21,29,'集客と改善'),(30,35,'実践と研修'),(36,36,'出典と更新')], 'quick':[('制作要件をまとめる',4),('ページを設計する',7),('公開前に確認する',14),('改善を提案する',31)]},
 'medical': {'name':'医療業界マーケティング', 'short':'医療', 'en':'HEALTHCARE', 'label':'患者の理解と受診を支える', 'desc':'診療対象、受診方法、費用とリスク。患者と家族が必要な情報を確かめられるサイトを設計します。', 'number':'02', 'pages':31, 'version':'第2版', 'figure':'m_journey', 'groups':[(1,5,'企画と受診行動'),(6,11,'計測と設計'),(12,19,'制作と公開'),(20,25,'分析と研修'),(26,26,'出典と更新')], 'quick':[('制作要件をまとめる',3),('ページを設計する',10),('医療広告を確認する',14),('公開前に確認する',19)]},
 'construction': {'name':'建設業界マーケティング', 'short':'建設', 'en':'CONSTRUCTION', 'label':'相談から、受注の先まで', 'desc':'発注者、工事条件、実績を整理する。相談の数に加え、現地調査・見積・受注につながる設計を学びます。', 'number':'03', 'pages':29, 'version':'第2版', 'figure':'b_roles', 'groups':[(1,5,'企画と発注者'),(6,12,'計測と設計'),(13,17,'制作と公開'),(18,23,'分析と研修'),(24,24,'出典と更新')], 'quick':[('制作要件をまとめる',3),('ページを設計する',10),('施工事例を整える',11),('公開前に確認する',17)]}
}
def url(k, n=None): return f'/handbooks/{k}/' + (f'{n:02d}/' if n else '')
def read_chapters(k):
    chapters=[]; intro=''
    for i,page in enumerate((ROOT/'content'/f'{k}.md').read_text().split('---PAGE---')):
        page=page.strip()
        m=re.match(r'^# (\d{2}) (.+)\n',page)
        if m: chapters.append({'num':int(m[1]),'title':m[2], 'md':page[m.end():].strip()})
        elif i==0: intro=page
        elif not page.startswith('# 目次') and chapters:
            chapters[-1]['md']+='\n\n'+re.sub(r'^# (.+)',r'## \1',page,count=1)
    return chapters,intro

ALL={}
REVISED_CHAPTERS = {'common': {1, 5, 11, 15, 21, 25, 26, 27, 33, 36}, 'construction': {1, 15, 24}}
for k,b in BOOKS.items():
    b['chapters'],b['intro']=read_chapters(k)
    b['count']=len(b['chapters']); b['refchapter']=b['chapters'][-1]['num']
    ALL[k]={c['num']:c for c in b['chapters']}

def inline(s,k):
    escaped=E(s).replace('\\n','<br>')
    escaped=re.sub(r'\[([MB]?\d+)\]',lambda m:f'<a class="citation" href="{url(k,BOOKS[k]["refchapter"])}#ref-{m[1]}" aria-label="出典 {m[1]}">[{m[1]}]</a>',escaped)
    return escaped

def render(md,k):
    lines=md.splitlines(); parts=[]; headings=[];i=0;h=0
    while i<len(lines):
        s=lines[i].strip()
        if not s:i+=1;continue
        if s.startswith('{{FIG:'):
            key,height,caption=s[6:-2].split(':',2)
            parts.append(f'<figure><a href="/assets/figures/{key}.svg" target="_blank" rel="noopener" aria-label="図を拡大：{E(caption,quote=True)}"><img src="/assets/figures/{key}.svg" alt="{E(caption,quote=True)}" loading="lazy"></a><figcaption>{E(caption)} <span>↗ 図を拡大</span></figcaption></figure>');i+=1;continue
        if s.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].strip().startswith('|'):
                ln=lines[i].strip();i+=1
                if re.match(r'^\|[\s:|\-]+\|$',ln):continue
                rows.append([x.strip() for x in ln.strip('|').split('|')])
            parts.append('<div class="table-wrap" role="region" tabindex="0" aria-label="表：横にスクロールできます"><table><thead><tr>'+''.join('<th scope="col">'+inline(x,k)+'</th>' for x in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+inline(x,k)+'</td>' for x in row)+'</tr>' for row in rows[1:])+'</tbody></table></div>');continue
        if s.startswith('## '):
            h+=1;title=s[3:];hid=f'section-{h}';headings.append((hid,title));parts.append(f'<h2 id="{hid}">{E(title)}</h2>');i+=1;continue
        if re.match(r'^\[[MB]?\d+\]',s):
            ref=re.match(r'^\[([MB]?\d+)\]',s)[1]
            parts.append(f'<h3 class="source-title" id="ref-{ref}">{E(s)}</h3>');i+=1;continue
        if s.startswith('https://'):
            parts.append(f'<p class="source-url"><a href="{E(s,quote=True)}" target="_blank" rel="noopener noreferrer">{E(s)} ↗</a></p>');i+=1;continue
        if s.startswith('- ') or re.match(r'^\d+\. ',s):
            ordered=not s.startswith('- '); tag='ol' if ordered else 'ul';items=[]
            while i<len(lines):
                ln=lines[i].strip(); match=re.match(r'^\d+\. (.*)',ln) if ordered else re.match(r'^- (.*)',ln)
                if not match:break
                items.append('<li>'+inline(match[1],k)+'</li>');i+=1
            parts.append(f'<{tag}>'+''.join(items)+f'</{tag}>');continue
        text=[s];i+=1
        while i<len(lines) and lines[i].strip() and not re.match(r'^(#|\||\{\{FIG:|- |\d+\. |https://|\[[MB]?\d+\])',lines[i].strip()):text.append(lines[i].strip());i+=1
        parts.append('<p>'+inline(' '.join(text),k)+'</p>')
    return '\n'.join(parts),headings

ICONS={'search':'<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/>','menu':'<path d="M4 6h16M4 12h16M4 18h16"/>','book':'<path d="M4 4h6a3 3 0 0 1 3 3v14a4 4 0 0 0-4-2H4zM13 7a3 3 0 0 1 3-3h5v15h-5a4 4 0 0 0-3 2"/>','arrow':'<path d="M4 12h15m-6-6 6 6-6 6"/>','download':'<path d="M12 3v12m-4-4 4 4 4-4M4 16v5h16v-5"/>'}
def icon(name):return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">{ICONS[name]}</svg>'
def header(current=''):
    return f'''<a class="skip" href="#main">本文へ移動</a><header class="site-header"><a class="brand" href="/" aria-label="TONDAMA Handbook ホーム"><span class="brand-mark">t<span>.</span></span><span>TONDAMA<span class="brand-sub">HANDBOOK</span></span></a><nav class="top-nav" aria-label="ハンドブック">{''.join(f'<a href="{url(k)}" '+('aria-current="page"' if k==current else '')+f'>{b["short"]}</a>' for k,b in BOOKS.items())}</nav><div class="header-actions"><button type="button" class="motion-toggle" aria-pressed="false" title="アニメーションを停止" data-motion-toggle>動き<span data-motion-label> オン</span></button><button class="search-trigger" type="button" aria-label="ハンドブック内を検索">{icon('search')}<span>キーワードで探す</span><kbd>/</kbd></button><button class="menu-toggle" type="button" aria-expanded="false" aria-controls="sidebar" aria-label="目次を開く">{icon('menu')}</button></div></header>'''
def sidebar(k,n=None):
    b=BOOKS[k]
    sections=''
    for start,end,title in b['groups']:
        chapters=[c for c in b['chapters'] if start<=c['num']<=end]
        sections+=f'<section class="nav-group"><h2>{title}</h2>'+''.join(f'<a href="{url(k,c["num"])}" data-progress-link="{k}:{c["num"]}" '+('aria-current="page"' if c['num']==n else '')+f'><span class="nav-num">{c["num"]:02d}</span><span>{E(c["title"])}</span><span class="nav-check" aria-hidden="true"></span></a>' for c in chapters)+'</section>'
    return f'<aside class="sidebar" id="sidebar" aria-label="章の目次"><a class="sidebar-back" href="/">← ハンドブック一覧</a><div class="sidebar-title"><span class="eyebrow">{b["en"]}</span><a href="{url(k)}">{b["name"]}<br>ハンドブック</a></div><div class="reading-progress"><div><span>読んだ章</span><span data-progress-count="{k}">0 / {b["count"]}</span></div><progress data-progress="{k}" max="{b["count"]}" value="0" aria-label="読んだ章の数"></progress></div><nav>{sections}</nav><p class="local-note">学習記録はこのブラウザに保存されます。</p></aside>'

def shell(title,body,k='',sidebar_html='',right='',chapter=None):
    content=f'<div class="doc-layout">{sidebar_html}<div class="doc-main">{body}</div>{right}</div>' if sidebar_html else body
    return f'''<!doctype html><html lang="ja"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><meta name="referrer" content="strict-origin-when-cross-origin"><title>{E(title)} | TONDAMA Handbook</title><meta name="description" content="Web制作と運用を学ぶ、実務・医療・建設のマーケティングハンドブック。企画から分析・改善まで。"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/style.css"><link rel="stylesheet" href="/assets/experience.css"><script src="/assets/app.js" defer></script><script src="/assets/experience.js" defer></script></head><body data-book="{k}" data-chapter="{chapter or ''}">{header(k)}<div class="reading-meter" aria-hidden="true"><i></i></div>{content}<dialog id="search-dialog" aria-labelledby="search-title"><div class="search-dialog-head"><h2 id="search-title">ハンドブックを検索</h2><button type="button" data-close-search aria-label="検索を閉じる">×</button></div><label class="search-input-wrap">{icon('search')}<input id="search-input" type="search" placeholder="例：フォーム、医療広告、施工事例" autocomplete="off" aria-label="検索キーワード"></label><div class="search-filters" role="group" aria-label="検索対象"><button data-filter="all" aria-pressed="true">すべて</button>{''.join(f'<button data-filter="{kk}" aria-pressed="false">{bb["short"]}</button>' for kk,bb in BOOKS.items())}</div><p id="search-count" role="status">キーワードを入力してください。</p><div id="search-results"></div></dialog><div class="toast" role="status" aria-live="polite"></div><div class="mobile-scrim" data-close-menu></div></body></html>'''

def downloads(k):
    revised = k in REVISED_CHAPTERS
    pdf_label = 'PDF'
    word_label = 'Word'
    note = '<p class="local-note">Web本文・PDF・Word・AI向けテキスト：2026年12月6日改訂。公式資料の基準日と追加出典の確認日は巻末へ掲載しています。</p>' if revised else ''
    links = f'<div class="download-links"><a href="/assets/downloads/{k}.pdf" download>{icon("download")}{pdf_label}</a><a href="/assets/downloads/{k}.docx" download>{word_label}</a><a href="/assets/downloads/{k}.md" download>AI向けテキスト</a></div>'+note
    drive_ids = {'common.pdf':'1AUNQmEGF4NQbFd6-GyEG29FvbwkdKp4r','common.docx':'1K6FUQurpPNk4VLdVCcn4XrZOtUeZ1XnV','construction.pdf':'1Ieh7OzoHvHQdrbTLqoRswN2HoDWYfVOU','construction.docx':'1b7n1Vlb_sClKLaZoNB9tqmYuxFoLJF8R','medical.pdf':'1aRSyYV6RCbt2KbToC9V0X1qPBK_X9HAR','medical.docx':'1A-r996Nni31EieixTXyuw0uSD-DXIFOw'}
    for ext in ('pdf','docx'):
        links = links.replace(f'/assets/downloads/{k}.{ext}', 'https://drive.google.com/uc?export=download&amp;id='+drive_ids[k+'.'+ext])
    return links

def chapter_list(k):
    b=BOOKS[k];out=''
    for start,end,title in b['groups']:
        cs=[c for c in b['chapters'] if start<=c['num']<=end]
        out+=f'<section class="chapter-group"><h2>{title}<span>{len(cs):02d}</span></h2><div>'+''.join(f'<a class="chapter-row" href="{url(k,c["num"])}" data-progress-link="{k}:{c["num"]}"><span class="chapter-num">{c["num"]:02d}</span><span>{E(c["title"])}</span><span class="nav-check"></span>{icon("arrow")}</a>' for c in cs)+'</div></section>'
    return out
def write(path,text):
    p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)

home=xp.home(BOOKS,icon,url)
write('index.html',shell('Web制作と運用を学ぶ',home))

search=[]
for k,b in BOOKS.items():
    overview=f'<main id="main" class="book-overview"><div class="breadcrumb"><a href="/">ホーム</a><span>/</span>{b["short"]}</div><div class="eyebrow">HANDBOOK {b["number"]} / {b["en"]}</div><h1>{b["name"]}<br>ハンドブック</h1><p class="lead">{b["desc"]}</p><div class="book-detail-meta"><span>{b["count"]}章</span><span>{b["version"]}</span><span>2026.11.29 確認</span></div><a class="primary-button" href="{url(k,1)}">最初の章を読む {icon("arrow")}</a>{downloads(k)}{xp.overview_cover(k,BOOKS,url)}<details class="book-preface"><summary>この冊子の目的・読み方</summary><div class="prose">{render(re.sub(r"^# [^\n]+\n", "", b["intro"]),k)[0]}</div></details><div class="section-label toc-label"><span class="eyebrow">CONTENTS</span><h2>目次</h2></div>{chapter_list(k)}<section class="notice"><h2>読むだけで終わらせないために</h2><p>担当案件を一つ選び、制作要件・ページ仕様・公開点検・改善提案を作ってみてください。分からない情報は、未確認事項として残します。</p></section></main>'
    write(f'handbooks/{k}/index.html',shell(b['name']+'ハンドブック',overview,k,sidebar(k)))
    full_md=[]
    for index,c in enumerate(b['chapters']):
        n=c['num']
        visual_md=c['md']
        if n==2 or (k=='medical' and n==14):
            visual_md=re.sub(r'\{\{FIG:(?:v_lifecycle|m_review):[^}]+\}\}', '', visual_md)
        body,headings=render(visual_md,k)
        module=xp.chapter_module(k,n)
        if module:
            position=body.find('<h2 ')
            body=body[:position]+module+body[position:] if position>=0 else body+module
        plain=re.sub(r'\{\{FIG:[^}]+\}\}','',c['md']);plain=re.sub(r'[#|]',' ',plain);plain=re.sub(r'\s+',' ',plain)
        aliases=[]
        if (k=='common' and n==4) or (k!='common' and n==3):aliases+=['要件定義','ヒアリングシート']
        if (k=='common' and n==14) or (k=='medical' and n==19) or (k=='construction' and n==17):aliases+=['公開チェックリスト','公開前チェック','リリースチェック']
        if (k=='common' and n==25) or (k=='medical' and n==17) or (k=='construction' and n==13):aliases+=['MEO','マップ対策','Googleマップ']
        search.append({'book':k,'bookName':b['short'],'num':n,'title':c['title'],'url':url(k,n),'text':plain+' '+ ' '.join(aliases)})
        full_md.append(f'# {n:02d} {c["title"]}\n\n'+c['md'])
        chapter_md=f'# {n:02d} {c["title"]}\n\n'+c['md']
        def fig_to_text(m):
            key,height,caption=m[1].split(':',2)
            svg=(ROOT/'assets/figures'/(key+'.svg')).read_text()
            labels=re.findall(r'<!-- (.*?) -->',svg)
            return f'図：{caption}\n図中のラベル：'+' / '.join(labels)
        chapter_md=re.sub(r'\{\{FIG:([^}]+)\}\}',fig_to_text,chapter_md)
        write(f'assets/text/{k}-{n:02d}.md',chapter_md)
        nav='<nav class="chapter-pagination" aria-label="前後の章">'
        if index>0:
            prev=b['chapters'][index-1];nav+=f'<a href="{url(k,prev["num"])}"><small>← 前の章</small><span>{prev["num"]:02d} {E(prev["title"])}</span></a>'
        else:nav+=f'<a href="{url(k)}"><small>← ハンドブック</small><span>目次へ戻る</span></a>'
        if index+1<len(b['chapters']):
            nex=b['chapters'][index+1];nav+=f'<a href="{url(k,nex["num"])}"><small>次の章 →</small><span>{nex["num"]:02d} {E(nex["title"])}</span></a>'
        else:nav+=f'<a href="{url(k)}"><small>ハンドブック →</small><span>目次へ戻る</span></a>'
        nav+='</nav>'
        est=max(2,round(len(plain)/500))
        article=f'<main id="main" class="chapter-main"><div class="breadcrumb"><a href="/">ホーム</a><span>/</span><a href="{url(k)}">{b["short"]}</a><span>/</span>第{n:02d}章</div><div class="chapter-heading"><div class="eyebrow">CHAPTER {n:02d} <span> / {b["count"]:02d}</span></div><h1>{E(c["title"])}</h1><div class="chapter-meta"><span>約{est}分で読む</span><span>確認日 2026.11.29</span></div></div><div class="article-actions"><button type="button" data-copy-chapter="/assets/text/{k}-{n:02d}.md">本文をコピー</button><button type="button" data-copy-link>リンクをコピー</button><button type="button" data-bookmark="{k}:{n}" aria-pressed="false">あとで読む</button></div>{xp.chapter_brief(k,c,headings)}<article class="prose">{body}</article><div class="read-completion"><label><input type="checkbox" data-read="{k}:{n}"><span>この章を読んだ</span></label><span>自分の言葉で説明できるか、確かめてみましょう。</span></div>{nav}<p class="chapter-footnote">仕様・制度は実案件で再確認してください。数値例は架空のデータです。</p></main>'
        right='<aside class="on-this-page" aria-label="このページの目次"><span>このページの内容</span><nav>'+''.join(f'<a href="#{hid}">{E(t)}</a>' for hid,t in headings)+'</nav><a class="back-top" href="#main">↑ ページ上部へ</a><a class="ai-aside" href="/ai/">AIと制作する<br><small>本文の活用方法 →</small></a></aside>'
        if n in REVISED_CHAPTERS.get(k, set()):
            article = article.replace('<span>確認日 2026.11.29</span>', '<span>公式資料の基準日 2026.11.29</span><span>本文改訂 2026.12.06</span>', 1)
        write(f'handbooks/{k}/{n:02d}/index.html',shell(f'{n:02d} {c["title"]}',article,k,sidebar(k,n),right,n))
    md=f'# {b["name"]}ハンドブック\n\n確認日：2026-11-29 / {b["version"]}\n\n'+b['intro']+'\n\n'+'\n\n'.join(full_md)
    md=re.sub(r'\{\{FIG:([^}]+)\}\}',fig_to_text,md)
    write(f'assets/downloads/{k}.md',md)

prompt='''添付のハンドブックを、この案件の制作・レビュー基準として参照してください。

【案件情報】
・事業／サービス：
・対象者と対応条件：
・サイトの目的と成果の定義：
・確認済みの強み・実績と、その根拠：
・デザインの参考と表現方針：
・予算、期限、技術・運用の制約：

【進め方】
1. 今回の制作に関係する基準と、不足する案件情報を整理する。
2. サイトマップ、ページ構成、原稿、導線、計測の順に提案する。
3. 各提案に、対象者のどの疑問を解消するかを添える。
4. 未確認の実績・資格・価格・治療効果などを推測で補わない。
5. 制作後、問題箇所／理由／実際に参照した章・項目／修正案／優先度を示す。
6. 実画面・動作を確認していない項目は、未確認と明記する。
7. 仕様・制度の現在の適用は公式資料で確認し、判断できない事項を残す。
'''
write('assets/downloads/production-prompt.txt',prompt)
ai='<main id="main" class="standalone"><a class="breadcrumb" href="/">← ホーム</a><span class="eyebrow">WORK WITH AI</span><h1>学んだ基準を、<br>AIとの制作にも。</h1><p class="lead">案件情報とハンドブックを組み合わせて、構成・原稿・レビューの判断をそろえます。</p><section class="prose"><h2>使うときの3ステップ</h2><ol><li>担当する業界のハンドブックをダウンロードする。</li><li>案件の目的・対象者・確認済みの事実・制約を入力する。</li><li>提案理由と参照箇所を確認し、実画面と実際の動作で確かめる。</li></ol><p>AIがURLの内容を読めない場合は、AI向けテキストを添付するか、該当章の「本文をコピー」を使って渡してください。ログインが必要なページは、URLだけで参照できるとは限りません。</p></section><div class="ai-downloads">'+''.join(f'<section><h2>{b["name"]}</h2>{downloads(k)}</section>' for k,b in BOOKS.items())+'</div><section class="prompt-box"><div><h2>制作依頼の入力ひな形</h2><button type="button" data-copy-chapter="/assets/downloads/production-prompt.txt">ひな形をコピー</button></div><pre>'+E(prompt)+'</pre></section><section class="notice"><h2>最後に確認すること</h2><p>ハンドブックの参照だけで、事実確認・医学的判断・掲載判断・動作検証が完了するわけではありません。個人の診療記録、顧客の連絡先など、入力してよいと確認できていない情報は渡さず、必要な範囲の情報で検討します。</p></section></main>'
write('ai/index.html',shell('AIと制作する',ai))
about='<main id="main" class="standalone"><a class="breadcrumb" href="/">← ホーム</a><span class="eyebrow">ABOUT</span><h1>このサイトについて</h1><div class="prose"><p>Web制作と運用を学ぶ人が、企画から公開・分析・改善までの判断を確かめるためのハンドブックです。新しく入社する人の学習と、担当者の日々の実務に使えます。</p><h2>利用と公開範囲</h2><p>URLを共有して閲覧するサイトです。検索への掲載を避ける設定をしていますが、ログインによる閲覧制限はありません。URLを受け取った人も閲覧できます。</p><h2>学習記録について</h2><p>「読んだ章」と「あとで読む」は、このブラウザ内に保存します。端末・ブラウザ間の同期や、管理者による進捗集計はありません。ブラウザのデータを消すと記録も消えます。</p><button type="button" data-reset-progress>このブラウザの学習記録をリセット</button><h2>資料の前提</h2><p>数値・期間・画面・構成は説明用の例を含みます。成果や法的適合性を保証するものではありません。公式資料の参照先と確認日は、各ハンドブックの出典の章に記載しています。</p><h2>配布用の資料</h2><p>PDFは配布と保存、Wordは社内での追記、AI向けテキストは本文を参照させる用途に使えます。</p></div></main>'
write('about/index.html',shell('このサイトについて',about))
updates='<main id="main" class="standalone"><a class="breadcrumb" href="/">← ホーム</a><span class="eyebrow">UPDATES</span><h1>更新履歴</h1><div class="update-entry"><time>2026.11.29</time><div><h2>ハンドブックのWeb版を公開</h2><p>実務・医療・建設の3冊を章ごとに整理。キーワード検索、図解、学習記録、AI向けコピー、資料のダウンロードを追加しました。</p><p>原資料：実務 第3版 / 医療 第2版 / 建設 第2版。公式資料の確認日：2026年11月29日。</p></div></div></main>'
updates=updates.replace('<div class="update-entry">','<div class="update-entry"><time>2026.12.06</time><div><h2>図で学び、操作して確かめる画面へ</h2><p>図版付きの入口、章の見取り図、数値シミュレーション、画面の役割図、理解度チェックを追加。文字サイズ、検索語、学習再開、動きの停止に対応しました。本文の公式資料確認日と配布用PDF・Wordの版は従来のままです。</p></div></div><div class="update-entry">',1)
revision_links = ''.join(f'<li><a href="{url(k,n)}">{BOOKS[k]["short"]} {n:02d}章：{E(ALL[k][n]["title"])}</a></li>' for k, numbers in REVISED_CHAPTERS.items() for n in sorted(numbers) if n != BOOKS[k]['refchapter'])
revision_entry = '<div class="update-entry"><time>2026.12.06</time><div><h2>実務・建設の本文を分かりやすく改訂</h2><p>GA4の参照元と確認画面を表で整理し、UTM・広告の営業成果連携・訪問販売の確認事項を具体化しました。主語と対象を補い、実務編には法人向け研修・店舗・ECの例を追加しています。</p><p>改訂箇所へ移動できます。</p><ul>'+revision_links+'</ul><p>章ごとの本文コピー・検索・AI向けテキストを更新し、PDF・Wordにも同じ改訂を反映しました。Word・PDFの目次ページ番号も更新しています。追加した公式資料の確認日は12月6日です。</p></div></div>'
updates=updates.replace('<div class="update-entry">',revision_entry+'<div class="update-entry">',1)
write('updates/index.html',shell('更新履歴',updates))
write('404.html',shell('ページが見つかりません','<main id="main" class="standalone"><span class="eyebrow">404</span><h1>ページが見つかりません。</h1><p>目次や検索から、必要な項目を探してください。</p><a class="primary-button" href="/">ハンドブック一覧へ →</a></main>'))
write('assets/search.json',json.dumps(search,ensure_ascii=False))
write('assets/books.json',json.dumps({k:{'count':b['count'],'name':b['name'],'chapters':[{'num':c['num'],'title':c['title'],'url':url(k,c['num'])} for c in b['chapters']]} for k,b in BOOKS.items()},ensure_ascii=False))
write('robots.txt','User-agent: *\nAllow: /\n# Indexing is controlled by noindex in HTML and HTTP headers.\n')
write('assets/favicon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="15" fill="#233e35"/><text x="19" y="47" font-family="Georgia,serif" font-size="52" font-weight="bold" fill="#fffdf8">t</text><circle cx="48" cy="46" r="4" fill="#dd9b55"/></svg>')
for d in ['figures','downloads']:
    if (ROOT/'assets'/d).exists():
        shutil.copytree(ROOT/'assets'/d,OUT/'assets'/d,dirs_exist_ok=True)
write('_headers','/*\n  X-Robots-Tag: noindex, nofollow, noarchive\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
shutil.copytree(ROOT/'assets'/'illustrations',OUT/'assets'/'illustrations',dirs_exist_ok=True)
for f in ['style.css','app.js','experience.css','experience.js']:shutil.copy2(ROOT/'assets'/f,OUT/'assets'/f)
print(json.dumps({'html':len(list(OUT.rglob('*.html'))),'chapters':len(search),'books':{k:b['count'] for k,b in BOOKS.items()}},ensure_ascii=False))
