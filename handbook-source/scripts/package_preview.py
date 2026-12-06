"""Create a portable preview and a deployment/source archive, without credentials."""
from pathlib import Path
import base64,json,re,mimetypes,zipfile,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
DELIVERY=ROOT.parent/'deliverables'
DELIVERY.mkdir(exist_ok=True)

def data_url(file):
    mime=mimetypes.guess_type(file)[0] or 'application/octet-stream'
    return 'data:'+mime+';base64,'+base64.b64encode(file.read_bytes()).decode()

pages={}
for file in DIST.rglob('*.html'):
    route='/'+str(file.relative_to(DIST)).replace('index.html','')
    if route=='/404.html':continue
    text=file.read_text()
    body=re.search(r'<body([^>]*)>(.*)</body>',text,re.S)
    attrs=body[1];html=body[2]
    for asset in set(re.findall(r'(?:src|href)="(/assets/[^"?#]+\.(?:svg|png))"',html)):
        html=html.replace(asset,data_url(DIST/asset.lstrip('/')))
    # Binary downloads are embedded once in binaryAssets below.
    pages[route]={'attrs':attrs,'html':html,'title':re.search('<title>(.*?)</title>',text,re.S)[1]}
assets={}
for file in (DIST/'assets').rglob('*'):
    if file.is_file() and file.suffix in ('.json','.md','.txt'):
        assets['/'+str(file.relative_to(DIST))]=file.read_text()
css=(DIST/'assets/style.css').read_text()+'\n'+(DIST/'assets/experience.css').read_text()
scripts=[(DIST/'assets/app.js').read_text(),(DIST/'assets/experience.js').read_text()]
binaryAssets={'/'+str(file.relative_to(DIST)):data_url(file) for file in (DIST/'assets/downloads').iterdir() if file.suffix in ('.pdf','.docx')}
payload=json.dumps({'pages':pages,'assets':assets,'binaryAssets':binaryAssets,'css':css,'scripts':scripts},ensure_ascii=False).replace('<','\\u003c')
loader=r'''
const payload=PAYLOAD;
const frame=document.querySelector('iframe');
let current='/',historyStack=[];
const makeScript=code=>'<scr'+'ipt>'+code+'<\/scr'+'ipt>';
window.previewNavigate=function(path,record=true){
 const hash=path.includes('#')?path.slice(path.indexOf('#')):'';
 path=path.split('#')[0]||current;
 if(!payload.pages[path])return;
 if(record&&path!==current)historyStack.push(current);
 current=path;document.querySelector('[data-back]').disabled=!historyStack.length;
 const page=payload.pages[path];document.title=page.title+' / 改修版プレビュー';
 const shim=`window.fetch=async function(input){const p=new URL(typeof input==='string'?input:input.url,'https://preview.local').pathname;const value=parent.previewAsset(p);return new Response(value??'not found',{status:value==null?404:200,headers:{'Content-Type':p.endsWith('.json')?'application/json':'text/plain'}});};`;
 const routing=`document.addEventListener('click',function(event){const a=event.target.closest('a');if(!a)return;const raw=a.getAttribute('href');if(!raw||raw.startsWith('#')||raw.startsWith('data:'))return;const u=new URL(raw,'https://preview.local');if(u.origin==='https://preview.local'&&parent.previewHasPage(u.pathname)){event.preventDefault();parent.previewNavigate(u.pathname+u.hash);}else if(u.origin==='https://preview.local'&&u.pathname.startsWith('/assets/downloads/')){event.preventDefault();const value=parent.previewAsset(u.pathname);if(value!=null){const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([value],{type:'text/plain;charset=utf-8'}));link.download=u.pathname.split('/').pop();link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000);}}});`;
 const jump=hash?`requestAnimationFrame(()=>document.getElementById(${JSON.stringify(hash.slice(1))})?.scrollIntoView());`:'';
 frame.srcdoc='<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+page.title+'</title><style>'+payload.css+'</style></head><body'+page.attrs+'>'+page.html+makeScript(shim)+payload.scripts.map(makeScript).join('')+makeScript(routing+jump)+'</body></html>';
};
window.previewHasPage=path=>!!payload.pages[path];
window.previewAsset=path=>payload.assets[path]??payload.binaryAssets[path]??null;
document.querySelector('[data-back]').onclick=()=>{const previous=historyStack.pop();if(previous)previewNavigate(previous,false);};
document.querySelector('[data-home]').onclick=()=>previewNavigate('/');
document.querySelector('[data-revisions]').onclick=()=>previewNavigate('/updates/');
previewNavigate('/updates/',false);
'''
# These strings are injected inside srcdoc, so use literal closing tags there.
loader=loader.replace("'<\\/scr'", "'</scr'")
html='''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TONDAMA 改修版プレビュー</title><style>html,body{margin:0;height:100%;font-family:system-ui,sans-serif;background:#f8f6f0}.preview-bar{height:40px;box-sizing:border-box;display:flex;align-items:center;gap:10px;padding:0 14px;border-bottom:1px solid #d9dfd4;font-size:11px;color:#4a5446}.preview-bar>span{margin-left:auto;font-size:10px}.preview-bar button{border:1px solid #cfd8c7;background:#fffefa;border-radius:4px;padding:5px 9px;font-size:10px;cursor:pointer}iframe{display:block;width:100%;height:calc(100% - 40px);border:0}@media(max-width:480px){.preview-bar{padding:0 9px;gap:7px;font-size:10px}.preview-bar>span{font-size:8px}}</style></head><body><div class="preview-bar"><button type="button" data-back disabled>← 戻る</button><button type="button" data-home>ホーム</button><b>TONDAMA 改修版</b><span>公開前のプレビュー</span></div><iframe title="TONDAMA Handbook 改修版" allow="clipboard-write"></iframe><script>'''+loader.replace('PAYLOAD',payload)+'''</script></body></html>'''
html=html.replace('<button type="button" data-home>ホーム</button>','<button type="button" data-home>ホーム</button><button type="button" data-revisions>改訂箇所</button>')
html=html.replace('TONDAMA 改修版','TONDAMA 本文改訂').replace('改修版プレビュー','本文改訂プレビュー').replace('Handbook 改修版','Handbook 本文改訂版')
html=html.replace('.preview-bar>span{font-size:8px}', '.preview-bar>span{display:none}')
html=html.replace("link.href=URL.createObjectURL(new Blob([value],{type:'text/plain;charset=utf-8'}));", "const binary=typeof value==='string'&&value.startsWith('data:');link.href=binary?value:URL.createObjectURL(new Blob([value],{type:'text/plain;charset=utf-8'}));")
html=html.replace('link.click();setTimeout(', 'link.click();if(!binary)setTimeout(')
preview=DELIVERY/'TONDAMA_本文改訂プレビュー.html'
if '--archive-only' not in sys.argv:preview.write_text(html)
if '--preview-only' in sys.argv:
    print(json.dumps({'preview':str(preview),'bytes':preview.stat().st_size,'preview_pages':len(pages)},ensure_ascii=False))
    raise SystemExit(0)
archive=DELIVERY/'TONDAMA_handbook_text_revision.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for folder in ('assets','content','dist','scripts'):
        for f in (ROOT/folder).rglob('*'):
            relative=f.relative_to(ROOT)
            if not f.is_file() or any(p.startswith('.') or p=='__pycache__' for p in relative.parts):continue
            if f.suffix=='.pyc':continue
            z.write(f,'tondama-handbook/'+str(relative))
    for name in ('README.md','vercel.json','QA-results.json','QA-text-revision.json','本文改訂_変更一覧.md'):z.write(ROOT/name,'tondama-handbook/'+name)
    z.write(preview,'tondama-handbook/'+preview.name)
print(json.dumps({'preview':str(preview),'preview_bytes':preview.stat().st_size,'zip':str(archive),'zip_bytes':archive.stat().st_size,'preview_pages':len(pages)},ensure_ascii=False))
