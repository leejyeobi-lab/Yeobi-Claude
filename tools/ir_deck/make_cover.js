// 표지·마무리 배경 이미지(1920x1080 PNG): 딥 틸 그라데이션 + 빛 번짐 + 점으로 그린 DNA 이중나선(PN·PDRN 모티프)
// 실행: node make_cover.js <출력폴더>
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const OUT = process.argv[2] || ".";
const W = 1920, H = 1080;

function helix({ x0, y0, x1, y1, turns, amp, n, gold }) {
  const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy);
  const ux = dx / L, uy = dy / L, px = -uy, py = ux; // 축 방향, 수직 방향
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, ph = t * turns * 2 * Math.PI;
    const ax = x0 + dx * t, ay = y0 + dy * t;
    const taper = Math.sin(Math.PI * Math.min(1, t * 1.15)) ** 0.6; // 양 끝은 가늘게
    for (const s of [0, Math.PI]) {
      const off = Math.sin(ph + s) * amp * taper, depth = Math.cos(ph + s); // -1(뒤) ~ 1(앞)
      const x = ax + px * off, y = ay + py * off;
      const r = 3.2 + 3.6 * (depth + 1) / 2;
      const op = 0.18 + 0.62 * (depth + 1) / 2;
      const isGold = gold.includes(i) && s === 0;
      out.push({ x, y, r: isGold ? r + 2.5 : r, op: isGold ? 0.95 : op, c: isGold ? "#D8BC7E" : "#CFE4DE", d: depth });
    }
    if (i % 2 === 0) { // 염기쌍 가로대
      const a = Math.sin(ph) * amp * taper, b = Math.sin(ph + Math.PI) * amp * taper;
      out.push({ line: [ax + px * a, ay + py * a, ax + px * b, ay + py * b], op: 0.10 });
    }
  }
  return out;
}

function svg() {
  const parts = [];
  parts.push(`<defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0B2E30"/><stop offset="0.55" stop-color="#0F3D3E"/><stop offset="1" stop-color="#145150"/></linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#5E9C8F" stop-opacity="0.45"/><stop offset="1" stop-color="#5E9C8F" stop-opacity="0"/></radialGradient>
    <radialGradient id="gold" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#C8A96A" stop-opacity="0.30"/><stop offset="1" stop-color="#C8A96A" stop-opacity="0"/></radialGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="1.2"/></filter>
  </defs>`);
  parts.push(`<rect width="${W}" height="${H}" fill="url(#bg)"/>`);
  parts.push(`<circle cx="1420" cy="470" r="620" fill="url(#glow)"/>`);
  parts.push(`<circle cx="1560" cy="300" r="260" fill="url(#gold)"/>`);
  // 얇은 동심원 (세포·확산 느낌)
  [300, 420, 560].forEach((r, i) => parts.push(`<circle cx="1420" cy="470" r="${r}" fill="none" stroke="#CFE4DE" stroke-opacity="${0.07 - i * 0.015}" stroke-width="1.2"/>`));
  const pts = helix({ x0: 860, y0: 1120, x1: 1980, y1: -60, turns: 3.2, amp: 120, n: 120, gold: [52, 54, 56, 58, 60, 62, 64] });
  pts.filter((p) => p.line).forEach((p) => parts.push(`<line x1="${p.line[0]}" y1="${p.line[1]}" x2="${p.line[2]}" y2="${p.line[3]}" stroke="#CFE4DE" stroke-opacity="${p.op}" stroke-width="1.4"/>`));
  pts.filter((p) => !p.line).sort((a, b) => a.d - b.d).forEach((p) =>
    parts.push(`<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="${p.r.toFixed(1)}" fill="${p.c}" fill-opacity="${p.op.toFixed(2)}"${p.d < -0.3 ? ' filter="url(#soft)"' : ""}/>`));
  // 미세 입자
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 160; i++) parts.push(`<circle cx="${(rnd() * W).toFixed(0)}" cy="${(rnd() * H).toFixed(0)}" r="${(0.6 + rnd() * 1.4).toFixed(1)}" fill="#CFE4DE" fill-opacity="${(0.05 + rnd() * 0.15).toFixed(2)}"/>`);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${parts.join("")}</svg>`;
}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: W, height: H } });
  await p.setContent(`<html><body style="margin:0">${svg()}</body></html>`);
  await p.screenshot({ path: path.join(OUT, "cover_bg.jpg"), type: "jpeg", quality: 92 });
  await b.close();
  console.log("saved", path.join(OUT, "cover_bg.jpg"), fs.statSync(path.join(OUT, "cover_bg.jpg")).size);
})();
