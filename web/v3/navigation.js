/* Reading preferences stay on this device; unavailable storage is harmless. */
(() => {
  'use strict';
  const panel = document.querySelector('.reading-tools');
  if (!panel) return;
  const key = 'hai-dat-reading-v1';
  const labels = ['Mặc định', 'Lớn', 'Rất lớn'];
  let size = 0, focused = false;
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (saved && Number.isInteger(saved.size) && saved.size >= 0 && saved.size <= 2) size = saved.size;
    if (saved && typeof saved.focused === 'boolean') focused = saved.focused;
  } catch (_) { /* Keep defaults if storage is blocked or malformed. */ }
  function apply(save = false) {
    document.body.dataset.readingSize = String(size);
    document.body.dataset.readingFocus = String(focused);
    panel.querySelector('output').textContent = labels[size];
    panel.querySelector('[data-reading="smaller"]').disabled = size === 0;
    panel.querySelector('[data-reading="larger"]').disabled = size === 2;
    panel.querySelector('[data-reading="focus"]').setAttribute('aria-pressed', String(focused));
    if (save) {
      try { localStorage.setItem(key, JSON.stringify({size, focused})); } catch (_) { /* Optional persistence. */ }
    }
  }
  const readingHero=document.querySelector('main > .hero, main > .detail-hero, main > .dossier-hero');
  if(readingHero) readingHero.after(panel);
  panel.hidden = false;
  apply();
  panel.addEventListener('click', event => {
    const button = event.target.closest('button[data-reading]');
    if (!button) return;
    const action = button.dataset.reading;
    if (action === 'top') {
      const heading = document.querySelector('main h1');
      if (heading) { heading.setAttribute('tabindex', '-1'); heading.focus({preventScroll:true}); }
      window.scrollTo({top:0, behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
      return;
    }
    if (action === 'larger') size = Math.min(2, size + 1);
    if (action === 'smaller') size = Math.max(0, size - 1);
    if (action === 'focus') focused = !focused;
    if (action === 'reset') {
      size = 0; focused = false;
      try { localStorage.removeItem(key); } catch (_) { /* Optional storage. */ }
      apply();
    } else apply(true);
  });
})();

/* Section tracking changes only the navigation state, never filters or history. */
(() => {
  'use strict';
  const nav = document.querySelector('.taskbar');
  if (!nav || !document.getElementById('tra-cuu')) return;
  const links = [...nav.querySelectorAll('a[data-task]')];
  const sections = [['home','dau-trang'],['search','tra-cuu'],['ly','bai-ly'],['sources','nguon']]
    .map(([key,id]) => ({key,element:document.getElementById(id)})).filter(s => s.element);
  function activate(key) {
    for (const link of links) {
      if (link.dataset.task === key) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    }
  }
  let queued = false;
  function track() {
    queued = false;
    let current = sections[0].key;
    for (const section of sections) if (section.element.getBoundingClientRect().top <= 150) current = section.key;
    activate(current);
  }
  window.addEventListener('scroll', () => {
    if (!queued) {queued=true; requestAnimationFrame(track);}
  }, {passive:true});
  nav.addEventListener('click', event => {
    const link = event.target.closest('a[data-task]');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    activate(link.dataset.task);
    if (link.dataset.task === 'search') {
      event.preventDefault();
      if (location.hash !== '#tra-cuu') {
        const url = new URL(location.href);
        url.hash = 'tra-cuu';
        history.pushState(null, '', url);
      }
      document.getElementById('tra-cuu').scrollIntoView({block:'start'});
      document.getElementById('search')?.focus({preventScroll:true});
    }
  });
  track();
})();

/* Accessible text narration + a limited, native interface-language setting.
   Research content stays in its original language. No remote voices or media. */
(() => {
  'use strict';
  const main = document.querySelector('main');
  if (!main || !document.querySelector('.taskbar')) return; // skip the redirect page
  const localeKey = 'hai-dat-ui-language-v1';
  let locale = 'vi';
  try { if (localStorage.getItem(localeKey) === 'en') locale = 'en'; } catch (_) {}
  const msg = (vi, en) => locale === 'en' ? en : vi;
  const make = (tag, text, cls) => {
    const e = document.createElement(tag);
    if (text !== undefined) e.textContent = text;
    if (cls) e.className = cls;
    return e;
  };
  const button = (text, cls) => {
    const b = make('button', text, cls);
    b.type = 'button';
    return b;
  };

  // Only translate known UI strings in explicitly scoped control elements.
  // Never alter names of works, source descriptions or the original HTML lang.
  const translations = new Map(Object.entries({
    'Trang chủ':'Home', 'Tra cứu':'Search', 'Bài lý':'Lý dossiers', 'Nguồn':'Sources',
    'Thanh tác vụ thư viện':'Library navigation', 'Điều hướng':'Navigation',
    'HAI ĐẤT - về đầu trang':'HAI ĐẤT — back to top', 'HAI ĐẤT — trở về danh mục':'HAI ĐẤT — back to catalogue',
    'THƯ VIỆN DI SẢN ÂM NHẠC':'MUSICAL HERITAGE LIBRARY', 'Các bài lý':'Lý dossiers',
    'Mở hồ sơ bản Tổ ↗':'Open work dossier ↗','← Về danh sách':'← Back to list',
    'Tìm theo tên, tên khác, mã':'Find name, alias or ID','Vùng miền':'Region','Mức tư liệu':'Evidence level',
    'Xóa lọc':'Clear filters','Hiển thị':'Show','24 mục / trang':'24 items / page','48 mục / trang':'48 items / page',
    '← Trang trước':'← Previous page','Trang sau →':'Next page →','Phân trang danh mục':'Catalogue pagination',
    'Ví dụ: lý cây bông':'Example: lý cây bông',
    'Tra cứu bài lý':'Browse Lý', 'V3 là gì?':'What is V3?', 'Khám phá thư viện':'Explore the library',
    'Sổ nguồn tham khảo':'Source register', 'Pháp lý & quyền riêng tư':'Legal & privacy',
    'Pháp lý, quyền riêng tư và an ninh mạng':'Legal, privacy & security',
    'Dữ liệu JSON':'JSON data', 'Nhật ký V3':'V3 changelog', 'Đề xuất đính chính':'Suggest a correction',
    'Về thư viện':'Back to library', 'Báo lỗi nội dung không nhạy cảm':'Report non-sensitive content issues',
    'Tất cả':'All', 'Tìm tên bản Tổ, tên khác hoặc mã hệ bản':'Find title, alias or variant ID',
    'Tìm kiếm bản Tổ':'Search the repertoire', 'Lọc theo nhóm nhạc':'Filter by musical group',
    'Ví dụ: 17, Nam Ai, Phung Cau, Cổ Bản Vắn...':'Example: 17, Nam Ai, Phung Cau, Cổ Bản Vắn...',
    'Mức chứng cứ của hệ bản':'Variant evidence level', 'Lọc theo mức chứng cứ':'Filter by evidence level',
    'Tất cả mức chứng cứ':'All evidence levels', 'Đã định vị trong hồ sơ V2':'Located in V2 dossier',
    'Nguồn được thuật lại':'Reported by a source', 'Ánh xạ chưa kiểm chứng':'Unverified mapping',
    'Bài học từng câu':'Phrase index', 'Lọc bài có chỉ mục học câu':'Filter by phrase index',
    'Tất cả 20 bản Tổ':'All 20 Bản Tổ', 'Có chỉ mục nguồn V3.5':'V3.5 source index available',
    'Chưa chuẩn hóa sổ V2 thành bài học':'V2 register not yet indexed', 'Sắp xếp':'Sort',
    'Chọn thứ tự sắp xếp':'Choose sort order', 'Theo số thứ tự bài':'By repertoire number',
    'Theo tên bài (A–Z)':'By title (A–Z)', 'Xóa bộ lọc':'Clear filters',
    'Đường dẫn trên thanh địa chỉ giữ bộ lọc để bạn chia sẻ hoặc mở lại.':'The URL keeps filters for sharing or reopening.',
    'Danh sách 20 bản Tổ':'List of 20 Bản Tổ', 'Thông tin bản Tổ':'Repertoire information',
    '← Tất cả 20 bài':'← All 20 works', '← Danh mục đủ 20 bài':'← All 20 works',
    '← Thư viện HAI ĐẤT':'← HAI ĐẤT library', '· Hồ sơ khác:':'· Other dossier:',
    'Học từng câu theo nguồn ↗':'Explore source-indexed phrases ↗', 'Đọc các hệ bản':'View variants',
    'Hồ sơ chứng cứ':'Evidence dossier', 'Chuyển bài':'Switch work',
    'Pháp lý 6 quốc gia':'Legal sources for six countries', 'Thư viện bản Tổ':'Bản Tổ library',
    'Tùy chọn đọc':'Reading options', 'Cỡ chữ':'Text size', 'Mặc định':'Default', 'Lớn':'Large',
    'Rất lớn':'Largest', 'Đọc gọn':'Focused reading', 'Đặt lại':'Reset', 'Về đầu bài ↑':'Back to top ↑',
    'Giảm cỡ chữ':'Decrease text size', 'Tăng cỡ chữ':'Increase text size',
    'Tùy chọn đọc được lưu trên thiết bị này; nội dung và nguồn của bài được giữ đầy đủ.':'Reading preferences stay on this device; the full text and sources are preserved.'
  }));
  const translation = text => {
    if (translations.has(text)) return translations.get(text);
    if (/^← Bài \d+$/.test(text)) return text.replace('Bài','Work');
    if (/^Bài \d+ →$/.test(text)) return text.replace('Bài','Work');
    if (/^Nhóm .+ ↗$/.test(text)) return text.replace('Nhóm','Group');
    if (/^\d+ \/ 20 bài phù hợp$/.test(text)) return text.replace('bài phù hợp','matching works');
    return null;
  };
  const chromeSelector = 'header nav,header .brand,.taskbar,main > nav,footer a,.hero-actions,.quick-links,'+
    '.controls,#reset-filters,#result-count,#pieces,#detail,.reading-tools,.group-directory-grid,#ly-filters,#ly-size-label,#ly-pagination';
  const originals = new WeakMap(), originalAttrs = new WeakMap(), originalLang = new WeakMap();
  function markLang(element) {
    if (!originalLang.has(element)) originalLang.set(element,element.getAttribute('lang'));
    if (locale==='en') element.lang='en';
    else { const original=originalLang.get(element); if(original===null) element.removeAttribute('lang'); else element.lang=original; }
  }
  function translateChrome() {
    // Individual text nodes keep embedded icons, labels and selects intact.
    for (const root of document.querySelectorAll(chromeSelector)) {
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walker.nextNode()) nodes.push(walker.currentNode);
      for (const node of nodes) {
        // Search results and research panels intentionally retain the source's names and descriptions.
        if (node.parentElement.closest('#pieces,#detail,.group-directory-grid') && !node.parentElement.closest('.speech-actions,.detail-quick')) continue;
        if (!originals.has(node)) {
          const raw = node.nodeValue;
          const clean = raw.trim(), translated = translation(clean);
          if (translated !== null) originals.set(node, {vi:raw,en:raw.replace(clean,translated)});
        }
        const pair = originals.get(node);
        if (pair) {
          if (node.nodeValue !== pair[locale]) node.nodeValue = pair[locale];
          markLang(node.parentElement);
        }
      }
      for (const e of [root,...root.querySelectorAll('[aria-label],[placeholder]')]) {
        if (!originalAttrs.has(e)) {
          const attrs = {};
          for (const name of ['aria-label','placeholder']) {
            const val = e.getAttribute(name);
            const translated = val === null ? null : translation(val);
            if (translated !== null) attrs[name] = {vi:val,en:translated};
          }
          originalAttrs.set(e, attrs);
        }
        for (const [name,pair] of Object.entries(originalAttrs.get(e))) {
          if (e.getAttribute(name) !== pair[locale]) e.setAttribute(name,pair[locale]);
        }
      }
    }
    // The page document and untranslated source terms remain Vietnamese.
    for (const e of document.querySelectorAll('#filters button[data-group]:not([data-group="all"])')) e.lang='vi';
  }

  const panel = make('details', undefined, 'speech-panel');
  panel.id = 'hai-dat-listening';
  const panelSummary = make('summary','Nghe nội dung · Ngôn ngữ (VI/EN)');
  const panelInner = make('div', undefined, 'speech-inner');
  const languageLine = make('div', undefined, 'speech-settings');
  languageLine.setAttribute('role','group');
  const viButton = button('Tiếng Việt (VI)');
  viButton.lang = 'vi';
  const enButton = button('English (EN)');
  enButton.lang = 'en';
  const languageLabel = make('strong');
  const languageHelp = make('p', undefined, 'speech-note');
  languageLine.append(languageLabel,viButton,enButton);
  const title = make('h2',undefined,'speech-title');
  const scopeHelp = make('p',undefined,'speech-note');
  const settings = make('div',undefined,'speech-settings');
  const voiceLabel = make('label'), rateLabel = make('label');
  const voice = make('select'); voice.id = 'speech-language';
  const optVI = make('option'); optVI.value = 'vi';
  const optEN = make('option'); optEN.value = 'en';
  voice.append(optVI,optEN);
  voiceLabel.htmlFor = voice.id;
  const voiceText = make('span');
  voiceLabel.append(voiceText,voice);
  const rate = make('select'); rate.id = 'speech-rate';
  for (const value of ['0.75','0.9','1','1.15','1.3']) {
    const o = make('option',value+'×'); o.value = value; rate.append(o);
  }
  rate.value = '1';
  rateLabel.htmlFor = rate.id;
  const rateText = make('span'); rateLabel.append(rateText,rate);
  settings.append(voiceLabel,rateLabel);
  const availability = make('p',undefined,'speech-note');
  const live = make('p',undefined,'speech-status');
  live.setAttribute('role','status');
  live.setAttribute('aria-live','polite');
  live.setAttribute('aria-atomic','true');
  panelInner.append(languageLine,languageHelp,title,scopeHelp,settings,availability,live);
  panel.append(panelSummary,panelInner);
  const scopedStatus=make("span",undefined,"speech-sr-status");
  scopedStatus.setAttribute("role","status");
  scopedStatus.setAttribute("aria-live","polite");
  const hero = main.querySelector(':scope > .hero, :scope > .detail-hero, :scope > .dossier-hero');
  const paths = main.querySelector(':scope > .heritage-paths');
  if (paths || hero) (paths || hero).after(panel);
  else {
    const heading=main.querySelector(':scope > h1');
    if (heading) heading.after(panel); else main.prepend(panel);
  }

  panel.after(scopedStatus);

  const api = ('speechSynthesis' in window && typeof window.SpeechSynthesisUtterance === 'function')
    ? window.speechSynthesis : null;
  const supported = api && typeof api.getVoices === 'function' && typeof api.speak === 'function';
  let voices = [], active = null, token = 0, state = 'idle', statusKey = 'ready', statusDetail = '';
  const targets = new Map();
  let sequence = 0;
  const excluded = '.speech-panel,.speech-actions,.reading-tools,nav,button,input,textarea,select,script,style,svg,'+
    'pre,code,blockquote,figure,[hidden],[aria-hidden="true"],[data-no-speech],.lyrics,.lyric,.notation,.score,.song-text';
  const blockSelector = 'h1,h2,h3,h4,p,li,th,td,summary,.metrics,.meta,.tag,.stat,.notice,.variant>strong';
  function selectedVoice(lang = voice.value) {
    return voices.find(v => String(v.lang).toLowerCase() === (lang==='vi'?'vi-vn':'en-us')) ||
      voices.find(v => String(v.lang).toLowerCase().split('-')[0] === lang) || null;
  }
  function collect(scope) {
    const isPhrase = scope.matches('details.phrase-row');
    const blocks = [...scope.querySelectorAll(blockSelector)].filter(e => {
      if (e.closest(excluded) || e.querySelector('code,pre,blockquote,.lyrics,.lyric,.notation,.score,.song-text')) return false;
      if (!isPhrase && e.closest('.phrase-row')) return false;
      const ancestor = e.parentElement.closest(blockSelector);
      if (ancestor && scope.contains(ancestor)) return false;
      const closed = e.closest('details:not([open])');
      if (closed && !e.closest('summary')) return false;
      return e.getClientRects().length > 0;
    });
    const sentences = blocks.map(e => {
      const copy = e.cloneNode(true);
      for (const child of copy.querySelectorAll(excluded)) child.remove();
      return copy.textContent.replace(/\s+/g,' ').trim();
    }).filter(Boolean);
    // The source register may be long. Split at word boundaries, preserving all
    // text order without exposing the content to a network service.
    const out = [];
    let buffer = '';
    for (const sentence of sentences) {
      // Short pauses between paragraphs/headings, never interpret a note as music.
      for (const word of (sentence + (/[.!?;:]$/.test(sentence)?'':'.')).split(' ')) {
        if ((buffer+' '+word).trim().length > 220 && buffer) {
          out.push(buffer); buffer='';
        }
        buffer = (buffer+' '+word).trim();
      }
    }
    if (buffer) out.push(buffer);
    return out;
  }
  function labelFor(scope) {
    if (scope===main) return msg('Toàn trang','Whole page');
    const heading = scope.querySelector('h1,h2,h3,h4,summary,.variant>strong');
    return (heading?.textContent || scope.getAttribute('aria-label') || msg('Nội dung trên trang','Page content')).trim();
  }
  function statusText() {
    switch (statusKey) {
      case 'playing': return msg('Đang đọc: ','Reading: ')+statusDetail;
      case 'paused': return msg('Đã tạm dừng: ','Paused: ')+statusDetail;
      case 'stopped': return msg('Đã dừng đọc.','Reading stopped.');
      case 'done': return msg('Đã đọc hết mục.','Finished reading.');
      case 'empty': return msg('Mục này chưa có văn bản mô tả hiện rõ để đọc.','This section has no visible descriptive text to read.');
      case 'error': return msg('Thiết bị không đọc được bằng giọng đã chọn. Thử đổi giọng hoặc dùng trình đọc màn hình.','The selected device voice could not read this text. Try another voice or your screen reader.');
      default: return msg('Chưa phát. Chọn nút Nghe nội dung cạnh mục muốn đọc.','Not playing. Choose Listen beside the section you want to hear.');
    }
  }
  function showStatus(key, detail='') {
    statusKey=key; statusDetail=detail;
    live.textContent=statusText();
    if(!panel.open) scopedStatus.textContent=statusText();
  }
  function updateUI() {
    panel.lang = locale;
    panelSummary.textContent=msg('Nghe nội dung · Ngôn ngữ (VI/EN)','Listen · Language (VI/EN)');
    panel.setAttribute('aria-label',msg('Ngôn ngữ giao diện và đọc nội dung','Interface language and read-aloud'));
    languageLine.setAttribute('aria-label',msg('Ngôn ngữ giao diện','Interface language'));
    languageLabel.textContent=msg('Ngôn ngữ giao diện','Interface language');
    viButton.setAttribute('aria-pressed',String(locale==='vi'));
    enButton.setAttribute('aria-pressed',String(locale==='en'));
    languageHelp.textContent=msg('VI/EN đổi menu và một số điều khiển; tên bài, thuật ngữ và nội dung nghiên cứu giữ nguyên tiếng Việt.','VI/EN changes menus and selected controls; titles, terms and research content remain in Vietnamese.');
    title.textContent=msg('Nghe nội dung','Listen to text');
    scopeHelp.textContent=msg('Đọc văn bản mô tả đang hiển thị, không phải ca hát, ký âm hay bản thu. Giọng đọc do thiết bị cung cấp; chọn tiếng Anh không dịch văn bản.','Reads visible descriptive text, not songs, notation or recordings. Voices come from your device; English does not translate the text.');
    voiceText.textContent=msg('Ngôn ngữ giọng đọc','Voice language');
    rateText.textContent=msg('Tốc độ','Speed');
    optVI.textContent=msg('Tiếng Việt','Vietnamese')+(selectedVoice('vi')?'':msg(' · chưa có giọng cục bộ',' · no local voice'));
    optEN.textContent=msg('Tiếng Anh','English')+(selectedVoice('en')?'':msg(' · chưa có giọng cục bộ',' · no local voice'));
    availability.textContent=!supported
      ? msg('Trình duyệt không hỗ trợ đọc bằng Web Speech. Bạn vẫn có thể dùng trình đọc màn hình của thiết bị.','Web Speech is unavailable. Your device screen reader can still read this page.')
      : selectedVoice()
      ? msg('Giọng cục bộ: ','Local voice: ')+selectedVoice().name+msg('. Chỉ dùng giọng mà trình duyệt xác định là cục bộ.','. Only voices reported as local by the browser are used.')
      : msg('Chưa có giọng cục bộ cho ngôn ngữ đã chọn. Hãy thêm giọng đọc trong hệ điều hành hoặc dùng trình đọc màn hình; không dùng giọng từ xa.','No local voice for this language. Install a device voice or use your screen reader; remote voices are not used.');
    voice.disabled=!supported; rate.disabled=!supported;
    live.textContent=statusText();
    for (const [scope,t] of targets) {
      const isActive=active===scope;
      const isPlaying=isActive && state==='playing';
      const isPaused=isActive && state==='paused';
      t.group.lang=locale;
      t.group.setAttribute('aria-label',msg('Điều khiển đọc: ','Reading controls: ')+labelFor(scope));
      t.play.textContent=isPlaying?msg('Tạm dừng','Pause'):isPaused?msg('Tiếp tục','Resume'):msg('Nghe nội dung','Listen');
      t.stop.textContent=msg('Dừng','Stop');
      t.play.setAttribute('aria-label',(isPlaying?msg('Tạm dừng đọc','Pause reading'):isPaused?msg('Tiếp tục đọc','Resume reading'):msg('Nghe nội dung','Listen to'))+': '+labelFor(scope));
      t.stop.setAttribute('aria-label',msg('Dừng đọc','Stop reading')+': '+labelFor(scope));
      t.play.disabled=!isActive && (!supported || !selectedVoice());
      t.stop.disabled=!isActive;
    }
  }
  function refreshVoices() {
    // A voice not explicitly marked local is never used, even as a default.
    try { voices=supported ? api.getVoices().filter(v=>v.localService===true) : []; }
    catch (_) { voices=[]; }
    updateUI();
  }
  function cancel(key='stopped') {
    if (active!==null) {
      ++token; active=null; state='idle';
      try { api.cancel(); } catch (_) {}
      showStatus(key);
      updateUI();
    }
  }
  function start(scope) {
    if (active===scope && state==='playing') {
      try { api.pause(); state='paused'; showStatus('paused',labelFor(scope)); updateUI(); } catch (_) { cancel('error'); }
      return;
    }
    if (active===scope && state==='paused') {
      try { api.resume(); state='playing'; showStatus('playing',labelFor(scope)); updateUI(); } catch (_) { cancel('error'); }
      return;
    }
    refreshVoices();
    const chosen = selectedVoice();
    if (!supported || !chosen) return;
    cancel();
    const chunks=collect(scope);
    if (!chunks.length) { showStatus('empty'); return; }
    active=scope; state='playing';
    const session=++token;
    let index=0;
    const speed=Number(rate.value);
    showStatus('playing',labelFor(scope)); updateUI();
    function next() {
      if (session!==token || !active) return;
      if (!scope.isConnected) { cancel(); return; }
      if (index===chunks.length) {
        active=null; state='idle'; showStatus('done'); updateUI(); return;
      }
      try {
        const utterance=new SpeechSynthesisUtterance(chunks[index++]);
        utterance.voice=chosen;
        utterance.lang=chosen.lang;
        utterance.rate=speed;
        utterance.onend=next;
        utterance.onerror=()=>{if(session===token) cancel('error');};
        api.speak(utterance);
      } catch (_) { cancel('error'); }
    }
    next();
  }
  function addTarget(scope, anchor=scope) {
    if (targets.has(scope)) return;
    if (!scope.id) {
      do { scope.id='speech-target-'+(++sequence); } while (document.querySelectorAll('[id="'+scope.id+'"]').length>1);
    }
    const group=make('div',undefined,'speech-actions');
    const play=button('Nghe nội dung'), stop=button('Dừng');
    group.setAttribute('role','group');
    group.setAttribute('data-listens-to',scope.id);
    play.setAttribute('aria-controls',scope.id);
    stop.setAttribute('aria-controls',scope.id);
    play.dataset.speech='play'; stop.dataset.speech='stop';
    play.addEventListener('click',()=>start(scope));
    stop.addEventListener('click',()=>{if(active===scope) cancel();});
    group.append(play,stop);
    anchor.append(group);
    targets.set(scope,{group,play,stop});
  }
  function addPageTargets() {
    addTarget(main,panel);
    for (const section of main.querySelectorAll('section,article,details.phrase-row')) {
      if (section.closest('.speech-panel,.reading-tools') || section.closest('a')) continue;
      addTarget(section,section.querySelector(':scope > .hero-copy,:scope > .body') || section);
    }
    for (const e of main.querySelectorAll('#detail')) addTarget(e);
    // Each linked Lý card has a sibling control, not a button nested in a link.
    for (const card of main.querySelectorAll('a.ly-card')) {
      if (targets.has(card)) continue;
      const wrapper=make('div',undefined,'speech-card');
      card.before(wrapper); wrapper.append(card);
      addTarget(card,wrapper);
    }
  }
  addPageTargets();
  // Catalogue detail is replaced when the chosen item or a search filter changes.
  // Cancel narration of the obsolete item and register the replacement controls.
  const detail=document.getElementById('detail');
  if (detail) {
    const observer=new MutationObserver(()=>{
      const t=targets.get(detail);
      if (!t || !t.group.isConnected) {
        if (active && (!active.isConnected || active===detail || active.contains(detail))) cancel();
        for (const [scope] of targets) if (!scope.isConnected || scope===detail) targets.delete(scope);
        addPageTargets(); updateUI();
      }
    });
    observer.observe(detail,{childList:true});
  }
  function chooseLocale(value) {
    locale=value;
    try {
      if (value==='en') localStorage.setItem(localeKey,'en'); else localStorage.removeItem(localeKey);
    } catch (_) {}
    translateChrome(); updateUI();
  }
  viButton.addEventListener('click',()=>chooseLocale('vi'));
  enButton.addEventListener('click',()=>chooseLocale('en'));
  // Changes to reading size and search results originate in other scripts.
  // Apply the selected language to their new labels without changing source data.
  document.addEventListener('click',()=>{if(locale==='en') translateChrome();});
  const count = document.getElementById('result-count');
  if (count) new MutationObserver(()=>{if(locale==='en') translateChrome();}).observe(count,{childList:true});
  voice.addEventListener('change',()=>{ cancel(); updateUI(); });
  rate.addEventListener('change',()=>{ cancel(); updateUI(); });
  window.addEventListener('pagehide',()=>cancel());
  document.addEventListener('toggle',e=>{if (!e.target.open && active===e.target) cancel();},true);
  if (supported && typeof api.addEventListener==='function') api.addEventListener('voiceschanged',refreshVoices);
  window.addEventListener('focus',refreshVoices);
  refreshVoices();
  translateChrome();
})();
