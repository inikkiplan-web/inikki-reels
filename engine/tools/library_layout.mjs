// A layout check for stage plans that needs no browser: a stand-in 2D canvas measures text with approximate font
// widths (glyph_widths.json), every frame of the plan is drawn, and the tool reports crashes, broken numbers, words on
// words (the runtime's own overlap test), words outside the safe zone or in the subtitle band for a quarter second or
// more, and library text too long for its room. It is a quick guard, not the render: the Make render's overlap check
// on real fonts stays the judge (AGENT.md 5.8).
//   node engine/tools/library_layout.mjs plan.json [more.json ...]       one line of JSON per plan
//   node engine/tools/library_layout.mjs --finishes plan.json            the same plan once in each library finish
import fs from 'fs';
import path from 'path';
import { pathToFileURL } from 'url';

const REPO = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const WID = JSON.parse(fs.readFileSync(new URL('./glyph_widths.json', import.meta.url)));
const STEP = Number(process.env.STEP || 0.1), FIN = process.argv.includes('--finishes');
const KIT_OF = { glass: 'royal', bold: 'paper', line: 'neon', print: 'noir' };   // the preview pairs each finish with a kit
const args = process.argv.slice(2).filter(a => a !== '--finishes').flatMap(f => FIN ? Object.keys(KIT_OF).map(k => `${f}#${k}`) : [f]);

class M {
  constructor(a = 1, b = 0, c = 0, d = 1, e = 0, f = 0) { Object.assign(this, { a, b, c, d, e, f }); }
  mul(o) { return new M(this.a * o.a + this.c * o.b, this.b * o.a + this.d * o.b, this.a * o.c + this.c * o.d, this.b * o.c + this.d * o.d, this.a * o.e + this.c * o.f + this.e, this.b * o.e + this.d * o.f + this.f); }
  inverse() { const det = this.a * this.d - this.b * this.c; return new M(this.d / det, -this.b / det, -this.c / det, this.a / det, (this.c * this.f - this.d * this.e) / det, (this.b * this.e - this.a * this.f) / det); }
  transformPoint(p) { return { x: this.a * p.x + this.c * p.y + this.e, y: this.b * p.x + this.d * p.y + this.f }; }
}
globalThis.DOMPoint = class { constructor(x = 0, y = 0) { this.x = x; this.y = y; } };
let PROBLEMS;
let CUR = { t: 0, screen: -1 };
function factor(font) {
  const m = /(\d+) ([\d.]+)px "([^"]+)"/.exec(font) || [];
  const w = +m[1], size = +m[2], fam = m[3];
  let k = 0.93;
  if (fam === 'Anton' || fam === 'Bebas Neue') k = 0.70; else if (fam === 'Playfair Display') k = 0.85; else if (fam === 'Noto Sans Tamil') k = 1.1; else if (w <= 700) k = 0.88;
  return { size, k };
}
class Ctx {
  constructor(canvas) { this.canvas = canvas; this._m = new M(); this._stack = []; this.font = '800 60px "Inter"'; this.letterSpacing = '0px'; this.globalAlpha = 1; this.filter = 'none'; }
  save() { this._stack.push([this._m, this.font, this.letterSpacing, this.globalAlpha, this.textAlign]); }
  restore() { const s = this._stack.pop(); if (s) [this._m, this.font, this.letterSpacing, this.globalAlpha, this.textAlign] = s; }
  setTransform(a, b, c, d, e, f) { this._m = typeof a === 'object' ? new M(a.a, a.b, a.c, a.d, a.e, a.f) : new M(a, b, c, d, e, f); }
  resetTransform() { this._m = new M(); }
  getTransform() { const m = this._m; return new M(m.a, m.b, m.c, m.d, m.e, m.f); }
  translate(x, y) { this._chk(x, y, 'translate'); this._m = this._m.mul(new M(1, 0, 0, 1, x, y)); }
  scale(x, y) { this._chk(x, y, 'scale'); this._m = this._m.mul(new M(x, 0, 0, y, 0, 0)); }
  rotate(r) { this._chk(r, 0, 'rotate'); const c = Math.cos(r), s = Math.sin(r); this._m = this._m.mul(new M(c, s, -s, c, 0, 0)); }
  transform(a, b, c, d, e, f) { this._m = this._m.mul(new M(a, b, c, d, e, f)); }
  _chk(x, y, what) { if (!Number.isFinite(x) || !Number.isFinite(y)) PROBLEMS.nan.add(`screen ${CUR.screen} ${what}`); }
  measureText(str) {
    const { size, k } = factor(this.font); const ls = parseFloat(this.letterSpacing) || 0; str = String(str);
    let w = 0; for (const ch of str) w += ((WID.Inter[ch] ?? 70) * k * size / 100) + ls;
    const asc = size * 0.73, desc = /[gjpqy,]/.test(str) ? size * 0.21 : size * 0.02;
    const al = this.textAlign || 'start';
    const left = al === 'center' ? w / 2 : al === 'right' || al === 'end' ? w : 0;
    return { width: w, actualBoundingBoxLeft: left, actualBoundingBoxRight: w - left, actualBoundingBoxAscent: asc, actualBoundingBoxDescent: desc };
  }
  fillText(str, x, y) {
    this._chk(x, y, `text "${String(str).slice(0, 24)}"`);
    if (this.canvas !== MAIN || this.globalAlpha < .5) return;
    const m = this.measureText(str), xs = [], ys = [];
    for (const [px, py] of [[x - m.actualBoundingBoxLeft, y - m.actualBoundingBoxAscent], [x + m.actualBoundingBoxRight, y + m.actualBoundingBoxDescent]]) { const q = this._m.transformPoint({ x: px, y: py }); xs.push(q.x); ys.push(q.y); }
  }
  strokeText() {}
  createLinearGradient() { return { addColorStop() {} }; }
  createRadialGradient() { return { addColorStop() {} }; }
  createPattern() { return {}; }
  getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  putImageData() {}
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  isPointInPath() { return false; }
}
for (const f of ['beginPath', 'closePath', 'moveTo', 'lineTo', 'arc', 'arcTo', 'ellipse', 'rect', 'roundRect', 'quadraticCurveTo', 'bezierCurveTo', 'fill', 'stroke', 'clip', 'fillRect', 'strokeRect', 'clearRect', 'drawImage', 'setLineDash'])
  Ctx.prototype[f] = function (...a) { for (const v of a) if (typeof v === 'number' && !Number.isFinite(v)) PROBLEMS.nan.add(`screen ${CUR.screen} ${f}`); };
class OffscreenCanvas { constructor(w, h) { this.width = w; this.height = h; this._ctx = new Ctx(this); } getContext() { return this._ctx; } toDataURL() { return 'data:,'; } }
globalThis.OffscreenCanvas = OffscreenCanvas;
let MAIN = null;

const R = await import(pathToFileURL(path.join(REPO, 'templates/_shared/runtime.js')));
const mod = await import(pathToFileURL(path.join(REPO, 'templates/stage/template.js')));
for (const planPath of args) {
PROBLEMS = { nan: new Set(), safe: new Map(), band: new Map() };
const [file, asFin] = planPath.split('#'), plan = JSON.parse(fs.readFileSync(file, 'utf8'));
if (asFin) { plan.finish = asFin; plan.design = KIT_OF[asFin]; }
plan.id = plan.id || plan.reel_id;
plan.brand = { handle: '@inikki_reels' };
// stand-in timeline (as engine/render/standin.py for a music-only plan)
let t = 0; const screens = [];
plan.screens.forEach((s, i) => { const d = Number(s.dur || 3); screens.push({ i, kind: s.kind, start: +t.toFixed(3), end: +(t + d).toFixed(3), words: [] }); t += d; });
const tl = { id: plan.id, duration: +t.toFixed(3), fps: 30, screens, beats: Array.from({ length: Math.floor(t / .5) + 1 }, (_, k) => k * .5), music: [], sfx: [] };

MAIN = new OffscreenCanvas(1080, 1920);
const env = { canvas: MAIN, ctx: MAIN.getContext('2d'), plan, tl, W: 1080, H: 1920, warnings: [], img: {}, seed: R.hash(plan.id), fps: 30 };
for (const k of Object.keys(plan.assets || {})) env.img[k] = Object.assign(new OffscreenCanvas(1280, 720), {});
env.grain = [new OffscreenCanvas(256, 256)]; env.dot = new OffscreenCanvas(128, 128);
env.bufA = new OffscreenCanvas(1080, 1920); env.bufB = new OffscreenCanvas(1080, 1920);
env.beats = tl.beats; env.cache = new Map(); env.memo = (key, fn) => { if (!env.cache.has(key)) env.cache.set(key, fn()); return env.cache.get(key); };
const reel = await mod.build(env, plan, tl);
const runs = new Map(), errors = new Map();
for (let tt = 0; tt < tl.duration; tt += STEP) {
  const si = tl.screens.findIndex(s => tt >= s.start && tt < s.end);
  CUR = { t: tt, screen: si + 1, kind: plan.screens[si]?.kind };
  try {
    R.boxesStart(); R.renderFrame(env, reel, tt);
    const BX = R.boxesTake();
    if (CUR.kind !== 'end' && CUR.kind !== 'title') for (const b of BX) {
      const key = `screen ${si + 1} (${CUR.kind}): "${String(b.label).slice(0, 30)}"`;
      if (b.y1 > 1335) PROBLEMS.band.set(key, (PROBLEMS.band.get(key) || 0) + 1);
      const right = b.y1 < 1050 ? 1020 : 960;
      if (b.x0 < 56 || b.x1 > right + 4 || b.y0 < 240) { const o = PROBLEMS.safe.get(key) || { n: 0 }; o.n++; o.where = `${Math.round(b.x0)}..${Math.round(b.x1)}, y ${Math.round(b.y0)}..${Math.round(b.y1)}`; PROBLEMS.safe.set(key, o); }
    }
    for (const [a, b, y] of R.overlaps(BX)) {
      const k = `screen ${si + 1} (${CUR.kind}): ${[a, b].sort().join(' | ')}`; const r = runs.get(k) || { n: 0, first: tt, y }; r.n++; r.last = tt; runs.set(k, r);
    }
  } catch (e) { const k = `screen ${si + 1} (${CUR.kind}): ${e.message}`; if (!errors.has(k)) errors.set(k, (e.stack || '').split('\n').slice(1, 3).join(' ')); }
}
const ov = [...runs].filter(([, r]) => r.n * STEP >= .25).map(([k, r]) => `${k} @${r.first.toFixed(2)}-${r.last.toFixed(2)} y${r.y}`);
console.log(JSON.stringify({ file: planPath, plan: plan.id, finish: plan.finish, design: plan.design, errors: [...errors].map(([k, v]) => k + ' ' + v), nan: [...PROBLEMS.nan], overlaps: ov,
  outside_safe: [...PROBLEMS.safe].filter(([, v]) => v.n * STEP >= .25).map(([k, v]) => `${k} ${v.where}`), subtitle_band: [...PROBLEMS.band].filter(([, v]) => v * STEP >= .25).map(([k]) => k), too_long: [...new Set(env.warnings.filter(w => w.startsWith("library text") || w.startsWith("text squeezed")))] }));
}
