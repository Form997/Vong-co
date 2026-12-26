(() => {
  "use strict";
  const controls = document.getElementById("ly-filters");
  if (!controls) return;
  const q = document.getElementById("ly-query");
  const zone = document.getElementById("ly-zone");
  const level = document.getElementById("ly-level");
  const rows = Array.from(document.querySelectorAll("#danh-muc tbody tr"));
  const normalize = s => s.normalize("NFD").replace(/\p{M}/gu, "").replace(/đ/gi, "d").toLowerCase().trim();
  const searchable = rows.map(row => normalize(row.textContent));
  function update() {
    const terms = normalize(q.value).split(/\s+/).filter(Boolean);
    let count = 0;
    rows.forEach((row, i) => {
      const visible = terms.every(term => searchable[i].includes(term)) && (!zone.value || row.dataset.zone === zone.value) && (!level.value || row.dataset.level === level.value);
      row.hidden = !visible;
      if (visible) count++;
    });
    document.getElementById("ly-count").textContent = count + " / " + rows.length + " mục";
    document.getElementById("ly-empty").hidden = count !== 0;
  }
  q.addEventListener("input", update);
  zone.addEventListener("change", update);
  level.addEventListener("change", update);
  document.getElementById("ly-reset").addEventListener("click", () => {
    q.value = zone.value = level.value = "";
    update();
    q.focus();
  });
  controls.hidden = false;
  update();
})();
