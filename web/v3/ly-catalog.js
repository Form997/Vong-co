(() => {
  "use strict";
  const controls = document.getElementById("ly-filters");
  if (!controls) return;
  const get = id => document.getElementById(id);
  const q = get("ly-query"), zone = get("ly-zone"), level = get("ly-level");
  const size = get("ly-size"), pagination = get("ly-pagination");
  const rows = Array.from(document.querySelectorAll("#danh-muc tbody tr"));
  const normalize = s => s.normalize("NFD").replace(/\p{M}/gu, "").replace(/đ/gi, "d").toLowerCase().trim();
  const searchable = rows.map(row => normalize(row.textContent));
  let page = 1;
  const safeOption = (select,value,fallback="") => [...select.options].some(option=>option.value===value)?value:fallback;
  function restore() {
    const params=new URLSearchParams(location.search);
    q.value=(params.get("q")||"").slice(0,150);
    zone.value=safeOption(zone,params.get("zone"));
    level.value=safeOption(level,params.get("level"));
    size.value=safeOption(size,params.get("size"),"24");
    const requested=Number(params.get("page"));
    page=Number.isInteger(requested)&&requested>0?requested:1;
  }
  function update({target=null,save=true}={}) {
    const terms = normalize(q.value).split(/\s+/).filter(Boolean);
    const matched=rows.filter((row,i)=>terms.every(term=>searchable[i].includes(term))&&(!zone.value||row.dataset.zone===zone.value)&&(!level.value||row.dataset.level===level.value));
    const limit=size.value==="all"?Math.max(1,matched.length):Number(size.value);
    if(target&&matched.includes(target)) page=Math.floor(matched.indexOf(target)/limit)+1;
    const pages=Math.max(1,Math.ceil(matched.length/limit));
    page=Math.max(1,Math.min(page,pages));
    const shown=new Set(matched.slice((page-1)*limit,page*limit));
    rows.forEach(row=>{row.hidden=!shown.has(row);});
    get("ly-count").textContent=matched.length+" / "+rows.length+" mục";
    get("ly-empty").hidden=matched.length!==0;
    pagination.hidden=pages<=1;
    get("ly-page").textContent="Trang "+page+" / "+pages+" · "+(matched.length?((page-1)*limit+1)+"–"+Math.min(page*limit,matched.length):"0")+" mục";
    get("ly-prev").disabled=page<=1;
    get("ly-next").disabled=page>=pages;
    if(save) {
      const url=new URL(location.href);
      for(const [key,value,defaultValue] of [["q",q.value.trim(),""],["zone",zone.value,""],["level",level.value,""],["size",size.value,"24"],["page",String(page),"1"]]){
        if(value===defaultValue)url.searchParams.delete(key);else url.searchParams.set(key,value);
      }
      history.replaceState(null,"",url);
    }
  }
  function clearRowHash() {
    if(rows.some(row=>"#"+row.id===location.hash)){
      const url=new URL(location.href);url.hash="";history.replaceState(null,"",url);
    }
  }
  const filtersChanged=()=>{clearRowHash();page=1;update();};
  q.addEventListener("input",filtersChanged);
  zone.addEventListener("change",filtersChanged);
  level.addEventListener("change",filtersChanged);
  size.addEventListener("change",filtersChanged);
  get("ly-reset").addEventListener("click",()=>{q.value=zone.value=level.value="";filtersChanged();q.focus();});
  function changePage(delta){
    clearRowHash();page+=delta;update();
    get("ly-count").setAttribute("tabindex","-1");
    get("ly-count").focus({preventScroll:true});
    get("danh-muc").scrollIntoView({block:"start"});
  }
  get("ly-prev").addEventListener("click",()=>changePage(-1));
  get("ly-next").addEventListener("click",()=>changePage(1));
  function revealHash(){
    const target=rows.find(row=>"#"+row.id===location.hash);
    if(!target)return false;
    const i=rows.indexOf(target),terms=normalize(q.value).split(/\s+/).filter(Boolean);
    if(!terms.every(term=>searchable[i].includes(term))||(zone.value&&zone.value!==target.dataset.zone)||(level.value&&level.value!==target.dataset.level))q.value=zone.value=level.value="";
    update({target});
    requestAnimationFrame(()=>target.scrollIntoView({block:"start"}));
    return true;
  }
  window.addEventListener("hashchange",revealHash);
  window.addEventListener("popstate",()=>{restore();if(!revealHash())update({save:false});});
  controls.hidden=false;get("ly-size-label").hidden=false;restore();
  if(!revealHash())update();
})();
