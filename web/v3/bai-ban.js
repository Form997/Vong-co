/* Static catalogue: progressive enhancement; all 72 entries are readable without JS. */
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const rows = [...document.querySelectorAll("#bb-entries .entry")];
  const query = $("bb-query"), group = $("bb-group"), level = $("bb-level"), size = $("bb-size");
  if (!rows.length || !query || !group || !level || !size) return;
  const fold = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi,"d").toLowerCase().trim();
  const indexed = rows.map(row => [row, fold(row.dataset.search)]);
  const valid = (select, value, fallback="") => Array.from(select.options).some(o => o.value === value) ? value : fallback;
  let page = 1;
  const filtered = () => indexed.filter(([row, text]) => (!group.value || row.dataset.group === group.value) &&
    (!level.value || row.dataset.level === level.value) && fold(query.value).split(/\s+/).every(word => text.includes(word))).map(([row]) => row);
  function writeURL(clearHash=false) {
    const url = new URL(location.href);
    for (const [k,v] of Object.entries({q:query.value.trim(),group:group.value,evidence:level.value,size:size.value==="12"?"":size.value,page:page===1?"":String(page)})) {
      if (v) url.searchParams.set(k,v); else url.searchParams.delete(k);
    }
    if (clearHash && /^#72-/.test(url.hash)) url.hash="";
    history.replaceState(null,"",url);
  }
  function render({save=false,clearHash=false}={}) {
    const matches = filtered();
    const limit = size.value === "all" ? Math.max(1,matches.length) : Number(size.value);
    const pages = Math.max(1,Math.ceil(matches.length/limit));
    page=Math.min(pages,Math.max(1,page));
    const visible = new Set(matches.slice((page-1)*limit,page*limit));
    rows.forEach(row=>{row.hidden=!visible.has(row);});
    $("bb-count").textContent = `${matches.length} / ${rows.length} vị trí`;
    $("bb-empty").hidden = matches.length!==0;
    $("bb-pagination").hidden = pages<=1;
    $("bb-page").textContent = `Trang ${page} / ${pages}`;
    $("bb-prev").disabled = page===1;
    $("bb-next").disabled = page===pages;
    if(save) writeURL(clearHash);
  }
  function restore() {
    const p=new URL(location.href).searchParams;
    query.value=(p.get("q")||"").slice(0,150);
    group.value=valid(group,p.get("group"));
    level.value=valid(level,p.get("evidence"));
    size.value=valid(size,p.get("size"),"12");
    page=/^[1-9]\d{0,3}$/.test(p.get("page")||"")?Number(p.get("page")):1;
    const id=location.hash.slice(1);
    const target=rows.find(r=>r.id===id);
    if(target) {
      if(!filtered().includes(target)){query.value="";group.value="";level.value="";}
      if(size.value!=="all")page=Math.floor(filtered().indexOf(target)/Number(size.value))+1;
      render({save:true});
      requestAnimationFrame(()=>target.scrollIntoView({block:"start"}));
    }else render();
  }
  $("bb-filters").hidden=false;
  $("bb-size-label").hidden=false;
  restore();
  const resetPage=()=>{page=1;render({save:true,clearHash:true});};
  query.addEventListener("input",resetPage);group.addEventListener("change",resetPage);
  level.addEventListener("change",resetPage);size.addEventListener("change",resetPage);
  $("bb-reset").addEventListener("click",()=>{query.value="";group.value="";level.value="";size.value="12";resetPage();query.focus();});
  $("bb-prev").addEventListener("click",()=>{page--;render({save:true,clearHash:true});});
  $("bb-next").addEventListener("click",()=>{page++;render({save:true,clearHash:true});});
  window.addEventListener("popstate",restore);
  window.addEventListener("hashchange",()=>{if(/^#72-/.test(location.hash))restore();});
})();
