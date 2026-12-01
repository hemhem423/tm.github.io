(() => {
  'use strict';
  const $ = (s, root = document) => root.querySelector(s);
  const $$ = (s, root = document) => [...root.querySelectorAll(s)];
  const key = 'tondama-handbook:v1';
  let state = { read: [], saved: [] };
  let storageAvailable = true;
  try {
    const stored = JSON.parse(localStorage.getItem(key) || '{}');
    if (Array.isArray(stored.read)) state.read = stored.read.filter(x => typeof x === 'string');
    if (Array.isArray(stored.saved)) state.saved = stored.saved.filter(x => typeof x === 'string');
  } catch { storageAvailable = false; }
  let toastTimer;
  const toast = message => {
    const el = $('.toast'); el.textContent = message; el.classList.add('visible');
    clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove('visible'), 2600);
  };
  function saveState() {
    try { localStorage.setItem(key, JSON.stringify(state)); }
    catch { storageAvailable = false; toast('記録を保存できません。このブラウザの設定をご確認ください。'); }
    sync();
  }
  function sync() {
    const totals = {common:36, medical:26, construction:24};
    for (const [book,total] of Object.entries(totals)) {
      const count = state.read.filter(x => x.startsWith(book + ':')).length;
      $$(`[data-progress="${book}"]`).forEach(el => el.value = count);
      $$(`[data-progress-count="${book}"]`).forEach(el => el.textContent = `${count} / ${total}`);
      $$(`[data-book-summary="${book}"]`).forEach(el => el.textContent = count ? `${total}章のうち ${count}章を読みました` : 'まだ読んでいません');
    }
    $$('[data-progress-link]').forEach(el => el.classList.toggle('is-read', state.read.includes(el.dataset.progressLink)));
    $$('[data-read]').forEach(el => el.checked = state.read.includes(el.dataset.read));
    $$('[data-bookmark]').forEach(el => {
      const saved = state.saved.includes(el.dataset.bookmark);
      el.setAttribute('aria-pressed', String(saved)); el.textContent = saved ? '保存済み ✓' : 'あとで読む';
    });
  }
  sync();
  $$('[data-read]').forEach(el => el.addEventListener('change', () => {
    state.read = state.read.filter(x => x !== el.dataset.read);
    if (el.checked) state.read.push(el.dataset.read);
    saveState(); if (storageAvailable) toast(el.checked ? '読んだ章に記録しました' : '読んだ章の記録を外しました');
  }));
  $$('[data-bookmark]').forEach(el => el.addEventListener('click', () => {
    const saved = state.saved.includes(el.dataset.bookmark);
    state.saved = state.saved.filter(x => x !== el.dataset.bookmark);
    if (!saved) state.saved.push(el.dataset.bookmark);
    saveState(); if (storageAvailable) toast(saved ? 'あとで読むから外しました' : 'あとで読むに保存しました');
  }));
  $('[data-reset-progress]')?.addEventListener('click', () => {
    if (!confirm('このブラウザの「読んだ章」と「あとで読む」をリセットしますか？')) return;
    state = {read:[],saved:[]}; saveState(); toast('学習記録をリセットしました');
  });
  async function copy(text) {
    if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(text); return; }
    const textarea = document.createElement('textarea'); textarea.value = text;
    textarea.style.position = 'fixed'; textarea.style.top = '-9999px'; document.body.append(textarea); textarea.select();
    const ok = document.execCommand('copy'); textarea.remove(); if (!ok) throw Error('copy failed');
  }
  $$('[data-copy-link]').forEach(el => el.addEventListener('click', async () => {
    try { await copy(location.href); toast('この章のURLをコピーしました'); }
    catch { toast('コピーできませんでした。アドレス欄からURLをコピーしてください。'); }
  }));
  $$('[data-copy-chapter]').forEach(el => el.addEventListener('click', async () => {
    const label = el.textContent; el.disabled = true; el.textContent = '読み込み中…';
    try { const res = await fetch(el.dataset.copyChapter); if (!res.ok) throw Error('fetch failed'); await copy(await res.text()); toast('AIに渡せる本文をコピーしました'); }
    catch { toast('コピーできませんでした。AI向けテキストをダウンロードしてください。'); }
    finally { el.disabled = false; el.textContent = label; }
  }));
  const menu = $('.menu-toggle');
  const sidebar = $('#sidebar');
  const mobile = matchMedia('(max-width:680px)');
  function syncSidebar() { if (sidebar) sidebar.inert = mobile.matches && !document.body.classList.contains('menu-open'); }
  function closeMenu() { document.body.classList.remove('menu-open'); menu?.setAttribute('aria-expanded', 'false'); menu?.setAttribute('aria-label', '目次を開く'); syncSidebar(); }
  if (!$('#sidebar')) menu?.remove();
  else menu?.addEventListener('click', () => {
    const open = !document.body.classList.contains('menu-open'); document.body.classList.toggle('menu-open', open);
    menu.setAttribute('aria-expanded',String(open)); menu.setAttribute('aria-label', open ? '目次を閉じる' : '目次を開く'); syncSidebar();
  });
  mobile.addEventListener('change',closeMenu); syncSidebar();
  $('[data-close-menu]')?.addEventListener('click',closeMenu);
  document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });
  const dialog = $('#search-dialog'), input = $('#search-input'), results = $('#search-results'), count = $('#search-count');
  let searchData, filter = 'all'; let previousFocus;
  async function loadIndex() {
    if (searchData) return searchData;
    const response = await fetch('/handbook/assets/search.json'); if (!response.ok) throw Error('search index failed');
    searchData = await response.json(); return searchData;
  }
  function escape(text) { return String(text).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
  const normal = text => text.normalize('NFKC').toLocaleLowerCase('ja');
  function highlight(text, query) {
    if (!query) return escape(text);
    const idx = normal(text).indexOf(normal(query));
    if (idx < 0) return escape(text);
    return escape(text.slice(0,idx)) + '<mark>' + escape(text.slice(idx,idx+query.length)) + '</mark>' + escape(text.slice(idx+query.length));
  }
  async function search() {
    const query = input.value.trim(); const requestQuery = query; const requestFilter = filter;
    results.replaceChildren();
    if (!query) {
      const saved = state.saved;
      count.textContent = saved.length ? 'あとで読むに保存した章' : 'キーワードを入力してください。';
      try { const data = await loadIndex(); if (input.value.trim() !== requestQuery || filter !== requestFilter) return; render(data.filter(x => saved.includes(`${x.book}:${x.num}`)), ''); }
      catch { count.textContent = '検索を読み込めませんでした。目次をご利用ください。'; }
      return;
    }
    count.textContent = '検索しています…';
    try {
      const data = await loadIndex(); if (input.value.trim() !== requestQuery || filter !== requestFilter) return;
      const words = normal(query).split(/\s+/);
      const hits = data.filter(x => (filter === 'all' || x.book === filter) && words.every(w => normal(x.title + ' ' + x.text).includes(w)));
      hits.sort((a,b) => (words.filter(w=>normal(b.title).includes(w)).length - words.filter(w=>normal(a.title).includes(w)).length));
      count.textContent = `${hits.length}件の章が見つかりました`;
      if (!hits.length) { results.innerHTML = '<p class="empty-results">該当する章がありません。別の言葉や、短いキーワードでお試しください。</p>'; return; }
      render(hits,query);
    } catch { count.textContent = '検索を読み込めませんでした。ページを再読み込みするか、目次をご利用ください。'; }
  }
  function render(hits,query) {
    results.replaceChildren();
    hits.forEach(item => {
      const a = document.createElement('a'); a.href = item.url; a.className = 'search-result';
      const word = query.split(/\s+/)[0]; const idx = word ? normal(item.text).indexOf(normal(word)) : -1;
      const start = Math.max(0,idx-38); const excerpt = (start ? '…' : '') + item.text.slice(start,start+150) + '…';
      a.innerHTML = `<small>${escape(item.bookName)} / 第${String(item.num).padStart(2,'0')}章</small><strong>${highlight(item.title,word)}</strong><p>${highlight(excerpt,word)}</p>`;
      results.append(a);
    });
  }
  function openSearch() { closeMenu(); previousFocus = document.activeElement; dialog.showModal(); input.focus(); search(); }
  $$('.search-trigger').forEach(el => el.addEventListener('click',openSearch));
  $('[data-close-search]').addEventListener('click',()=>dialog.close());
  dialog.addEventListener('close',()=>previousFocus?.focus());
  dialog.addEventListener('click', e => { if (e.target === dialog) { const r = dialog.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close(); } });
  let timer; input.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(search,100);});
  $$('[data-filter]').forEach(el => el.addEventListener('click',()=>{filter=el.dataset.filter;$$('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===el)));search();}));
  document.addEventListener('keydown', e => {
    if ((e.key === '/' && !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement?.tagName)) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k')) { e.preventDefault(); if (!dialog.open) openSearch(); }
  });
  const current = $('#sidebar [aria-current="page"]');
  if (current && innerWidth > 680) { const sidebar = $('#sidebar'); sidebar.scrollTop = Math.max(0,current.offsetTop-sidebar.clientHeight*0.45); }
})();
