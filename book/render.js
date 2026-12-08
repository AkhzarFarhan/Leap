// Usage: node render.js [a4|a5] [shots=1,2,5] [pdf]   (A4 is the default)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const args = process.argv.slice(2);
  const a4 = !args.includes('a5');
  const shotArg = args.find(a => a.startsWith('shots='));
  const shots = shotArg ? shotArg.slice(6).split(',').map(Number) : [];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1300, height: 1000 }, deviceScaleFactor: 1 });
  const errs = [];
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text()); });
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  const url = 'file://' + path.resolve(__dirname, 'the-cpp-leap.html') + (a4 ? '' : '#a5');
  const t0 = Date.now();
  await page.goto(url);
  await page.waitForSelector('body[data-done="1"]', { timeout: 180000 });
  const secs = ((Date.now() - t0) / 1000).toFixed(1);
  const info = await page.evaluate(() => {
    const pages = [...document.querySelectorAll('.pagedjs_page')];
    const over = [];
    pages.forEach((p, i) => {
      const area = p.querySelector('.pagedjs_page_content');
      if (!area) return;
      const ar = area.getBoundingClientRect();
      p.querySelectorAll('pre, table, svg, figure, .box, p, li, h1, h2, h3').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.right > ar.right + 1.5 || el.scrollWidth > el.clientWidth + 1 && el.tagName === 'PRE')
          over.push(`p${i + 1} ${el.tagName}.${el.className} right+${(r.right - ar.right).toFixed(1)} "${(el.textContent || '').slice(0, 50)}"`);
        if (r.bottom > ar.bottom + 2 && el.tagName !== 'P' && el.tagName !== 'LI')
          over.push(`p${i + 1} ${el.tagName} bottom+${(r.bottom - ar.bottom).toFixed(1)} "${(el.textContent || '').slice(0, 40)}"`);
      });
    });
    const toc = [...document.querySelectorAll('.toc li a')].map(a => {
      const t = a.querySelector('.t').textContent.trim();
      const af = getComputedStyle(a, '::after').content;
      return t.slice(0, 40) + ' => ' + af;
    });
    const heads = pages.map((p, i) => {
      const tl = p.querySelector('.pagedjs_margin-top-left .pagedjs_margin-content, .pagedjs_margin-top-left');
      const tr = p.querySelector('.pagedjs_margin-top-right');
      const bl = p.querySelector('.pagedjs_margin-bottom-left');
      const br = p.querySelector('.pagedjs_margin-bottom-right');
      const g = (el) => el ? getComputedStyle(el.querySelector('.pagedjs_margin-content') || el, '::after').content : '';
      return `${i + 1}: [${g(tl)}|${g(tr)}] [${g(bl)}|${g(br)}] ${p.className.replace(/pagedjs_/g, '').slice(0, 70)}`;
    });
    const figs = [...document.querySelectorAll('figure')].map(f => (pages.indexOf(f.closest('.pagedjs_page')) + 1) + ':' + (f.querySelector('figcaption b') || {textContent:'-'}).textContent);
    const blanks = pages.filter(p => p.classList.contains('pagedjs_blank_page')).length;
    return { n: pages.length, over, toc, heads, blanks, figs };
  });
  console.log(`pages=${info.n} blanks=${info.blanks} time=${secs}s`);
  console.log('errors:', errs.slice(0, 10).join('\n'));
  console.log('overflow:', info.over.length);
  info.over.slice(0, 40).forEach(o => console.log('  ' + o));
  if (args.includes('figs')) console.log(info.figs.join('  '));
  if (args.includes('toc')) info.toc.forEach(t => console.log('  ' + t));
  if (args.includes('heads')) info.heads.forEach(h => console.log('  ' + h));
  for (const n of shots) {
    const el = (await page.$$('.pagedjs_page'))[n - 1];
    if (el) await el.screenshot({ path: path.resolve(__dirname, `shots/p${n}${a4 ? '-a4' : ''}.png`) });
  }
  const fa = args.find(a => a.startsWith('figshots='));
  if (fa) {
    const want = fa.slice(9).split(',');
    const figs = await page.$$('figure');
    for (const f of figs) {
      const cap = await f.evaluate(el => (el.querySelector('figcaption b') || {textContent: ''}).textContent.replace('Figure ', ''));
      if (want.some(w => cap.startsWith(w))) await f.screenshot({ path: path.resolve(__dirname, `shots/fig-${cap}.png`) });
    }
  }
  if (args.includes('pdf')) {
    await page.emulateMedia({ media: 'print' });
    await page.pdf({ path: path.resolve(__dirname, 'test.pdf'), preferCSSPageSize: true, printBackground: true });
  }
  await browser.close();
})();
