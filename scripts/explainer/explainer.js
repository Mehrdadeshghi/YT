// Illustrated 16:9 explainer (Wiki Roulette long-form, owner 03.12.2026: "Inhalte wie Simplicissimus"): calm drawn illustrations
// (Figma), slow camera moves and crossfades, plus overlays that carry the facts: big numbers, quotes, labels, bars, donut, chapter titles,
// a small source line. No burned-in captions (long-form). Data: episodes/<ep>.json → "comic" (dir, shots, events, end). Pure function of t.
const q = new URLSearchParams(location.search), W = +(q.get('w') || 960), H = +(q.get('h') || 540), X = 1920, Y = 1080;
const cv = document.getElementById('cv'), o = cv.getContext('2d'); cv.width = X; cv.height = Y; cv.style.width = W + 'px'; cv.style.height = H + 'px';
const D = await (await fetch(q.get('ev'))).json(), EV = D.ev, END = D.dur, C = D.comic;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => { const u = clamp((x - a) / (b - a)); return u * u * (3 - 2 * u); }, lerp = (a, b, u) => a + (b - a) * u;
const hash = n => { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); };
const T = x => { if (typeof x === 'number') return x; if (x === 'end') return END; const m = /^([a-z0-9_]+)([+-][\d.]+)?$/i.exec(x); if (!m || EV[m[1]] === undefined) throw new Error('unknown time ' + x); return EV[m[1]] + (+m[2] || 0); };
// "vid": an animated clip (Wan 2.2 on Kaggle, landscape) instead of a still; plays at s.rate from s.vstart and holds its last frame (owner 08.12.2026: more motion)
const VID = {}; await Promise.all([...new Set(C.shots.filter(s => s.vid).map(s => s.vid))].map(f => new Promise((r, j) => { const v = document.createElement('video'); v.muted = true; v.preload = 'auto'; v.playsInline = true; v.addEventListener('loadeddata', () => { VID[f] = v; r(); }, { once: true }); v.addEventListener('error', () => j(new Error('missing ' + f)), { once: true }); v.src = '/' + C.dir + '/' + f; })));
async function vidFrame(v, ct) { ct = Math.min(Math.max(0, ct), v.duration - .04); if (Math.abs(v.currentTime - ct) < 1e-4 && v.readyState >= 2) return; await new Promise(r => { v.addEventListener('seeked', r, { once: true }); v.currentTime = ct; }); if (v.requestVideoFrameCallback) await new Promise(r => { let d = false; v.requestVideoFrameCallback(() => { d = true; r(); }); setTimeout(() => { if (!d) r(); }, 150); }); }
const IMG = {}; await Promise.all([...new Set(C.shots.filter(s => s.img).map(s => s.img))].map(f => new Promise((r, j) => { const im = new Image(); im.onload = () => { IMG[f] = im; r(); }; im.onerror = () => j(new Error('missing ' + f)); im.src = '/' + C.dir + '/' + f; })));
const SH = C.shots.map(s => ({ ...s, t0: T(s.from) })).sort((a, b) => a.t0 - b.t0); /* shots play in time order, whatever order the list has */ for (let i = 0; i < SH.length; i++) SH[i].t1 = i + 1 < SH.length ? SH[i + 1].t0 : END + .5;
const XF = .7;   // crossfade seconds
async function drawImg(s, t, a) {
  if (s.vid) await vidFrame(VID[s.vid], (t - s.t0) * (s.rate || 1) + (s.vstart || 0));
  const im = s.vid ? { width: VID[s.vid].videoWidth, height: VID[s.vid].videoHeight, el: VID[s.vid] } : IMG[s.img], u = ss(s.t0, s.t1 + XF, t), z = lerp(...(s.zoom || [1.02, 1.1]), u), f = s.focus || [[.5, .5], [.5, .5]], fx = lerp(f[0][0], f[1][0], u), fy = lerp(f[0][1], f[1][1], u);
  const k = Math.max(X / im.width, Y / im.height) * z, w = im.width * k, h = im.height * k, x = clamp(X / 2 - fx * w, X - w, 0), y = clamp(Y / 2 - fy * h, Y - h, 0);
  o.globalAlpha = a; o.drawImage(im.el || im, x, y, w, h); o.globalAlpha = 1;
}
const AMBER = C.accent || '#ffc857', INK = 'rgba(10,14,30,.82)', DOKU = C.look === 'doku';   // doku (#243, docs/style-simplicissimus.md): no boxes, thin caps, one red accent, credit line bottom left
function panel(x, y, w, h, a) { o.globalAlpha = a; o.fillStyle = INK; o.beginPath(); o.roundRect(x, y, w, h, 26); o.fill(); }
function wrap(txt, maxW) { const out = []; let line = ''; for (const wd of txt.split(' ')) { if (line && o.measureText(line + ' ' + wd).width > maxW) { out.push(line); line = wd; } else line = line ? line + ' ' + wd : wd; } if (line) out.push(line); return out; }
function overlay(g, t) {
  const t0 = T(g.at), t1 = g.until !== undefined ? T(g.until) : null, a = ss(t0, t0 + .45, t) * (t1 === null ? 1 : 1 - ss(t1, t1 + .4, t)); if (!(a > 0)) return;   // no 'until' = stays
  const dy = (1 - ss(t0, t0 + .5, t)) * 24; o.save(); o.translate(0, dy); o.textBaseline = 'alphabetic';
  if (DOKU && ['big', 'title', 'quote', 'label'].includes(g.type)) { doku(g, a, t0, t); o.restore(); return; }
  if (g.type === 'big') {               // big number + one line under it
    const left = g.side !== 'right', x0 = left ? 110 : X - 110 - 720; panel(x0, 300, 720, 330, a); o.globalAlpha = a; o.textAlign = 'left';
    o.font = `${g.size || 150}px AB`; o.fillStyle = AMBER; o.fillText(g.txt, x0 + 56, 470); o.font = '700 40px Inter'; o.fillStyle = '#eef1f7'; wrap(g.sub || '', 610).forEach((l, i) => o.fillText(l, x0 + 58, 545 + i * 50));
  } else if (g.type === 'title') {     // chapter card
    o.globalAlpha = a * .55; o.fillStyle = '#05070f'; o.fillRect(0, 0, X, Y); o.globalAlpha = a; o.textAlign = 'center'; o.font = '500 30px Mono'; o.fillStyle = AMBER; o.fillText(g.kicker || '', X / 2, 470); o.font = '96px AB'; o.fillStyle = '#fff'; o.fillText(g.txt, X / 2, 590);
  } else if (g.type === 'quote') {     // quotation card, bottom left
    o.font = 'italic 46px Serif'; const ls = wrap('“' + g.txt + '”', 1060), h = ls.length * 60 + 120; panel(110, Y - 150 - h, 1180, h, a); o.globalAlpha = a; o.textAlign = 'left'; o.fillStyle = '#fff';
    ls.forEach((l, i) => o.fillText(l, 160, Y - 150 - h + 80 + i * 60)); o.font = '500 28px Mono'; o.fillStyle = AMBER; o.fillText('— ' + (g.who || ''), 160, Y - 150 - 34);
  } else if (g.type === 'label') {     // small pill pointing at something
    o.font = '700 38px Inter'; const w = o.measureText(g.txt).width + 60, x = g.x * X - w / 2, y = g.y * Y - 40; panel(x, y, w, 80, a); o.globalAlpha = a; o.fillStyle = g.color || '#fff'; o.textAlign = 'center'; o.fillText(g.txt, g.x * X, y + 53);
  } else if (g.type === 'bars') {      // horizontal bars that grow
    const n = g.items.length, h = 120 + n * 110; panel(110, 220, 900, h, a); o.globalAlpha = a; o.textAlign = 'left'; o.font = '500 28px Mono'; o.fillStyle = AMBER; o.fillText(g.title || '', 160, 290);
    g.items.forEach(([lab, v, txt], i) => { const u = ss(t0 + .3 + i * .35, t0 + 1.3 + i * .35, t), y = 340 + i * 110, bw = 560 * v / g.max * u; o.font = '700 34px Inter'; o.fillStyle = '#eef1f7'; o.fillText(lab, 160, y + 12); o.fillStyle = i === (g.hi ?? -1) ? AMBER : '#7fb7c9'; o.fillRect(160, y + 30, bw, 34); o.fillStyle = '#fff'; o.fillText(u > .9 ? txt : '', 175 + bw, y + 60); });
  } else if (g.type === 'donut') {     // share of a whole
    const u = ss(t0 + .3, t0 + 1.8, t), cx = g.side === 'left' ? 520 : X - 520, cy = 520; panel(cx - 330, 170, 660, 720, a); o.globalAlpha = a;
    o.lineWidth = 64; o.strokeStyle = 'rgba(255,255,255,.14)'; o.beginPath(); o.arc(cx, cy, 200, 0, 7); o.stroke(); o.strokeStyle = AMBER; o.beginPath(); o.arc(cx, cy, 200, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * g.value / 100 * u); o.stroke();
    o.textAlign = 'center'; o.font = '92px AB'; o.fillStyle = '#fff'; o.fillText(g.txt, cx, cy + 32); o.font = '700 36px Inter'; o.fillStyle = '#eef1f7'; wrap(g.sub || '', 560).forEach((l, i) => o.fillText(l, cx, 800 + i * 46));
  } else if (g.type === 'src') {       // tiny source line, bottom right
    o.globalAlpha = a * .8; o.font = '500 22px Mono'; o.textAlign = 'right'; o.fillStyle = '#fff'; o.shadowColor = 'rgba(0,0,0,.9)'; o.shadowBlur = 8; o.fillText('Source: ' + g.txt, X - 60, Y - 40);
  }
  o.restore();
}
function doku(g, a, t0, t) {
  const sh = (b = 14) => { o.shadowColor = 'rgba(0,0,0,.85)'; o.shadowBlur = b; };
  o.globalAlpha = a; o.textAlign = 'left'; o.letterSpacing = '0px';
  if (g.type === 'label') {             // thin caps placed in the picture, a short red tick before it
    o.font = '500 32px Mono'; o.letterSpacing = '4px'; const w = o.measureText(g.txt).width, x = g.x * X - w / 2, y = g.y * Y;
    o.fillStyle = AMBER; o.fillRect(x - 34, y - 22, 18, 3); sh(); o.fillStyle = g.color && g.color !== '#ffc857' ? g.color : '#f2efe8'; o.fillText(g.txt, x, y - 8);
  } else if (g.type === 'title') {      // chapter / title card: dark veil, red mono kicker, serif line
    o.globalAlpha = a * .6; o.fillStyle = '#07080a'; o.fillRect(0, 0, X, Y); o.globalAlpha = a; o.textAlign = 'center';
    o.font = '500 30px Mono'; o.letterSpacing = '8px'; o.fillStyle = AMBER; o.fillText((g.kicker || '').toUpperCase(), X / 2, 470); o.letterSpacing = '0px';
    sh(24); o.font = '92px Serif'; o.fillStyle = '#f4f1ea'; o.fillText(g.txt, X / 2, 590);
  } else if (g.type === 'big') {        // number in serif, red rule, mono caption; no panel
    const left = g.side !== 'right', x0 = left ? 140 : X - 140 - 760; o.globalAlpha = a * .5;
    const gr = o.createLinearGradient(left ? 0 : X, 0, left ? 1100 : X - 1100, 0); gr.addColorStop(0, 'rgba(0,0,0,.85)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); o.fillStyle = gr; o.fillRect(0, 0, X, Y);
    o.globalAlpha = a; sh(20); o.font = `${g.size || 150}px Serif`; o.fillStyle = '#f4f1ea'; o.fillText(g.txt, x0, 500);
    o.shadowBlur = 0; o.fillStyle = AMBER; o.fillRect(x0 + 4, 535, 120 * ss(t0 + .2, t0 + .9, t), 4);
    o.font = '500 32px Mono'; o.letterSpacing = '3px'; o.fillStyle = '#d9d5cc'; sh(); wrap((g.sub || '').toUpperCase(), 720).forEach((l, i) => o.fillText(l, x0 + 4, 600 + i * 46));
  } else if (g.type === 'quote') {      // serif italic over a soft bottom gradient
    o.globalAlpha = a; const gr = o.createLinearGradient(0, Y, 0, Y - 520); gr.addColorStop(0, 'rgba(0,0,0,.85)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); o.fillStyle = gr; o.fillRect(0, Y - 520, X, 520);
    o.font = 'italic 50px Serif'; const ls = wrap('“' + g.txt + '”', 1300); sh(); o.fillStyle = '#f4f1ea'; ls.forEach((l, i) => o.fillText(l, 140, Y - 150 - (ls.length - 1 - i) * 64 - 40));
    o.font = '500 26px Mono'; o.letterSpacing = '3px'; o.fillStyle = AMBER; o.fillText('— ' + (g.who || '').toUpperCase(), 140, Y - 120);
  }
}
function credit(s, a) {                 // honest media label + source, bottom left (REAL PHOTO · FBI, 1962)
  if (!s.credit || !(a > 0)) return; o.save(); o.globalAlpha = a * .8; o.font = '500 20px Mono'; o.letterSpacing = '2px'; o.textAlign = 'left'; o.fillStyle = '#e8e4da';
  o.shadowColor = 'rgba(0,0,0,.9)'; o.shadowBlur = 8; o.fillText(s.credit.toUpperCase(), 56, Y - 44); o.restore();
}
window.seek = async function (t) {
  o.globalAlpha = 1; o.fillStyle = '#000'; o.fillRect(0, 0, X, Y);
  let i = SH.findIndex(s => t >= s.t0 && t < s.t1); if (i < 0) i = SH.length - 1; const s = SH[i], prev = SH[i - 1];
  if (prev && t < s.t0 + XF) await drawImg(prev, t, 1); await drawImg(s, t, prev ? ss(s.t0, s.t0 + XF, t) : 1);
  const v = o.createRadialGradient(X / 2, Y / 2, 520, X / 2, Y / 2, 1150); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.45)'); o.fillStyle = v; o.fillRect(0, 0, X, Y);
  const n = Math.floor(t * 12); for (let k = 0; k < 2200; k++) { o.fillStyle = hash(k + n * 3.1) > .5 ? 'rgba(255,255,255,.03)' : 'rgba(0,0,0,.05)'; o.fillRect(hash(k * 1.7 + n) * X, hash(k * 2.3 + n) * Y, 2, 2); }
  for (const sh of SH) if (t >= sh.t0 - 1 && t < sh.t1 + 1) for (const g of sh.fx || []) overlay({ ...g, until: g.until || (g.keep ? undefined : sh.t1 - .45) }, t);
  if (C.end) for (const g of C.end) overlay(g, t);
  if (DOKU) { const u = prev ? ss(s.t0, s.t0 + XF, t) : 1; if (prev && u < 1) credit(prev, 1 - u); credit(s, u * ss(s.t0, s.t0 + .6, t) * (1 - ss(s.t1 - .5, s.t1, t))); }
  const fade = ss(0, .4, t) * (1 - ss(END - .8, END, t)); if (fade < 1) { o.fillStyle = `rgba(0,0,0,${1 - fade})`; o.fillRect(0, 0, X, Y); }
};
window.END = END;
await Promise.all(['700 37px Inter', '500 23px Mono', '84px AB', 'italic 46px Serif', '92px Serif'].map(f => document.fonts.load(f)));
window.ready = true;
