/* HAI ĐẤT: tự nhận bản website đã triển khai, không tải mã ngoài. */
(() => {
  "use strict";
  const script = document.currentScript;
  const meta = document.querySelector('meta[name="hai-dat-revision"]');
  const current = meta && meta.content;
  const isRevision = value => typeof value === "string" && /^[a-f0-9]{64}$/.test(value);
  if (!script || !script.src || !isRevision(current)) return;

  // Mã bản dựng website để người đọc biết trang đang mở; không phải số phiên bản học liệu.
  const footer = document.querySelector("footer");
  if (footer) {
    const label = document.createElement("p");
    label.className = "website-revision";
    label.textContent = "Mã bản website: " + current.slice(0, 12);
    (footer.querySelector(".container") || footer).append(label);
  }

  let manifest;
  try {
    const scriptUrl = new URL(script.src, window.location.href);
    // Chỉ tin manifest cùng nguồn với trang, kể cả khi thẻ script bị sửa.
    if (scriptUrl.origin !== window.location.origin) return;
    manifest = new URL("../../site-version.json", scriptUrl);
  } catch (_) {
    return;
  }

  const marker = "hai_dat_version";
  const button = document.querySelector("#check-release");
  const status = document.querySelector("#release-status");
  const currentLabel = document.querySelector("#release-current");
  if (currentLabel) currentLabel.textContent = current.slice(0, 12);
  const say = message => { if (status) status.textContent = message; };
  let checking = false;
  async function check(manual = false) {
    if (checking || document.visibilityState === "hidden") return;
    checking = true;
    if (manual && button) { button.disabled = true; say("Đang kiểm tra bản mới…"); }
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 10_000);
    try {
      const response = await fetch(manifest.href, {cache: "no-store", redirect: "error", signal: controller.signal});
      if (!response.ok) throw new Error("unavailable");
      const data = await response.json();
      if (!data || !isRevision(data.version)) throw new Error("invalid");
      if (data.version === current) { say("Bạn đang sử dụng bản mới nhất."); return; }
      // Trung tâm phiên bản báo có bản mới, chỉ chuyển khi người đọc chọn cập nhật.
      if (button && !manual) { say("Có bản mới. Bấm Kiểm tra & cập nhật để mở."); return; }
      const next = new URL(window.location.href);
      // Nếu CDN vẫn trả HTML cũ, chỉ tải lại một lần cho mã phiên bản này.
      // Tham số cũng phá cache HTML và URL API vẫn giữ những tham số khác và hash.
      if (next.searchParams.get(marker) === data.version) {
        say("Máy chủ vẫn đang trả bản cũ. Vui lòng thử lại sau.");
        return;
      }
      next.searchParams.set(marker, data.version);
      window.location.replace(next.href);
    } catch (_) {
      say("Chưa kiểm tra được phiên bản. Giữ nguyên trang đang đọc và thử lại sau.");
    } finally {
      window.clearTimeout(timeout);
      checking = false;
      if (button) button.disabled = false;
    }
  }
  if (button) {
    button.hidden = false;
    button.addEventListener("click", () => void check(true));
  }
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") void check();
  });
  window.setInterval(() => void check(), 60_000);
  void check();
})();

