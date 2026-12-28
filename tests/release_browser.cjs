const assert = require("node:assert/strict");
module.exports = async (browser, base) => {
  const page = await browser.newPage({viewport:{width:360,height:800}});
  const root = new URL("../../",base);
  try {
    await page.goto(base,{waitUntil:"networkidle"});
    await page.locator(".hero-actions a[href='../../phien-ban/']").click();
    await page.locator("#check-release").waitFor();
    await page.waitForFunction(() => document.querySelector("#release-status").textContent.includes("bản mới nhất"));
    assert.ok(await page.locator("#release-current").innerText().then(s=>/^[a-f0-9]{12}$/.test(s)));
    await page.locator("#check-release").click();
    await page.waitForFunction(() => document.querySelector("#release-status").textContent.includes("bản mới nhất"));
    await page.locator('a[href="#tinh-nang"]').click();
    assert.equal(new URL(page.url()).hash,"#tinh-nang");
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=document.documentElement.clientWidth+1));
    await page.screenshot({path:"browser-evidence/release-mobile.png",fullPage:true});
    const previous=page.locator("#previous-release");
    if (await previous.count()) {
      await previous.click();
      await page.waitForURL(url=>url.pathname.includes("/luu-tru/2026-12-28-phien-ban/web/v3/"));
      await page.waitForSelector("button.piece");
      assert.equal(await page.locator("button.piece").count(),20);
      assert.match(await page.locator('aside[aria-label="Bản lưu trữ"]').innerText(),/Chỉ xem/);
      assert.equal(await page.locator('meta[name="hai-dat-revision"]').getAttribute("content"),"98ac7ef8291c82d5ea3a42626d593a904272a9ca256bf5690f36d7c2ccefaa77");
      await page.locator(".hero-actions a[href='../../dien-xuong/']").click();
      await page.waitForURL(url=>url.pathname.includes("/luu-tru/2026-12-28-phien-ban/dien-xuong/"));
      await page.locator('aside[aria-label="Bản lưu trữ"] a').click();
      await page.waitForURL(url=>url.pathname===new URL("phien-ban/",root).pathname);
    }
    // Confirm manual availability is shown rather than forcing an unsolicited reload.
    const newVersion="b".repeat(64);
    let calls=0;
    await page.route("**/site-version.json",async route=>{
      calls++;
      await route.fulfill({status:200,contentType:"application/json",body:JSON.stringify({version:newVersion})});
    });
    await page.goto(new URL("phien-ban/",root).href,{waitUntil:"networkidle"});
    await page.waitForFunction(()=>document.querySelector("#release-status").textContent.includes("Có bản mới"));
    assert.equal(new URL(page.url()).searchParams.has("hai_dat_version"),false);
    await page.locator("#check-release").click();
    await page.waitForURL(url=>url.searchParams.get("hai_dat_version")===newVersion);
    await page.waitForLoadState("networkidle");
    assert.ok(calls>=2);
    // Stale cache remains readable, and a further attempt is bounded.
    await page.locator("#check-release").click();
    await page.waitForFunction(()=>document.querySelector("#release-status").textContent.includes("bản cũ"));
    console.log("PASS: release center, mobile, explicit update, bounded retry, read-only archive");
  } finally {await page.close();}
};
