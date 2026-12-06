(() => {
  'use strict';
  const $ = (s,r=document) => r.querySelector(s);
  const $$ = (s,r=document) => [...r.querySelectorAll(s)];
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const readLocal = (key,fallback) => {try{return JSON.parse(localStorage.getItem(key)) ?? fallback;}catch{return fallback;}};
  const writeLocal = (key,value) => {try{localStorage.setItem(key,JSON.stringify(value));}catch{ /* Reading stays usable without storage. */ }};
  let paused = readLocal('tondama-handbook:motion',false) === true;
  function motionState(){
    document.body.classList.toggle('motion-paused',paused);
    document.documentElement.classList.toggle('motion-paused',paused);
    $$('[data-motion-toggle]').forEach(button=>{
      const off=paused||reduced.matches;
      button.setAttribute('aria-pressed',String(off));
      button.setAttribute('aria-label',reduced.matches?'端末の設定に従って動きを停止中':(paused?'アニメーションを再開':'アニメーションを停止'));
      button.title=button.getAttribute('aria-label');
      button.querySelector('[data-motion-label]').textContent=off?' オフ':' オン';
    });
    if(paused||reduced.matches) $$('.reveal-ready').forEach(el=>el.classList.add('is-visible'));
  }
  $$('[data-motion-toggle]').forEach(button=>button.addEventListener('click',()=>{paused=!paused;writeLocal('tondama-handbook:motion',paused);motionState();}));
  reduced.addEventListener('change',motionState);motionState();
  if('IntersectionObserver' in window&&!reduced.matches&&!paused){
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('is-visible');observer.unobserve(entry.target);}}),{threshold:.06});
    $$('[data-reveal]').forEach(el=>{if(el.getBoundingClientRect().top>innerHeight){el.classList.add('reveal-ready');observer.observe(el);}});
  }
  $$('[data-task-book]').forEach(button=>button.addEventListener('click',()=>{
    const key=button.dataset.taskBook;
    $$('[data-task-book]').forEach(el=>el.setAttribute('aria-pressed',String(el===button)));
    $$('[data-task-panel]').forEach(el=>el.hidden=el.dataset.taskPanel!==key);
  }));
  $$('[data-funnel]').forEach(root=>{
    const inputs=$$('[data-funnel-input]',root);
    function update(){
      const [total,p,q]=inputs.map(input=>Number(input.value));
      const values=[total,Math.round(total*p/100),Math.round(total*p*q/10000)];
      inputs.forEach((input,index)=>{
        const text=index?input.value+'%':Number(input.value).toLocaleString('ja-JP');
        input.closest('label').querySelector('output').textContent=text;
        input.setAttribute('aria-valuetext',text);
      });
      $$('[data-funnel-value]',root).forEach((el,i)=>el.textContent=values[i].toLocaleString('ja-JP'));
      $$('[data-funnel-pct]',root).forEach((el,i)=>el.textContent=(i?q:p)+'%');
    }
    inputs.forEach(input=>input.addEventListener('input',update));update();
  });
  function choose(root,buttonSelector,panelSelector,dataset){
    $$(buttonSelector,root).forEach(button=>button.addEventListener('click',()=>{
      $$(buttonSelector,root).forEach(el=>el.setAttribute('aria-pressed',String(el===button)));
      $$(panelSelector,root).forEach(el=>el.hidden=el.dataset[dataset+'Panel']!==button.dataset[dataset]);
    }));
  }
  $$('[data-stepper]').forEach(root=>choose(root,'[data-step]','[data-step-panel]','step'));
  $$('[data-wireframe]').forEach(root=>choose(root,'[data-hotspot]','[data-hotspot-panel]','hotspot'));
  $$('[data-channels]').forEach(root=>{
    const datasets={
      sessions:{values:[2000,800,1200],suffix:'',insight:'自然検索の訪問が最多です。問い合わせ数や率も切り替えて比較しましょう。'},
      leads:{values:[40,24,6],suffix:'',insight:'問い合わせも自然検索が最多。一方、広告の訪問数は少なくても24件あります。率と費用も確認します。'},
      rate:{values:[2,3,.5],suffix:'%',insight:'この例では検索広告の率が最大です。母数・費用・相談の質が異なるため、この値だけで予算配分は決められません。'}
    };
    $$('[data-metric]',root).forEach(button=>button.addEventListener('click',()=>{
      const data=datasets[button.dataset.metric];
      $$('[data-metric]',root).forEach(el=>el.setAttribute('aria-pressed',String(el===button)));
      $$('.channel-chart>div',root).forEach((row,i)=>{
        row.querySelector('i').style.width=(data.values[i]/Math.max(...data.values)*100)+'%';
        row.querySelector('strong').textContent=data.values[i].toLocaleString('ja-JP')+data.suffix;
      });
      $('.chart-insight',root).textContent=data.insight;
    }));
  });
  $$('[data-quiz]').forEach(root=>{
    $$('[data-answer]',root).forEach(button=>button.addEventListener('click',()=>{
      $$('[data-answer]',root).forEach(el=>el.setAttribute('aria-pressed',String(el===button)));
      const correct=button.dataset.answer===root.dataset.correct;
      $('[data-quiz-verdict]',root).textContent=correct?'その考え方で進めましょう。':'もう一度、確認してみましょう。';
      $('.quiz-feedback',root).hidden=false;
    }));
  });
  // The existing read/bookmark storage is retained; last location uses a separate key.
  const book=document.body.dataset.book, chapter=Number(document.body.dataset.chapter);
  if(book&&chapter){writeLocal('tondama-handbook:last',{book,num:chapter,url:location.pathname,title:$('.chapter-heading h1')?.textContent||'',time:Date.now()});}
  const shelf=$('[data-resume-shelf]');
  if(shelf){
    const last=readLocal('tondama-handbook:last',null), state=readLocal('tondama-handbook:v1',{});
    const saved=Array.isArray(state.saved)?state.saved:[];
    const labels={common:'実務',medical:'医療',construction:'建設'};
    if(last&&labels[last.book]&&Number.isInteger(last.num)&&last.num>=1&&last.num<=36){
      shelf.hidden=false;
      const a=document.createElement('a');a.href=`/handbook/handbooks/${last.book}/${String(last.num).padStart(2,'0')}/`;
      a.textContent=`${labels[last.book]} / 第${String(last.num).padStart(2,'0')}章 ${last.title} →`;
      $('[data-resume-content]').append(a);
    }
    $('[data-saved-count]').textContent=saved.length;
    if(saved.length){
      shelf.hidden=false;
      fetch('/handbook/assets/books.json').then(r=>{if(!r.ok)throw Error('index');return r.json();}).then(books=>{
        const container=$('[data-saved-list]');
        saved.forEach(id=>{
          const [key,num]=String(id).split(':');
          const found=books[key]?.chapters.find(c=>c.num===Number(num));if(!found)return;
          const a=document.createElement('a');a.href=found.url;a.textContent=`${labels[key]} / ${found.title}`;container.append(a);
        });
      }).catch(()=>{$('[data-saved-list]').textContent='一覧を取得できませんでした。サイト内検索から保存した章を確認できます。';});
    }
    if(!last&&saved.length){$('[data-resume-content]').textContent='あとで読むに保存した章を確認できます。';}
  }
  $('[data-reset-progress]')?.addEventListener('click',()=>{
    // app.js handles the confirmation; only clear last location if that reset succeeded.
    const state=readLocal('tondama-handbook:v1',{});
    if(!state.read?.length&&!state.saved?.length){try{localStorage.removeItem('tondama-handbook:last');}catch{}}
  });
  // Reading meter and in-page location. No scroll interception.
  const article=$('.chapter-main .prose'), meter=$('.reading-meter i');let scheduled=false;
  function readingProgress(){
    scheduled=false;if(!article||!meter)return;
    const rect=article.getBoundingClientRect();
    const ratio=Math.max(0,Math.min(1,(innerHeight-rect.top)/Math.max(1,rect.height)));
    meter.style.transform=`scaleX(${ratio})`;
    let active='';$$('.prose h2[id]').forEach(el=>{if(el.getBoundingClientRect().top<innerHeight*.45)active=el.id;});
    $$('.on-this-page nav a').forEach(a=>a.classList.toggle('is-active',a.hash==='#'+active));
  }
  if(article){addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(readingProgress);}},{passive:true});addEventListener('resize',readingProgress);readingProgress();}
  // The original image links remain useful without JavaScript.
  const figures=$$('.prose figure>a');
  if(figures.length){
    const dialog=document.createElement('dialog');dialog.className='image-dialog';dialog.setAttribute('aria-label','図解を拡大');
    dialog.innerHTML='<div class="image-dialog-head"><span data-image-caption>図解</span><label>拡大率 <input type="range" min="100" max="250" step="25" value="100" aria-label="図解の拡大率"></label><button type="button" aria-label="図解を閉じる">×</button></div><div class="image-stage" tabindex="0" aria-label="図解：拡大時は横と縦にスクロールできます"><img alt=""></div>';
    document.body.append(dialog);const image=$('img',dialog),zoom=$('input',dialog);let sourceLink;
    figures.forEach(link=>link.addEventListener('click',event=>{
      if(event.ctrlKey||event.metaKey||event.shiftKey)return;
      event.preventDefault();sourceLink=link;image.src=link.href;image.alt=$('img',link).alt;
      $('[data-image-caption]',dialog).textContent=image.alt;zoom.value='100';image.style.width='100%';dialog.showModal();
    }));
    zoom.addEventListener('input',()=>{image.style.width=zoom.value+'%';});
    $('button',dialog).addEventListener('click',()=>dialog.close());
    dialog.addEventListener('close',()=>sourceLink?.focus());
    dialog.addEventListener('click',event=>{if(event.target===dialog){const r=dialog.getBoundingClientRect();if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close();}});
  }
})();
