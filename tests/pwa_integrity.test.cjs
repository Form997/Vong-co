"use strict";
const test=require("node:test"), assert=require("node:assert/strict"), fs=require("node:fs"), vm=require("node:vm"), {webcrypto,createHash}=require("node:crypto");
const root="https://example.test/Vong-co/", rev="a".repeat(64), path="data/v3/catalog.json";
const contents='{"verified":true}';
const sha=createHash("sha256").update(contents).digest("hex");
const script=fs.readFileSync("web/v3/pwa/service-worker.js","utf8").replace("__HAI_DAT_REVISION__",rev).replace("__HAI_DAT_PATHS__",JSON.stringify([path]));
async function install({tampered=false,wrongRevision=false}={}){
 let events={},deleted=[],stored=[],activated=false,promise,fetches=[];
 const cache={put:async(url,response)=>stored.push(url)};
 vm.runInNewContext(script,{
   self:{registration:{scope:root},addEventListener:(name,fn)=>events[name]=fn,skipWaiting:()=>{activated=true;}},
   URL,Map,Promise,Response,crypto:webcrypto,Uint8Array,
   caches:{open:async()=>cache,delete:async name=>deleted.push(name)},
   fetch:async(url,opts)=>{
     url=String(url);fetches.push(url);
     assert.ok(url.startsWith(root));assert.equal(opts.credentials,"omit");
     if(url.endsWith("pwa-precache.json"))return new Response(JSON.stringify({version:wrongRevision?"b".repeat(64):rev,files:{[path]:sha}}));
     return new Response(tampered?contents+"\n":contents);
   }
 });
 events.install({waitUntil:p=>promise=p});
 let error;try{await promise;}catch(e){error=e;}
 return {deleted,stored,activated,error,fetches};
}
test("verified snapshot installs; tampered content never activates",async()=>{
 const valid=await install();assert.equal(valid.activated,true);assert.equal(valid.stored.length,1);assert.equal(valid.error,undefined);
 const bad=await install({tampered:true});assert.equal(bad.activated,false);assert.ok(bad.error);assert.equal(bad.stored.length,0);assert.equal(bad.deleted.length,1);
});
test("mixed deployment revision is rejected before data is fetched",async()=>{
 const bad=await install({wrongRevision:true});assert.equal(bad.activated,false);assert.ok(bad.error);assert.equal(bad.fetches.length,1);
});
