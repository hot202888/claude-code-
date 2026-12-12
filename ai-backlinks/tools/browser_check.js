// 方案A：用普通无头 Chromium 打开页面（不伪装、不处理验证码），记录渲染后的文字和表单情况。
// 用法: node browser_check.js items.json out.jsonl
const { chromium } = require('playwright');
const fs = require('fs');
const [,, inp, outp] = process.argv;
const items = JSON.parse(fs.readFileSync(inp, 'utf8'));
const done = new Set(fs.existsSync(outp) ? fs.readFileSync(outp, 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l).url + '|' + JSON.parse(l).src) : []);
(async () => {
  const browser = await chromium.launch();
  const queue = items.filter(i => !done.has(i.url + '|' + i.src));
  console.log('待检查', queue.length);
  let n = 0;
  async function worker() {
    const ctx = await browser.newContext();
    while (queue.length) {
      const it = queue.shift();
      const page = await ctx.newPage();
      const rec = { ...it };
      try {
        const resp = await page.goto(it.page.startsWith('http') ? it.page : 'https://' + it.page, { waitUntil: 'domcontentloaded', timeout: 30000 });
        rec.status = resp ? resp.status() : null;
        await page.waitForTimeout(6000); // 给脚本渲染时间
        rec.finalUrl = page.url();
        rec.title = await page.title();
        rec.text = (await page.evaluate(() => document.body ? document.body.innerText : '')).replace(/\s+/g, ' ').slice(0, 20000);
        rec.inputs = await page.evaluate(() => Array.from(document.querySelectorAll('input,textarea')).map(e => [e.type, e.name, e.id, e.placeholder].join(' ')).slice(0, 40));
        rec.iframes = await page.evaluate(() => Array.from(document.querySelectorAll('iframe')).map(f => f.src).filter(Boolean).slice(0, 10));
      } catch (e) { rec.error = String(e).slice(0, 200); }
      await page.close();
      fs.appendFileSync(outp, JSON.stringify(rec) + '\n');
      if (++n % 20 === 0) console.log(n);
      await new Promise(r => setTimeout(r, 2000));
    }
    await ctx.close();
  }
  await Promise.all([worker(), worker(), worker()]);
  await browser.close();
  console.log('完成');
})();
