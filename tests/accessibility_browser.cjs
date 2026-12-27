/* Browser regression: private device-only text narration and limited VI/EN UI. */
"use strict";
const assert = require("node:assert/strict");
module.exports = async function checkAccessibility(browser, BASE) {
  const ctx = await browser.newContext({viewport:{width:390,height:844}});
  const errors = [];
  await ctx.addInitScript(() => {
    const voices = [
      {name:'Remote English',lang:'en-US',localService:false},
      {name:'Mock local Vietnamese',lang:'vi-VN',localService:true},
      {name:'Mock local English',lang:'en-US',localService:true}
    ];
    const synth = new EventTarget();
    const calls=[]; let active=null;
    synth.getVoices=()=>voices.slice();
    synth.speak=u=>{active=u;calls.push({type:'speak',voice:u.voice.name,local:u.voice.localService,text:u.text,lang:u.lang,rate:u.rate});};
    synth.pause=()=>calls.push({type:'pause'});
    synth.resume=()=>calls.push({type:'resume'});
    synth.cancel=()=>{const old=active; active=null;calls.push({type:'cancel'}); old?.onerror?.({error:'canceled'});};
    window.speechMock={calls,setVoices(list){voices.splice(0,voices.length,...list);synth.dispatchEvent(new Event('voiceschanged'));},
      finish(){const old=active;active=null;old?.onend?.();},hasActive:()=>Boolean(active)};
    Object.defineProperty(window,'speechSynthesis',{configurable:true,value:synth});
    Object.defineProperty(window,'SpeechSynthesisUtterance',{configurable:true,value:class {constructor(text){this.text=text;}}});
  });
  const p=await ctx.newPage();
  p.on('pageerror',e=>errors.push(e.message));
  try {
    await p.goto(BASE,{waitUntil:'networkidle'});
    await p.waitForSelector('button.piece');
    const panel=p.locator('#hai-dat-listening');
    assert.ok(await panel.isVisible());
    assert.equal(await panel.getAttribute('open'),null,'Reading settings are collapsed initially');
    assert.equal(await p.evaluate(()=>speechMock.calls.length),0,'No autoplay');
    assert.equal(await p.locator('button.piece').count(),20);
    assert.equal(await p.locator('.ly-card button').count(),0,'No nested interactive element');
    assert.equal(await p.locator('[data-listens-to="ly-dossier-link"] button[data-speech="play"]').count(),1);
    assert.equal(await p.locator('[data-listens-to="detail"] button[data-speech="play"]').count(),1);
    assert.ok(await p.evaluate(()=>{
      const s=getComputedStyle(document.querySelector('.brand strong'));
      const footer=getComputedStyle(document.querySelector('footer a'));
      return parseFloat(s.letterSpacing)<1 && footer.letterSpacing==='normal' && footer.wordSpacing==='0px';
    }), 'Restrained header and footer spacing');
    const detailPlay=p.locator('[data-listens-to="detail"] [data-speech="play"]');
    await detailPlay.focus();
    await detailPlay.press('Enter');
    assert.equal(await p.evaluate(()=>speechMock.calls[0].voice),'Mock local Vietnamese');
    assert.equal(await detailPlay.innerText(),'Tạm dừng');
    await detailPlay.click();
    assert.equal(await detailPlay.innerText(),'Tiếp tục');
    await detailPlay.click();
    assert.equal(await detailPlay.innerText(),'Tạm dừng');
    await p.locator('#search').fill('17');
    assert.equal(await p.evaluate(()=>speechMock.calls.at(-1).type),'cancel','Cancel obsolete selected item when filter changes');
    assert.equal(await detailPlay.innerText(),'Nghe nội dung');
    assert.equal(await detailPlay.count(),1);
    // Language toggles translate controls, not the research title or document language.
    await panel.locator('summary').click();
    await panel.getByRole('button',{name:'English (EN)'}).click();
    assert.equal(await p.locator('.taskbar [data-task="search"] span').innerText(),'Search');
    assert.equal(await p.locator('#reset-filters').innerText(),'Clear filters');
    assert.equal(await p.locator('#evidence option[value="all"]').innerText(),'All evidence levels');
    assert.equal(await p.locator('button.piece strong').innerText(),'Tứ Đại Oán');
    assert.equal(await p.locator('html').getAttribute('lang'),'vi');
    assert.match(await panel.innerText(),/research content remain in Vietnamese/);
    assert.equal(await p.locator('#result-count').innerText(),'1 / 20 matching works');
    await p.locator('#reset-filters').click();
    assert.equal(await p.locator('#result-count').innerText(),'20 / 20 matching works');
    await p.reload({waitUntil:'networkidle'});
    assert.equal(await p.locator('.taskbar [data-task="search"] span').innerText(),'Search');
    await p.goto(new URL('../../ly/01-ly-cay-bong/',BASE).toString(),{waitUntil:'networkidle'});
    const h1=await p.locator('h1').innerText();
    assert.equal(h1,'Lý cây bông');
    assert.equal(await p.locator('.taskbar [data-task="home"] span').innerText(),'Home');
    assert.equal(await p.locator('main>section .speech-actions').count(),await p.locator('main>section').count());
    // Voice selection is independent of UI language and exclusively local.
    await panel.locator('summary').click();
    await p.locator('#speech-language').selectOption('en');
    await p.locator('#speech-rate').selectOption('0.9');
    const pagePlay=panel.locator('[data-speech="play"]');
    await pagePlay.click();
    const first=await p.evaluate(()=>speechMock.calls.find(x=>x.type==='speak'));
    assert.equal(first.voice,'Mock local English');
    assert.equal(first.lang,'en-US');
    assert.equal(first.rate,0.9);
    assert.equal(first.local,true);
    assert.match(first.text,/Lý cây bông/);
    await panel.locator('[data-speech="stop"]').click();
    assert.equal(await p.evaluate(()=>speechMock.calls.at(-1).type),'cancel');
    assert.equal(await pagePlay.innerText(),'Listen');
    await panel.getByRole('button',{name:'Tiếng Việt (VI)'}).click();
    assert.equal(await p.locator('.taskbar [data-task="home"] span').innerText(),'Trang chủ');
    assert.equal(await p.evaluate(()=>localStorage.getItem('hai-dat-ui-language-v1')),null);
    // Check source-index rows: only descriptive text, not ending tokens or notation.
    await p.goto(new URL('../../bai/01-luu-thuy-truong/',BASE).toString(),{waitUntil:'networkidle'});
    await p.locator('#cau-01 summary').click();
    const phrase=p.locator('#cau-01');
    await phrase.evaluate(e=>{
      const body=e.querySelector('.body');
      const code=document.createElement('p');code.innerHTML='PRIVATE_TEST_MUSIC <code>PRIVATE_TEST_NOTE</code>';body.append(code);
      const lyric=document.createElement('p');lyric.className='lyrics';lyric.textContent='PRIVATE_TEST_LYRIC';body.append(lyric);
      const quote=document.createElement('blockquote');quote.textContent='PRIVATE_TEST_QUOTE';body.append(quote);
    });
    const phrasePlay=phrase.locator('[data-speech="play"]');
    await phrasePlay.click();
    const spoke=await p.evaluate(()=>{
      let n=0;while(speechMock.hasActive() && n++<100) speechMock.finish();
      return speechMock.calls.filter(x=>x.type==='speak').map(x=>x.text).join(' ');
    });
    assert.match(spoke,/Câu 01/);
    assert.match(spoke,/Chưa kiểm/);
    assert.doesNotMatch(spoke,/PRIVATE_TEST|Ký hiệu cuối dòng|Chữ kết ghi trong sổ V2/);
    assert.equal(await phrasePlay.innerText(),'Nghe nội dung');
    await panel.locator('summary').click();
    assert.match(await panel.locator('[role="status"]').innerText(),/Đã đọc hết mục/);
    // Voice list may arrive asynchronously. No local voice => no speech.
    await p.evaluate(()=>speechMock.setVoices([{name:'Remote only',lang:'vi-VN',localService:false}]));
    assert.equal(await phrasePlay.isDisabled(),true);
    assert.match(await panel.innerText(),/Chưa có giọng cục bộ/);
    await p.evaluate(()=>speechMock.setVoices([{name:'Device',lang:'vi-VN',localService:true}]));
    assert.equal(await phrasePlay.isEnabled(),true);
    await phrasePlay.click();
    await phrase.locator('summary').click();
    await p.waitForFunction(()=>speechMock.calls.at(-1).type==='cancel');
    assert.equal(await p.evaluate(()=>speechMock.calls.at(-1).type),'cancel');
    for (const width of [360,390,768,1366]) {
      await p.setViewportSize({width,height:900});
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1), 'No horizontal overflow at '+width);
    }
    const controls=await p.evaluate(()=>[...document.querySelectorAll('.speech-actions [aria-controls]')].every(b=>!!document.getElementById(b.getAttribute('aria-controls'))));
    assert.equal(controls,true,'Read buttons reference real scopes');
    assert.deepEqual(errors,[]);
  } finally { await ctx.close(); }

  const unsupported=await browser.newContext();
  try {
    await unsupported.addInitScript(()=>{
      Object.defineProperty(window,'speechSynthesis',{configurable:true,value:undefined});
      Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}});
    });
    const p=await unsupported.newPage();
    await p.goto(new URL('../../ly/01-ly-cay-bong/',BASE).toString(),{waitUntil:'networkidle'});
    await p.locator('#hai-dat-listening summary').click();
    assert.match(await p.locator('#hai-dat-listening').innerText(),/không hỗ trợ đọc bằng Web Speech/);
    assert.equal(await p.locator('#hai-dat-listening [data-speech="play"]').isDisabled(),true);
    await p.getByRole('button',{name:'English (EN)'}).click();
    assert.equal(await p.locator('.taskbar [data-task="home"] span').innerText(),'Home');
    assert.equal(await p.locator('h1').innerText(),'Lý cây bông');
  } finally {await unsupported.close();}
  console.log('PASS: local-only narration, keyboard, pause/resume/stop, dynamic cards, source metadata, VI/EN scope, device fallback and mobile');
};
