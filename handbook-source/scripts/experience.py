"""Visual learning layer. Examples here are fictional, not live client data."""
from html import escape as E
import json

BOOK_INFO = {
 'common': ('Web制作と運用', 'MARKETING', '目的を決めて、つくり、確かめる。', '#2854dc'),
 'medical': ('医療マーケティング', 'HEALTHCARE', '患者の理解から、受診の先まで。', '#087c7c'),
 'construction': ('建設マーケティング', 'CONSTRUCTION', '発注者の判断を、受注につなげる。', '#ae572c'),
}

def overview_art(k):
    if k == 'common':
        shapes='<rect x="65" y="44" width="222" height="144" rx="9" fill="white" stroke="#2854dc" stroke-width="3"/><path d="M81 171h190M94 154V119m43 35V97m44 57V76m43 78V57" stroke="#2854dc" stroke-width="20"/><path d="m259 139 26 28-19 2-7 20-14-46z" fill="#ed8c54"/><path d="M44 197h264l-18 15H62z" fill="#2854dc"/>'
    elif k == 'medical':
        shapes='<path d="M80 206V112a96 96 0 0 1 192 0v94" fill="#fff" stroke="#087c7c" stroke-width="3"/><rect x="151" y="49" width="45" height="19" rx="3" fill="#087c7c"/><rect x="164" y="36" width="19" height="45" rx="3" fill="#087c7c"/><rect x="107" y="119" width="135" height="16" fill="#9cc9bf"/><rect x="141" y="135" width="67" height="71" fill="#d0e6df"/><path d="M174 137v65" stroke="#087c7c" stroke-width="2"/><circle cx="280" cy="164" r="28" fill="#e6ad7c"/><path d="m268 165 8 8 16-19" fill="none" stroke="#fff" stroke-width="4"/>'
    else:
        shapes='<rect x="75" y="100" width="185" height="109" fill="#f2c883"/><path d="M67 99h202l-37-28H105z" fill="#ae572c"/><path d="M101 123h23v28h-23zm54 0h23v28h-23zm54 0h23v28h-23zm-108 48h23v28h-23zm54 0h23v28h-23zm54 0h23v28h-23z" fill="#fff8e9"/><path d="M290 209V32L183 65h147M290 33l40 32M290 33l-107 32m19 0v30" fill="none" stroke="#ae572c" stroke-width="5"/><path d="M184 96h36" stroke="#2854dc" stroke-width="7"/>'
    return f'<svg class="course-art" viewBox="0 0 352 240" fill="none" aria-hidden="true"><circle cx="176" cy="126" r="101" fill="currentColor" opacity=".06"/>{shapes}<path d="M37 211h280" stroke="currentColor" opacity=".25"/></svg>'

def home(books,icon,url):
    cards=''
    for k,b in books.items():
        name,en,line,color=BOOK_INFO[k]
        cards+=f'''<article class="course-card {k}" data-reveal><a class="course-link" href="{url(k)}"><div class="course-top"><span>HANDBOOK {b['number']}</span><span class="round-arrow">↗</span></div>{overview_art(k)}<div class="course-copy"><span class="eyebrow">{en}</span><h3>{name}</h3><p>{line}</p><div class="course-bottom"><span>{b['count']}章 · 図解と実務例</span><span>目次を見る →</span></div></div></a><div class="course-progress" data-book-summary="{k}">ここから学び始める</div></article>'''
    return '''<main id="main" class="home learning-home"><section class="learning-hero"><div class="hero-title"><span class="eyebrow"><i></i> TONDAMA LEARNING LIBRARY</span><h1>わかる、が増える。<br><span>つくる、が変わる。</span></h1><p>Web制作とマーケティングを、図でつかむ。<br>手を動かして、次の仕事に活かす。</p><div class="hero-ctas"><a class="primary-button" href="#handbooks">ハンドブックを選ぶ <span>↗</span></a><a class="secondary-link" href="#try-learning">まずは図解で体験 →</a></div><div class="hero-tags"><span>01 実務</span><span>02 医療</span><span>03 建設</span></div></div><div class="hero-collage"><img src="/assets/illustrations/handbook-cover.png" width="1536" height="1024" alt="Web分析のパソコン、医療施設、建設模型の紙のイラスト" fetchpriority="high"><div class="floating-note note-a"><span class="mini-dot"></span>知識を、使える判断へ。</div><div class="floating-note note-b"><b>86</b><span>の章から<br>必要な学びを。</span></div><span class="collage-caption">AN ILLUSTRATION OF YOUR NEXT STEP</span></div></section><div class="library-strip"><span>読むだけで終わらない、実務のための学習室。</span><div><span>図でつかむ</span><i>／</i><span>動かして試す</span><i>／</i><span>仕事で使う</span></div></div><section class="resume-shelf" hidden data-resume-shelf><div><span class="eyebrow">YOUR LEARNING</span><h2>前回の続きから。</h2></div><div data-resume-content></div><details class="saved-shelf"><summary>あとで読む <span data-saved-count>0</span>章</summary><div data-saved-list></div></details></section><section class="course-section" id="handbooks"><div class="section-heading"><div><span class="eyebrow">CHOOSE YOUR HANDBOOK</span><h2>今日、どこから学ぼう。</h2></div><p>初めてでも、読み返すときも。<br>それぞれ一冊で学べます。</p></div><div class="course-grid">'''+cards+'''</div></section><section class="learning-lab" id="try-learning" data-reveal><div class="lab-intro"><span class="eyebrow">A LITTLE LEARNING</span><h2>「アクセスが増えた」<br>その先も、見てみよう。</h2><p>訪問者が増えても、相談が増えるとは限りません。<br>数値を動かすと、成果とのつながりが見えてきます。</p><a href="/handbooks/common/05/">指標の設計を学ぶ →</a></div>'''+funnel('common')+'''</section><section class="task-section" id="tasks"><div class="section-heading"><div><span class="eyebrow">FIND BY YOUR TASK</span><h2>いまの仕事から、ひらく。</h2></div></div><div class="task-tabs" role="group" aria-label="業務の対象を選ぶ"><button type="button" data-task-book="common" aria-pressed="true">実務</button><button type="button" data-task-book="medical" aria-pressed="false">医療</button><button type="button" data-task-book="construction" aria-pressed="false">建設</button></div>'''+''.join('<div class="task-links" data-task-panel="'+k+'"'+(' hidden' if k!='common' else '')+'>'+''.join(f'<a href="{url(k,n)}"><span class="task-number">0{i+1}</span><span>{E(label)}</span><span>↗</span></a>' for i,(label,n) in enumerate(b['quick']))+'</div>' for k,b in books.items())+'''</section><section class="learning-path" data-reveal><span class="eyebrow">MAKE IT YOUR OWN</span><h2>小さく学んで、<br>ひとつ、つくってみる。</h2><div class="path-cards"><div><span>01 / UNDERSTAND</span><h3>図で、全体をつかむ。</h3><p>まずは関係を見渡してから本文へ。どこを学んでいるかが分かります。</p></div><div><span>02 / TRY</span><h3>自分で、確かめる。</h3><p>数値のシミュレーションや理解度チェックで、考え方を試します。</p></div><div><span>03 / CREATE</span><h3>案件で、使ってみる。</h3><p>実務例とチェック項目を使い、要件・構成・改善提案へつなげます。</p></div></div><a class="ai-link" href="/ai/">AIとの制作にも、この判断基準を。 <span>活用方法を見る ↗</span></a></section><footer class="site-footer"><a class="brand footer-brand" href="/">TONDAMA <span>HANDBOOK</span></a><p>公式資料の基準日：2026年11月29日。画面・学習機能の更新と実務・建設の本文改訂：2026年12月6日。追加出典の確認日は各巻末へ掲載。</p><div><a href="/updates/">更新履歴</a><a href="/ai/">AIでの活用</a><a href="/about/">このサイトについて</a></div></footer></main>'''

def funnel(k):
    terms={'common':('訪問セッション','問い合わせセッション','有効問い合わせ','有効率'), 'medical':('予約件数','来院数','診療対象に合う来院','対象一致率'), 'construction':('有効相談','見積件数','受注件数','受注率')}
    a,b,c,rate=terms[k]
    maximum,initial,step=(10000,2000,100) if k=='common' else (200,100,10)
    p,q=(2,80) if k=='common' else ((80,90) if k=='medical' else (50,25))
    return f'''<section class="interactive-widget funnel-widget" data-funnel data-kind="{k}" aria-label="成果のつながりを試す"><div class="widget-label"><span>動かして理解する</span><small>架空の数値例</small></div><div class="funnel-chart"><div class="funnel-level level-1"><span>{a}</span><strong data-funnel-value="0">{initial:,}</strong></div><div class="funnel-connector">↓ <span data-funnel-pct="0">{p}%</span></div><div class="funnel-level level-2"><span>{b}</span><strong data-funnel-value="1">{round(initial*p/100):,}</strong></div><div class="funnel-connector">↓ <span data-funnel-pct="1">{q}%</span></div><div class="funnel-level level-3"><span>{c}</span><strong data-funnel-value="2">{round(initial*p*q/10000):,}</strong></div></div><div class="funnel-controls"><label>{a}<output>{initial:,}</output><input type="range" min="{100 if k=='common' else 10}" max="{maximum}" step="{step}" value="{initial}" data-funnel-input="0"></label><label>{'問い合わせ率' if k=='common' else ('来院率' if k=='medical' else '見積化率')}<output>{p}%</output><input type="range" min="{0.5 if k=='common' else 5}" max="{10 if k=='common' else 100}" step="{0.5 if k=='common' else 5}" value="{p}" data-funnel-input="1"></label><label>{rate}<output>{q}%</output><input type="range" min="5" max="100" step="5" value="{q}" data-funnel-input="2"></label></div><p class="widget-note">関係を理解するための計算例です。{'問い合わせと有効件数は、各セッションで1件の受付があると仮定しています。' if k=='common' else '同じ発生月の集団を、十分な期間追う前提です。'}小数点以下は四捨五入しています。予測値ではありません。</p><noscript><p>図の初期値をご覧ください。数値の操作にはJavaScriptを使用します。</p></noscript></section>'''

def stepper(k):
    steps=[('目的をそろえる','誰の、どの行動を増やすか。対象・成果・制約と担当者を決めます。','制作要件と確認事項'),('情報を設計する','訪問者の疑問をページと導線に落とし込み、素材と根拠を集めます。','ページ仕様と画面案'),('公開を確かめる','実画面・送信・計測・検索設定を確認してから、公開を判断します。','公開点検表とテスト記録'),('運用で見直す','Webの数字と受付後の結果を照合し、次の変更と判定方法を決めます。','改善管理票と月次報告')]
    buttons=''.join(f'<button type="button" data-step="{i}" aria-pressed="{"true" if i==0 else "false"}" aria-controls="stage-{k}-{i}"><span>0{i+1}</span><b>{t}</b></button>' for i,(t,d,o) in enumerate(steps))
    panels=''.join(f'<div id="stage-{k}-{i}" data-step-panel="{i}"'+(' hidden' if i else '')+f'><span class="eyebrow">STEP 0{i+1}</span><h3>{t}</h3><p>{d}</p><div class="deliverable"><span>残すもの</span><strong>{o}</strong></div></div>' for i,(t,d,o) in enumerate(steps))
    return f'<section class="interactive-widget process-widget" data-stepper><div class="widget-label"><span>制作から運用の見取り図</span><small>各段階を選んで確認</small></div><div class="process-buttons" role="group" aria-label="制作段階">{buttons}</div><div class="process-content">{panels}</div></section>'

def wireframe(k):
    data={
      'common':[('誰に、何を提供するか','冒頭で対象者と提供内容を示す。見る人が自分に関係があるか判断する場所。'),('判断材料と条件','実績、費用の前提、対象外の条件。根拠が確認できる情報を置く。'),('次の行動','相談後に起こることを説明し、文言と移動先をそろえる。')],
      'medical':[('対象となる診療と受診方法','診療対象、診療時間、アクセスと予約方法。受診前の疑問に答える。'),('費用・内容・確認が必要な情報','治療内容、費用と条件、リスク等の説明。原稿と掲載条件は責任者と確認する。'),('受診前の確認と予約','持ち物、受付の流れ、予約後の連絡。予約操作と予約確定を分ける。')],
      'construction':[('発注者と対応工事','どの建物・工事・地域に対応するか。相談してよい案件か判断する場所。'),('同じ条件の施工事例','工事前の状況、施工条件、工程と確認できた結果を示す。'),('現地調査までの案内','見積の前提、必要な情報、相談後の流れを伝える。')],
    }[k]
    choices=''.join(f'<button type="button" data-hotspot="{i}" aria-pressed="{"true" if i==0 else "false"}" aria-controls="wire-{k}-{i}"><span>0{i+1}</span><strong>{t}</strong><i class="wire-line"></i><i class="wire-line short"></i>'+('<span class="wire-cta">相談・予約の案内 →</span>' if i==2 else '')+'</button>' for i,(t,d) in enumerate(data))
    panels=''.join(f'<div id="wire-{k}-{i}" data-hotspot-panel="{i}"'+(' hidden' if i else '')+f'><span class="eyebrow">POINT 0{i+1}</span><h3>{t}</h3><p>{d}</p></div>' for i,(t,d) in enumerate(data))
    return f'<section class="interactive-widget wire-widget" data-wireframe><div class="widget-label"><span>画面の役割を、図でつかむ</span><small>説明用の構成例</small></div><div class="wire-grid"><div class="wire-browser"><div class="browser-dots">● ● ●<span>PAGE DESIGN</span></div>{choices}</div><div class="wire-explainer"><span class="tap-hint">← 番号のついたエリアを選ぶ</span>{panels}</div></div><p class="widget-note">実在するサイトの画面ではありません。対象者・提供条件・掲載できる情報に合わせて設計します。</p></section>'

def channels():
    return '''<section class="interactive-widget channel-widget" data-channels><div class="widget-label"><span>同じデータを、別の角度から</span><small>架空の数値例</small></div><h3>どの経路を、詳しく調べる？</h3><div class="chart-tabs" role="group" aria-label="グラフの指標"><button type="button" data-metric="sessions" aria-pressed="true">セッション</button><button type="button" data-metric="leads" aria-pressed="false">問い合わせ</button><button type="button" data-metric="rate" aria-pressed="false">問い合わせ率</button></div><div class="channel-chart"><div><span>自然検索</span><div class="bar-track"><i style="width:100%"></i></div><strong>2,000</strong></div><div><span>検索広告</span><div class="bar-track"><i style="width:40%"></i></div><strong>800</strong></div><div><span>SNS</span><div class="bar-track"><i style="width:60%"></i></div><strong>1,200</strong></div></div><p class="chart-insight" aria-live="polite">自然検索の訪問が最多です。問い合わせ数や率も切り替えて比較しましょう。</p><p class="widget-note">問い合わせは受付成功があったセッション数。率の分母もセッションです。経路の採算は、費用と有効問い合わせ・受注を加えて評価します。</p></section>'''

def quiz(k,n):
    if k=='medical':
        question='電話ボタンが10回押されました。「予約10件」と報告してよい？'
        answers=['予約10件として報告する','通話・予約の成立を別に確認する']
        correct=1;explain='タップから分かるのは操作の回数です。通話成立・予約確定・来院は別の事実なので、受付記録などで照合します。'
    elif k=='construction':
        question='今月の受注8件 ÷ 今月の相談25件。これで相談群の受注率は出せる？'
        answers=['過去の相談からの受注も確認する','そのまま32%と報告できる']
        correct=0;explain='今月の受注に過去の相談が混ざる可能性があります。同じ発生月の相談を追跡して計算し、月次の件数報告と分けます。'
    else:
        question='訪問数が増えたのに問い合わせは横ばい。最初にどう進める？'
        answers=['ボタンの色が原因だと判断する','計測と流入・対象・導線を分けて確認する']
        correct=1;explain='数字だけで原因は特定できません。計測条件をそろえ、流入の内訳、対象との一致、実画面や入力エラーを確認して仮説を絞ります。'
    opts=''.join(f'<button type="button" data-answer="{i}" aria-pressed="false">{E(a)}</button>' for i,a in enumerate(answers))
    return f'<section class="interactive-widget quiz-widget" data-quiz data-correct="{correct}"><div class="widget-label"><span>1問で確かめる</span><small>理解度チェック</small></div><h3>{question}</h3><div class="quiz-options" role="group" aria-label="回答を選ぶ">{opts}</div><p class="quiz-feedback" hidden role="status"><strong data-quiz-verdict></strong>{explain}</p></section>'

def ad_review():
    return '''<section class="interactive-widget review-widget"><div class="widget-label"><span>確認する順序を見渡す</span><small>医療広告の点検</small></div><div class="review-map"><div><span>01</span><h3>広告に当たるか</h3><p>対象・媒体・誘引性・特定性などを確認。</p></div><div><span>02</span><h3>禁止事項はないか</h3><p>虚偽・誇大・比較優良、体験談等を点検。</p></div><div><span>03</span><h3>掲載条件を満たすか</h3><p>広告可能事項や限定解除の条件を確認。</p></div></div><details class="reason-reveal"><summary>確認結果は、どう残す？ <span>＋</span></summary><p>対象の原稿・画像、掲載場所、確認した根拠、修正内容、確認者と日付を記録します。迷う表現は医療機関の責任者や所管窓口に確認します。図だけで掲載可否を確定するものではありません。</p></details></section>'''

def case_card():
    points=[('状況','どんな建物で、何に困っていたか。'),('条件','居住中・工程・周囲への配慮など。'),('対応','なぜその方法を選び、どう進めたか。'),('結果','実際に確認できた結果と確認時点。')]
    return '<section class="interactive-widget case-widget"><div class="widget-label"><span>伝わる施工事例の組み立て</span><small>取材項目の例</small></div><div class="case-scene">'+overview_art('construction')+'<div><span class="eyebrow">CASE STUDY / STRUCTURE</span><h3>「施工しました」の<br>一歩、先へ。</h3><p>発注者が自分の案件と照らし合わせられる情報を。</p></div></div><div class="case-points">'+''.join(f'<details><summary><span>0{i+1}</span>{t}<i>＋</i></summary><p>{d}</p></details>' for i,(t,d) in enumerate(points))+'</div><p class="widget-note">上の建物は説明用のイラストです。掲載する施工写真・顧客情報には公開範囲の確認が必要です。</p></section>'

def chapter_module(k,n):
    if n==2: return stepper(k)
    if (k=='common' and n==5) or (k in ('medical','construction') and n==5): return funnel(k)
    if (k=='common' and n in (7,8,22)) or (k=='medical' and n in (10,11,12,13)) or (k=='construction' and n in (10,12,15)): return wireframe(k)
    if k=='common' and n in (16,20,30): return channels()
    if k=='medical' and n==14: return ad_review()
    if k=='construction' and n==11: return case_card()
    if (k=='common' and n in (10,15,29,34)) or (k=='medical' and n in (7,21,25)) or (k=='construction' and n in (8,18,23)): return quiz(k,n)
    return ''

def chapter_brief(k,c,headings):
    links=''.join(f'<a href="#{hid}"><span>0{i+1}</span><strong>{E(title)}</strong><span>↘</span></a>' for i,(hid,title) in enumerate(headings[:3]))
    if not links:return ''
    return '<section class="chapter-brief" aria-label="この章の見取り図"><div class="brief-label"><span class="eyebrow">IN THIS CHAPTER</span><span>この章でつかむこと</span></div><div class="brief-grid">'+links+'</div></section>'

def overview_cover(k,books,url):
    training={'common':34,'medical':25,'construction':23}[k]
    return f'<div class="overview-visual">{overview_art(k)}<div><span class="eyebrow">LEARN AT YOUR PACE</span><h2>図でつかんで、<br>自分の仕事へ。</h2><a href="{url(k,training)}">学習計画・到達の目安を見る ↗</a></div></div><div class="book-task-grid">'+''.join(f'<a href="{url(k,n)}">{E(label)} <span>↗</span></a>' for label,n in books[k]['quick'])+'</div>'
