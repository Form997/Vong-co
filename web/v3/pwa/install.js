(() => {
  "use strict";
  const script=document.currentScript;
  if(!script?.src) return;
  const root=new URL("../../../",script.src);
  if(root.origin!==location.origin) return;
  const install=document.querySelector("#install-app");
  const offline=document.querySelector("#offline-app");
  const status=document.querySelector("#app-status");
  const clear=document.querySelector("#clear-offline");
  const saveStatus=text=>{if(status)status.textContent=text;};
  let prompt;
  window.addEventListener("beforeinstallprompt",event=>{
    if(!install)return;
    event.preventDefault();prompt=event;install.hidden=false;
  });
  if(install) install.addEventListener("click",async()=>{
    if(!prompt)return;
    install.disabled=true;
    try{await prompt.prompt();const choice=await prompt.userChoice;saveStatus(choice.outcome==="accepted"?"Đã yêu cầu cài ứng dụng.":"Bạn có thể cài lại bất kỳ lúc nào.");}
    catch(_){saveStatus("Dùng menu trình duyệt để cài ứng dụng.");}
    finally{prompt=null;install.hidden=true;install.disabled=false;}
  });
  window.addEventListener("appinstalled",()=>{if(install)install.hidden=true;saveStatus("Ứng dụng đã được cài trên thiết bị.");});
  if(!offline)return;
  if(!("serviceWorker" in navigator)||!window.isSecureContext){
    saveStatus("Thiết bị/trình duyệt này không hỗ trợ lưu ngoại tuyến tại đây; vẫn đọc web bình thường.");return;
  }
  async function report(worker, expected=null){
    if(!worker)return false;
    return new Promise(resolve=>{
      const ch=new MessageChannel();
      const timer=setTimeout(()=>{ch.port1.close();resolve(false)},2000);
      ch.port1.onmessage=({data})=>{
        clearTimeout(timer);ch.port1.close();
        if(data?.ready&&/^[a-f0-9]{64}$/.test(data.revision)){
          saveStatus("Đã lưu bản đọc ngoại tuyến: "+data.revision.slice(0,12)+" · "+data.count+" tệp công khai.");
          resolve(!expected || expected===data.revision);
        }else resolve(false);
      };
      worker.postMessage("HAI_DAT_OFFLINE_STATUS",[ch.port2]);
    });
  }
  offline.hidden=false;
  if(clear){
    clear.hidden=false;
    clear.addEventListener("click",async()=>{
      clear.disabled=true;offline.disabled=true;
      try{
        const r=await navigator.serviceWorker.getRegistration(root.href);
        if(r&&r.scope===root.href)await r.unregister();
        const prefix="hai-dat-offline:"+root.href+":";
        for(const name of await caches.keys())if(name.startsWith(prefix))await caches.delete(name);
        saveStatus("Đã xóa bản đọc ngoại tuyến trên thiết bị này. Bạn có thể lưu lại khi cần.");
      }catch(_){saveStatus("Chưa xóa được bản lưu. Hãy xóa dữ liệu trang bằng trình duyệt.");}
      finally{clear.disabled=false;offline.disabled=false;}
    });
  }
  navigator.serviceWorker.getRegistration(root.href).then(r=>report(r?.active)).catch(()=>{});
  offline.addEventListener("click",async()=>{
    offline.disabled=true;if(clear)clear.disabled=true;saveStatus("Đang tải và kiểm tra gói dữ liệu công khai…");
    try{
      const r=await navigator.serviceWorker.register(new URL("service-worker.js",root),{scope:root.pathname,updateViaCache:"none"});
      if(r.active&&!r.installing&&!r.waiting) await r.update();
      const deadline=Date.now()+90_000;
      let ready=false;
      while(Date.now()<deadline){
        const expected=document.querySelector('meta[name="hai-dat-revision"]')?.content;
        if(r.active?.state==="activated" && !r.installing && !r.waiting && expected &&
           await report(r.active,expected)){ready=true;break;}
        if(!r.installing&&!r.waiting)break;
        await new Promise(resolve=>setTimeout(resolve,500));
      }
      if(!ready)saveStatus("Chưa lưu được bản mới. Kiểm tra mạng và thử lại; bản cũ nếu có vẫn dùng được.");
    }catch(_){saveStatus("Không thể lưu ngoại tuyến lúc này. Website vẫn hoạt động; hãy thử lại khi có mạng.");}
    finally{offline.disabled=false;if(clear)clear.disabled=false;}
  });
})();
