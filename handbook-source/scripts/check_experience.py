"""Check the built handbook and its main reading interactions locally."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
class Links(HTMLParser):
    def __init__(self):super().__init__();self.refs=[];self.ids=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if 'id' in d:self.ids.append(d['id'])
        for attr in ('href','src'):
            if attr in d:self.refs.append(d[attr])

def static_checks():
    errors=[];count=0
    for file in DIST.rglob('*.html'):
        count+=1;p=Links();p.feed(file.read_text())
        if len(p.ids)!=len(set(p.ids)):errors.append(str(file)+': duplicate id')
        for ref in p.refs:
            u=urlsplit(ref)
            if u.scheme or u.netloc:continue
            target=DIST/unquote(u.path.lstrip('/')) if u.path.startswith('/') else file.parent/unquote(u.path)
            if not u.path:target=file
            elif target.is_dir():target/='index.html'
            if not target.exists():errors.append(str(file)+': missing '+ref)
            if u.fragment and target.exists() and target.suffix=='.html':
                q=Links();q.feed(target.read_text())
                if unquote(u.fragment) not in q.ids:errors.append(str(file)+': missing fragment '+ref)
    assert not errors,errors[:20]
    return {'html_pages':count,'internal_links_and_fragments':'passed'}

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def browser_checks():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(DIST)))
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    errors=[];failures=[];checks=[];qa=ROOT/'qa-redesign';qa.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path='/tmp/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        context=browser.new_context(viewport={'width':1440,'height':1000})
        page=context.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        for width in [360,390,768,1440]:
            page.set_viewport_size({'width':width,'height':844 if width<680 else 1000})
            for path in ['/','/handbooks/common/','/handbooks/medical/','/handbooks/construction/','/handbooks/common/07/','/handbooks/common/16/','/handbooks/medical/14/','/handbooks/construction/11/']:
                page.goto(base+path,wait_until='load')
                overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth+1')
                if overflow:failures.append({'width':width,'path':path,'error':'horizontal overflow'})
        checks.append('32 responsive page checks')
        page.set_viewport_size({'width':390,'height':844})
        page.goto(base+'/',wait_until='load')
        page.locator('[data-motion-toggle]').click()
        assert page.locator('body').evaluate('e=>e.classList.contains("motion-paused")')
        page.reload();assert page.locator('[data-motion-toggle]').get_attribute('aria-pressed')=='true'
        checks.append('motion setting persists')
        # All home sections must appear after scrolling; a screenshot should contain the entire design.
        for el in page.locator('[data-reveal]').all():el.scroll_into_view_if_needed()
        page.evaluate('scrollTo(0,0)');page.screenshot(path=str(qa/'home-mobile.png'),full_page=True)
        page.locator('[data-task-book="medical"]').click()
        assert page.locator('[data-task-panel="medical"]').is_visible()
        assert page.locator('[data-task-panel="common"]').is_hidden()
        checks.append('task filters keep independent book links')
        slider=page.locator('[data-funnel-input="1"]');slider.fill('5');slider.dispatch_event('input')
        assert page.locator('[data-funnel-value="1"]').inner_text()=='100'
        assert page.locator('[data-funnel-value="2"]').inner_text()=='80'
        checks.append('funnel recalculates correctly')
        page.locator('.search-trigger').click()
        for query in ['公開チェックリスト','要件定義','MEO']:
            page.locator('#search-input').fill(query)
            page.wait_for_function("!document.querySelector('#search-count').textContent.includes('検索しています')")
            page.wait_for_timeout(180)
            assert page.locator('.search-result').count()>=3,query
        page.locator('#search-input').fill('存在しない検索語ZZZ');page.wait_for_timeout(180)
        assert page.locator('.empty-results').is_visible()
        page.keyboard.press('Escape');checks.append('aliases and empty search state')
        page.goto(base+'/handbooks/common/16/',wait_until='load')
        page.locator('[data-metric="rate"]').click()
        assert page.locator('.channel-chart strong').all_inner_texts()==['2%','3%','0.5%']
        page.screenshot(path=str(qa/'chapter-mobile.png'),full_page=True)
        checks.append('chart changes metric and explanation')
        page.goto(base+'/handbooks/common/07/',wait_until='load')
        page.locator('[data-hotspot="2"]').click()
        assert page.locator('[data-hotspot-panel="2"]').is_visible()
        assert page.locator('[data-hotspot-panel="0"]').is_hidden()
        page.locator('[data-bookmark]').click();page.locator('[data-read]').check()
        page.goto(base+'/',wait_until='load')
        assert page.locator('[data-resume-shelf]').is_visible()
        assert '第07章' in page.locator('[data-resume-content]').inner_text()
        page.locator('.saved-shelf summary').click()
        assert page.locator('[data-saved-list] a').count()==1
        checks.append('wireframe, bookmark, read progress and resume')
        page.goto(base+'/handbooks/medical/02/',wait_until='load')
        page.locator('[data-step="3"]').click()
        assert page.locator('[data-step-panel="3"]').is_visible()
        page.goto(base+'/handbooks/medical/25/',wait_until='load')
        page.locator('[data-answer="0"]').click();assert 'もう一度' in page.locator('[data-quiz-verdict]').inner_text()
        page.locator('[data-answer="1"]').click();assert 'その考え方' in page.locator('[data-quiz-verdict]').inner_text()
        checks.append('stage explorer and quiz feedback')
        page.goto(base+'/handbooks/construction/11/',wait_until='load')
        page.locator('.case-points summary').first.click()
        assert page.locator('.case-points details').first.get_attribute('open') is not None
        page.locator('.prose figure>a').first.click()
        assert page.locator('.image-dialog').is_visible()
        page.locator('.image-dialog input').fill('200');page.locator('.image-dialog input').dispatch_event('input')
        assert page.locator('.image-stage img').get_attribute('style')=='width: 200%;'
        page.keyboard.press('Escape');assert page.locator('.image-dialog').is_hidden()
        checks.append('case annotations and image zoom')
        page.locator('.menu-toggle').click();assert page.locator('.menu-toggle').get_attribute('aria-expanded')=='true'
        page.keyboard.press('Escape');assert page.locator('.menu-toggle').get_attribute('aria-expanded')=='false'
        checks.append('mobile contents and escape key')
        page.set_viewport_size({'width':1440,'height':1000});page.goto(base+'/',wait_until='load')
        page.screenshot(path=str(qa/'home-desktop.png'),full_page=True)
        page.goto(base+'/handbooks/common/07/',wait_until='load');page.screenshot(path=str(qa/'chapter-desktop.png'),full_page=True)
        page.goto(base+'/handbooks/medical/14/',wait_until='load');page.screenshot(path=str(qa/'medical-desktop.png'),full_page=True)
        page.goto(base+'/handbooks/construction/11/',wait_until='load');page.screenshot(path=str(qa/'construction-desktop.png'),full_page=True)
        reduced=browser.new_context(reduced_motion='reduce');rp=reduced.new_page();rp.goto(base+'/',wait_until='load')
        assert rp.locator('.note-a').evaluate('e=>getComputedStyle(e).animationName')=='none'
        checks.append('reduced motion preference respected')
        nojs=browser.new_context(java_script_enabled=False);np=nojs.new_page();np.goto(base+'/handbooks/common/07/',wait_until='load')
        assert np.locator('article.prose').is_visible();checks.append('chapter text readable without JavaScript')
        browser.close()
    server.shutdown()
    assert not errors,errors
    assert not failures,failures
    return {'checks':checks,'javascript_errors':errors,'layout_failures':failures}

if __name__=='__main__':
    result={**static_checks(),**browser_checks()}
    (ROOT/'qa-redesign/results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(json.dumps(result,ensure_ascii=False,indent=2))
