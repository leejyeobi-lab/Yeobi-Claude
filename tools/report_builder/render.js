const { chromium } = require('playwright');
(async () => {
  const [,, html, pdf] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1123, height: 794 }, deviceScaleFactor: 1 });
  await p.goto('file://' + html, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const issues = await p.evaluate(() => [...document.querySelectorAll('.pg')].map((pg, i) => {
    const c = pg.querySelector('.content'); if (!c) return null;
    const ftr = pg.querySelector('.ftr').getBoundingClientRect();
    let maxB = 0; c.querySelectorAll('*').forEach(e => { const r = e.getBoundingClientRect(); if (r.height) maxB = Math.max(maxB, r.bottom); });
    return maxB > ftr.top - 2 ? `page ${i+1} overflow by ${(maxB - ftr.top).toFixed(0)}px` : null; }).filter(Boolean));
  console.log(issues.length ? issues.join('\n') : 'no overflow');
  await p.pdf({ path: pdf, width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
  await b.close();
})();
