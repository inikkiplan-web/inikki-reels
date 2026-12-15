// THE MOTION LIBRARY for the Stage look (Film Breakdown): 22 graphics grouped by what they do in the story (hooks, numbers,
// cast, time, quotes, comparisons, reveals, places, chapters, endings, process, tension), each drawn in one of four
// finishes, so the same idea can look new from reel to reel (AGENT.md 5.8, niches/<niche>/motion_library.md).
//   glass  frosted panels, soft light, Inter numerals (the calm premium look)
//   bold   solid colour blocks, black Anton type (poster)
//   line   thin glowing strokes that draw themselves (technical)
//   print  cream paper cards with a hard coloured shadow (cut paper)
// A plan names its finish once ("finish": "glass"); without one the reel id picks it (same plan, same reel). A screen may
// override it with its own "finish". The catalogue (names, purposes, fields, limits) is templates/stage/library.json; the
// plan check (engine/mograph.py) reads the same file. Every word is drawn with txt/wordsIn/pill, so the overlap check
// sees it; nothing sits under the subtitle band (y 1331 and down) or past the safe column.
import { W, H, clamp, lerp, ep, E, cue, shake, rrect, cover, lensOn, txt as rtxt, setFont, fitSize as rfit, slam, wordsIn, pill,
  ring, streak, flash, sweep, rgba, hash, filtered, makeCanvas, rng } from '../_shared/runtime.js';

// words inside a panel fade with the panel: txt sets its own alpha, so the panel's fade is carried in FADE
let FADE = 1;
function txt(ctx, str, x, y, o = {}) { const w = rtxt(ctx, str, x, y, { ...o, alpha: (o.alpha ?? 1) * FADE }); ctx.globalAlpha = FADE; return w; }
const fade = a => { FADE = a; };
// fitSize, and a plain warning when even the smallest size runs past its room (the catalogue's letter limits keep
// planned text inside; this names the line if one slips through, so the render log shows it).
function fitSize(env, ctx, text, family, weight, maxW, size, min = 24, ls = 0) {
  const s = rfit(env, ctx, text, family, weight, maxW, size, min, ls);
  if (s === min) { setFont(ctx, min, family, weight, ls); if (ctx.measureText(String(text)).width > maxW + 2) env && env.warnings.push(`library text too long for its room: "${text}"`); }
  return s;
}

export const FINISHES = ['glass', 'bold', 'line', 'print'];
const CREAM = '#F2EBDD', PINK = '#17130E';
const TOP = 440, BOTTOM = 1250;                 // the library's working area: under the heading, over the subtitles

export function finishOf(env, s) {
  if (FINISHES.includes(s.finish)) return s.finish;
  if (FINISHES.includes(env.plan.finish)) return env.plan.finish;
  return FINISHES[hash(String(env.plan.id || env.plan.reel_id || '')) % FINISHES.length];
}

// ---------------------------------------------------------------- the four finishes
function look(fin, A, B, INK) {
  const L = { fin, A, B, INK };
  L.ink = fin === 'bold' ? INK : fin === 'print' ? PINK : '#fff';                       // words on a panel
  L.soft = fin === 'bold' ? rgba(INK, .66) : fin === 'print' ? 'rgba(23,19,14,.6)' : 'rgba(255,255,255,.66)';
  L.num = fin === 'glass' ? ['Inter', 800, -.02] : fin === 'line' ? ['Inter', 600, .02] : ['Anton', 400, .01];
  L.head = fin === 'glass' ? ['Inter', 800, 0] : fin === 'line' ? ['Inter', 600, .2] : ['Anton', 400, .01];
  L.lab = fin === 'line' ? ['Inter', 600, .18] : ['Inter', 800, .07];
  L.name = fin === 'glass' ? ['Inter', 800, 0] : fin === 'line' ? ['Inter', 600, .08] : ['Anton', 400, .01];
  L.on = '#fff';                                                                         // words on the stage itself
  return L;
}
const f = (L, key, size, color, extra = {}) => ({ size, family: L[key][0], weight: L[key][1], ls: L[key][2], color, ...extra });

// an entrance for a panel: glass rises and sharpens, bold pops, line fades while its edge draws, print drops and settles
function enter(L, d) {
  if (d <= 0) return null;
  if (L.fin === 'bold') { const p = ep(d, 0, .34, E.outBack); return { s: .55 + .45 * p, y: 0, r: 0, a: clamp(d * 6), p }; }
  if (L.fin === 'print') { const p = ep(d, 0, .42, E.outBack); return { s: 1, y: -(1 - p) * 140, r: (1 - p) * .07, a: clamp(d * 5), p }; }
  if (L.fin === 'line') { const p = ep(d, 0, .5, E.outCubic); return { s: 1, y: 0, r: 0, a: clamp(d * 4), p }; }
  const p = ep(d, 0, .45, E.outCubic); return { s: .94 + .06 * p, y: (1 - p) * 46, r: 0, a: p, p };
}
// a panel in the finish. o: { hi (lit up), alt (second colour), r, p (draw-on progress for line) }
function panel(ctx, L, x, y, w, h, o = {}) {
  const r = o.r ?? (L.fin === 'bold' ? 18 : L.fin === 'line' ? 8 : L.fin === 'print' ? 6 : 30);
  ctx.save();
  if (L.fin === 'glass') {
    ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 60; ctx.shadowOffsetY = 24;
    rrect(ctx, x, y, w, h, r); ctx.fillStyle = o.hi ? rgba(L.A, .2) : 'rgba(255,255,255,.075)'; ctx.fill();
    ctx.shadowColor = 'transparent';
    const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(255,255,255,.14)'); g.addColorStop(.35, 'rgba(255,255,255,0)');
    rrect(ctx, x, y, w, h, r); ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = o.hi ? 3 : 2; ctx.strokeStyle = o.hi ? rgba(L.A, .95) : 'rgba(255,255,255,.2)';
    if (o.hi) { ctx.shadowColor = L.A; ctx.shadowBlur = 28; }
    rrect(ctx, x, y, w, h, r); ctx.stroke();
  } else if (L.fin === 'bold') {
    rrect(ctx, x, y, w, h, r); ctx.fillStyle = o.alt ? L.B : L.A; ctx.fill();
    if (o.hi) { ctx.lineWidth = 7; ctx.strokeStyle = '#fff'; rrect(ctx, x - 6, y - 6, w + 12, h + 12, r + 6); ctx.stroke(); }
  } else if (L.fin === 'line') {
    rrect(ctx, x, y, w, h, r); ctx.fillStyle = o.hi ? rgba(L.A, .13) : rgba(L.A, .035); ctx.fill();
    const per = 2 * (w + h), p = o.p ?? 1;
    ctx.setLineDash([per * p, per]); ctx.lineWidth = o.hi ? 4.5 : 3; ctx.strokeStyle = o.alt ? L.B : L.A;
    ctx.shadowColor = o.alt ? L.B : L.A; ctx.shadowBlur = o.hi ? 26 : 14;
    rrect(ctx, x, y, w, h, r); ctx.stroke(); ctx.setLineDash([]);
    ctx.shadowBlur = 0; ctx.lineWidth = 3;                                  // corner ticks: the technical look
    for (const [cx, cy, sx, sy] of [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]]) {
      ctx.globalAlpha = p; ctx.beginPath(); ctx.moveTo(cx - sx * 14, cy); ctx.lineTo(cx - sx * 2, cy); ctx.moveTo(cx, cy - sy * 14); ctx.lineTo(cx, cy - sy * 2); ctx.stroke();
    }
  } else {
    rrect(ctx, x + 14, y + 14, w, h, r); ctx.fillStyle = o.alt ? L.B : L.A; ctx.fill();
    rrect(ctx, x, y, w, h, r); ctx.fillStyle = CREAM; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = PINK; ctx.stroke();
    if (o.hi) { ctx.fillStyle = L.A; ctx.fillRect(x + 3, y + 3, 16, h - 6); }
  }
  ctx.restore();
}
// a panel drawn around its centre with an entrance; body(ctx) draws inside it in panel coordinates (centre 0, 0)
function card(ctx, L, cx, cy, w, h, d, o, body) {
  const e = enter(L, d); if (!e) return;
  ctx.save(); ctx.translate(cx, cy + e.y); ctx.rotate(e.r + (o.tilt || 0)); ctx.scale(e.s, e.s); ctx.globalAlpha = e.a;
  panel(ctx, L, -w / 2, -h / 2, w, h, { ...o, p: e.p });
  if (body) { fade(e.a); body(ctx, e); fade(1); }
  ctx.restore(); ctx.globalAlpha = 1;
}
// where a pill of this text can stand on the row y so all of it stays inside the safe zone (the buttons from y 1050)
function inX(ctx, str, x, y, size = 34) {
  setFont(ctx, size, 'Inter', 800, .06); const hw = (ctx.measureText(str).width + size * 1.4) / 2 + 8, right = y < 1000 ? W - 60 : 960;
  return hw * 2 > right - 60 ? (60 + right) / 2 : clamp(x, 60 + hw, right - hw);
}
// the heading at the top of a graphic, in the finish's own way
function heading(env, ctx, L, text, lt, CX, MAXW, y = 330) {
  if (!text) return;
  const [fam, wt, ls] = L.head, size = fitSize(env, ctx, text, fam, wt, MAXW - 40, L.fin === 'line' ? 46 : 72, 34, ls);
  if (L.fin === 'bold') {                                 // the heading sits on a strip of colour, like tape
    setFont(ctx, size, fam, wt, ls); const w = ctx.measureText(text).width + 70, p = ep(lt, 0, .35, E.outCubic);
    ctx.save(); ctx.translate(CX, y - size * .36); ctx.rotate(-.025);
    ctx.fillStyle = L.A; ctx.fillRect(-w / 2, -size * .75, w * p, size * 1.5); ctx.restore();
    if (p > .6) txt(ctx, text, CX, y, f(L, 'head', size, L.INK));
    return;
  }
  wordsIn(ctx, text, CX, y, lt, f(L, 'head', size, L.fin === 'print' ? CREAM : '#fff', { stagger: .07 }));
  if (L.fin === 'line') {                                 // thin rules either side
    setFont(ctx, size, fam, wt, ls); const hw = ctx.measureText(text).width / 2 + 30, p = ep(lt, .1, .6);
    ctx.save(); ctx.strokeStyle = rgba(L.A, .8); ctx.lineWidth = 2; ctx.beginPath();
    ctx.moveTo(CX - hw, y - size * .35); ctx.lineTo(CX - hw - 110 * p, y - size * .35); ctx.moveTo(CX + hw, y - size * .35); ctx.lineTo(CX + hw + 110 * p, y - size * .35); ctx.stroke(); ctx.restore();
  } else if (L.fin === 'print') {
    const p = ep(lt, .2, .6, E.outCubic); ctx.save(); ctx.fillStyle = L.A; ctx.translate(CX, y + 22); ctx.rotate(-.02); ctx.fillRect(-160 * p, 0, 320 * p, 9); ctx.restore();
  }
}

// ---------------------------------------------------------------- small drawn signs (shapes, never text)
function tick(ctx, x, y, s, p, col, w = 9) {
  if (p <= 0) return;
  const pts = [[-.45, .02], [-.12, .36], [.5, -.38]], L1 = Math.hypot(.33, .34), L2 = Math.hypot(.62, .74), tot = L1 + L2, q = p * tot;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.lineWidth = w / s; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.strokeStyle = col;
  ctx.beginPath(); ctx.moveTo(...pts[0]);
  if (q <= L1) ctx.lineTo(lerp(pts[0][0], pts[1][0], q / L1), lerp(pts[0][1], pts[1][1], q / L1));
  else { ctx.lineTo(...pts[1]); const r = (q - L1) / L2; ctx.lineTo(lerp(pts[1][0], pts[2][0], r), lerp(pts[1][1], pts[2][1], r)); }
  ctx.stroke(); ctx.restore();
}
function cross(ctx, x, y, s, p, col, w = 9) {
  if (p <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.strokeStyle = col; ctx.beginPath();
  const a = clamp(p * 2), b = clamp(p * 2 - 1);
  ctx.moveTo(-s * .4, -s * .4); ctx.lineTo(lerp(-s * .4, s * .4, a), lerp(-s * .4, s * .4, a));
  if (b > 0) { ctx.moveTo(s * .4, -s * .4); ctx.lineTo(lerp(s * .4, -s * .4, b), lerp(-s * .4, s * .4, b)); }
  ctx.stroke(); ctx.restore();
}
function crown(ctx, x, y, s, col) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col; ctx.beginPath();
  ctx.moveTo(-1, .5); ctx.lineTo(-1, -.35); ctx.lineTo(-.5, .05); ctx.lineTo(0, -.6); ctx.lineTo(.5, .05); ctx.lineTo(1, -.35); ctx.lineTo(1, .5); ctx.closePath(); ctx.fill(); ctx.restore();
}
function heart(ctx, x, y, s, col) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col; ctx.beginPath();
  ctx.moveTo(0, .35); ctx.bezierCurveTo(-.9, -.25, -.45, -.95, 0, -.45); ctx.bezierCurveTo(.45, -.95, .9, -.25, 0, .35); ctx.fill(); ctx.restore();
}
function pinShape(ctx, x, y, s, col, hole = '#000') {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = col; ctx.beginPath();
  ctx.moveTo(0, 0); ctx.bezierCurveTo(-.25, -.35, -.6, -.62, -.6, -1.05); ctx.arc(0, -1.05, .6, Math.PI, 0); ctx.bezierCurveTo(.6, -.62, .25, -.35, 0, 0); ctx.fill();
  ctx.fillStyle = hole; ctx.beginPath(); ctx.arc(0, -1.05, .24, 0, 7); ctx.fill(); ctx.restore();
}
function quoteMarks(ctx, x, y, s, col) {
  ctx.save(); ctx.fillStyle = col;
  for (const dx of [-.62, .62]) { ctx.beginPath(); ctx.arc(x + dx * s, y, s * .42, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + dx * s + s * .4, y + s * .05); ctx.quadraticCurveTo(x + dx * s + s * .3, y + s * .85, x + dx * s - s * .35, y + s * 1.05); ctx.lineTo(x + dx * s - s * .2, y + s * .7); ctx.quadraticCurveTo(x + dx * s + s * .05, y + s * .5, x + dx * s - s * .1, y + s * .2); ctx.fill(); }
  ctx.restore();
}
// a round portrait: the still in a circle, or the name's initials when there is no still
function portrait(env, ctx, L, img, name, x, y, r, o = {}) {
  ctx.save();
  if (L.fin === 'print') { ctx.beginPath(); ctx.arc(x + 8, y + 8, r, 0, 7); ctx.fillStyle = L.A; ctx.fill(); }
  ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fillStyle = L.fin === 'bold' ? L.INK : L.fin === 'print' ? '#d9cfbd' : rgba(L.A, .22); ctx.fill();
  if (img) { ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip(); cover(ctx, img, x - r, y - r, r * 2, r * 2, { fx: o.fx ?? .5, fy: o.fy ?? .4, zoom: o.zoom || 1.15 }); ctx.restore(); }
  else {
    const ini = String(name || '?').split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0]).join('').toUpperCase();
    txt(ctx, ini, x, y + r * .3, { size: r * .85, family: 'Anton', weight: 400, color: L.fin === 'bold' ? L.A : L.fin === 'print' ? PINK : L.A, noBox: true });
  }
  ctx.lineWidth = L.fin === 'line' ? 3 : 5; ctx.strokeStyle = L.fin === 'print' ? PINK : L.fin === 'bold' ? L.INK : L.A;
  if (L.fin !== 'bold') { ctx.shadowColor = L.A; ctx.shadowBlur = L.fin === 'print' ? 0 : 20; }
  ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke(); ctx.restore();
}
const fmt = (v, d = 0) => d > 0 ? Number(v).toFixed(d) : Math.round(v).toLocaleString('en-IN');
const words2 = (env, ctx, text, fam, wt, maxW, size, min, ls = 0) => {          // one line, or two balanced lines
  const ws = String(text).split(/\s+/).filter(Boolean);
  setFont(ctx, size, fam, wt, ls);
  if (ws.length < 2 || ctx.measureText(text).width <= maxW) return { lines: [ws.join(' ')], size: fitSize(env, ctx, text, fam, wt, maxW, size, min, ls) };
  let best = null;
  for (let k = 1; k < ws.length; k++) { const a = ws.slice(0, k).join(' '), b = ws.slice(k).join(' '); const m = Math.max(ctx.measureText(a).width, ctx.measureText(b).width); if (!best || m < best.m) best = { a, b, m }; }
  const sz = Math.min(fitSize(env, ctx, best.a, fam, wt, maxW, size, min, ls), fitSize(env, ctx, best.b, fam, wt, maxW, size, min, ls));
  return { lines: [best.a, best.b], size: sz };
};

// ---------------------------------------------------------------- the graphics
// ---------------------------------------------------------------- one look for every stage screen
// Boss, 12 Dec: "make sure all the existing library all follow the same aesthetic so they all match". The reel's finish
// also dresses the stage's older screens (title, pins, timeline, cards ...): their display type, labels, panels and
// picture frames. Only the styling changes: positions, timing and words stay as each screen draws them.
export function makeSkin(fin, A, B, INK) {
  const L = look(fin, A, B, INK);
  const lum = c => { const m = /^#([0-9a-f]{6})$/i.exec(String(c || '')); if (!m) return -1; const n = parseInt(m[1], 16); return ((n >> 16) * .3 + ((n >> 8) & 255) * .59 + (n & 255) * .11) / 255; };
  const SK = {
    fin, L,
    ink: L.ink,                                              // words on one of the finish's panels
    soft: L.soft,
    mark: fin === 'bold' ? rgba(INK, .62) : fin === 'print' ? 'rgba(23,19,14,.62)' : A,   // numbers and small marks on a panel
    // the display face: Anton becomes the finish's heading face (glass and line set their type in Inter, like the library)
    font(o) {
      if (!o) return o;
      const fam = o.family || 'Inter';
      if (fam === 'Anton') {
        if (fin === 'glass') return { ...o, family: 'Inter', weight: 800, ls: Math.min(o.ls || 0, 0) - .01 };
        if (fin === 'line') return { ...o, family: 'Inter', weight: 600, ls: Math.max(o.ls || 0, .04) };
        return o;
      }
      if (fam === 'Inter' && fin === 'line' && (o.weight ?? 800) >= 800) return { ...o, weight: 600, ls: (o.ls || 0) + .03 };
      return o;
    },
    // a label pill: a lit one (it had a solid accent colour) and a quiet one (a dark or pale ground), in the finish's way
    pill(o = {}) {
      const bg = o.bg || '#F8C028', l = lum(bg), lit = l > .45, second = String(bg).toLowerCase() === String(B).toLowerCase();
      const col = second ? B : A, q = { ...o, glow: null };
      if (fin === 'glass') Object.assign(q, { family: 'Inter', weight: 800, bg: lit ? rgba(col, .3) : 'rgba(255,255,255,.1)', border: lit ? col : 'rgba(255,255,255,.3)', color: '#fff', glow: lit ? rgba(col, .35) : null });
      else if (fin === 'bold') Object.assign(q, { family: 'Anton', weight: 400, ls: .03, bg: lit ? col : INK, border: lit ? null : col, color: lit ? INK : '#fff' });
      else if (fin === 'line') Object.assign(q, { family: 'Inter', weight: 600, ls: .16, bg: 'rgba(5,6,8,.78)', border: lit ? col : rgba(col, .5), color: lit ? col : '#fff', glow: lit ? rgba(col, .45) : null });
      else Object.assign(q, { family: 'Inter', weight: 800, bg: lit ? col : '#F2EBDD', border: '#17130E', color: '#17130E' });
      return q;
    },
    pinBg: fin === 'glass' ? 'rgba(255,255,255,.14)' : fin === 'print' ? 'rgba(23,19,14,.92)' : 'rgba(5,6,8,.86)',
    // a picture frame: thin frosted edge, thick colour edge, a glowing line, or a cream border on a hard coloured shadow
    framed(ctx, img, cx, cy, w, h, o, draw) {
      const q = { ...o };
      if (fin === 'glass') Object.assign(q, { r: 30, edge: 'rgba(255,255,255,.4)', edgeW: 3 });
      else if (fin === 'bold') Object.assign(q, { r: 18, edge: A, edgeW: 12 });
      else if (fin === 'line') Object.assign(q, { r: 8, edge: A, edgeW: 3 });
      else {
        Object.assign(q, { r: 6, edge: '#F2EBDD', edgeW: 14 });
        ctx.save(); ctx.translate(cx, cy); ctx.rotate(o.rot || 0); ctx.scale(o.scale || 1, o.scale || 1);
        rrect(ctx, -w / 2 + 18, -h / 2 + 18, w, h, 6); ctx.fillStyle = A; ctx.fill(); ctx.restore();
      }
      draw(ctx, img, cx, cy, w, h, q);
    },
    // a panel the older screens draw words on (o: { hi, alt })
    box(ctx, x, y, w, h, o = {}) { panel(ctx, L, x, y, w, h, o); },
  };
  return SK;
}

export function makeLibrary(K) {
  // K: { stage(env, ctx, t), colors() -> {A, B}, CX, MAXW, INK }
  const { CX, MAXW, INK } = K;
  const Lk = (env, s) => { const c = K.colors(); return look(finishOf(env, s), c.A, c.B, INK); };
  const at = (env, i, T, spec, fb) => cue(env, i, spec, fb) - T.start;
  const hitsOf = (...xs) => xs.filter(Number.isFinite).map(x => x + .05);
  const drift = (lt, k = 0) => Math.sin(lt * .8 + k) * 6;

  return {
    // ============ NUMBERS ============
    // one big number that counts up inside a ring that fills (a box-office figure, a runtime, a count of takes)
    big_number(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .25), to = Number(s.value) || 0, from = Number(s.from) || 0, dec = s.decimals || 0;
      const ringTo = s.ring == null ? 1 : clamp(Number(s.ring));
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const p = ep(lt, c0, c0 + 1.1, E.outExpo), land = c0 + 1.1, [sx, sy] = shake(lt, hitsOf(land), 8);
        const cy = 780 + drift(lt), R = 320;
        ctx.save(); ctx.translate(sx, sy);
        const e = enter(L, lt - c0 + .25);
        if (e) {
          ctx.save(); ctx.globalAlpha = e.a; fade(e.a); ctx.translate(CX, cy + e.y); ctx.scale(e.s, e.s); ctx.rotate(e.r);
          if (L.fin === 'bold') { ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fillStyle = L.A; ctx.fill(); }
          else if (L.fin === 'print') { ctx.beginPath(); ctx.arc(14, 14, R, 0, 7); ctx.fillStyle = L.A; ctx.fill(); ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fillStyle = CREAM; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = PINK; ctx.stroke(); }
          else if (L.fin === 'glass') { panel(ctx, L, -R, -R, R * 2, R * 2, { r: R }); }
          // the ring that fills as the number climbs, with 60 ticks lighting up behind its head
          const arc = ringTo * p, rr = L.fin === 'bold' || L.fin === 'print' ? R - 34 : R - 6;
          ctx.lineCap = 'round';
          ctx.lineWidth = L.fin === 'line' ? 4 : 14; ctx.strokeStyle = L.fin === 'bold' ? rgba(INK, .18) : L.fin === 'print' ? 'rgba(23,19,14,.14)' : 'rgba(255,255,255,.1)';
          ctx.beginPath(); ctx.arc(0, 0, rr, 0, 7); ctx.stroke();
          ctx.strokeStyle = L.fin === 'bold' ? INK : L.fin === 'print' ? L.A : L.A;
          if (L.fin === 'glass' || L.fin === 'line') { ctx.shadowColor = L.A; ctx.shadowBlur = 24; }
          ctx.beginPath(); ctx.arc(0, 0, rr, -Math.PI / 2, -Math.PI / 2 + arc * Math.PI * 2); ctx.stroke(); ctx.shadowBlur = 0;
          for (let k = 0; k < 60; k++) {
            const a = -Math.PI / 2 + k / 60 * Math.PI * 2, lit = k / 60 <= arc;
            ctx.strokeStyle = lit ? (L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : L.A) : (L.fin === 'bold' ? rgba(INK, .2) : L.fin === 'print' ? 'rgba(23,19,14,.2)' : 'rgba(255,255,255,.14)');
            ctx.lineWidth = k % 5 ? 2 : 4; const r0 = rr - 30, r1 = rr - (k % 5 ? 44 : 54);
            ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0); ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1); ctx.stroke();
          }
          const head = -Math.PI / 2 + arc * Math.PI * 2;
          if (p > 0 && p < 1) { ctx.fillStyle = '#fff'; ctx.shadowColor = '#fff'; ctx.shadowBlur = 30; ctx.beginPath(); ctx.arc(Math.cos(head) * rr, Math.sin(head) * rr, 10, 0, 7); ctx.fill(); ctx.shadowBlur = 0; }
          const str = `${s.prefix || ''}${fmt(lerp(from, to, p), dec)}${s.suffix || ''}`;
          const full = `${s.prefix || ''}${fmt(to, dec)}${s.suffix || ''}`;
          const size = fitSize(env, ctx, full, L.num[0], L.num[1], R * 1.55, 210, 60, L.num[2]);
          const pop = 1 + .08 * Math.exp(-Math.max(0, lt - land) * 6) * (lt > land ? 1 : 0);
          ctx.save(); ctx.scale(pop, pop);
          txt(ctx, str, 0, size * .34, f(L, 'num', size, L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff', L.fin === 'line' ? { glow: L.A, glowBlur: 30 } : {}));
          ctx.restore();
          ctx.restore(); ctx.globalAlpha = 1;
        }
        ring(ctx, CX, cy, lt - land, { color: L.A, r0: R, r1: R + 260, w: 12 });
        ctx.restore();
        if (s.label) { const ls = fitSize(env, ctx, s.label, L.lab[0], L.lab[1], MAXW - 60, 60, 30, L.lab[2]); wordsIn(ctx, s.label, CX, 1190, lt - c0 - .45, f(L, 'lab', ls, '#fff', { stagger: .07 })); }
        if (s.sub) txt(ctx, s.sub, CX, 1250, f(L, 'lab', 30, rgba('#ffffff', .62), { alpha: ep(lt, c0 + .9, c0 + 1.3) }));
        flash(ctx, lt, land, { alpha: .12, d: .2 });
      };
    },

    // two to four numbers as tiles, each counting up as the voice names it
    stat_grid(env, s, i, T) {
      const st = (s.stats || []).slice(0, 4), n = st.length, cs = st.map((x, k) => at(env, i, T, x.cue, .3 + k * .8));
      const tiles = st.map((x, k) => {
        if (n === 4) return { x: CX + (k % 2 ? 215 : -215), y: 650 + Math.floor(k / 2) * 420, w: 400, h: 380 };
        const h = n === 3 ? 240 : 320, gap = n === 3 ? 28 : 40, y0 = n === 3 ? 520 : 560;
        return { x: CX, y: y0 + k * (h + gap), w: 840, h };
      });
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const [sx, sy] = shake(lt, hitsOf(...cs.map(c => c + .7)), 5); ctx.save(); ctx.translate(sx, sy);
        st.forEach((x, k) => {
          const P = tiles[k], d = lt - cs[k], last = cs.reduce((a, c, j) => (lt >= c ? j : a), -1) === k;
          card(ctx, L, P.x, P.y + drift(lt, k), P.w, P.h, d, { hi: last && n > 1, alt: k % 2 === 1 }, () => {
            const p = ep(d, .1, .9, E.outExpo), dec = x.decimals || 0, v = lerp(Number(x.from) || 0, Number(x.value) || 0, p);
            const full = `${x.prefix || ''}${fmt(Number(x.value) || 0, dec)}${x.unit || ''}`;
            const big = n === 4 ? 120 : n === 3 ? 120 : 150;
            const size = fitSize(env, ctx, full, L.num[0], L.num[1], P.w - 80, big, 44, L.num[2]);
            const ink = L.fin === 'bold' ? INK : L.ink;
            const vy = n === 4 ? -10 : (n === 3 ? 4 : 6);
            txt(ctx, `${x.prefix || ''}${fmt(v, dec)}${x.unit || ''}`, 0, vy, f(L, 'num', size, ink, L.fin === 'line' ? { glow: L.A, glowBlur: 24 } : {}));
            const lab = String(x.label || ''), room = P.w - 70, ly = vy + (n === 4 ? 92 : n === 3 ? 70 : 92);
            setFont(ctx, 30, L.lab[0], L.lab[1], L.lab[2]);       // one line while it reads at 30px, else two lines
            const two = n !== 3 && lab.includes(' ') && ctx.measureText(lab).width > room;
            const { lines, size: ls } = two ? words2(env, ctx, lab, L.lab[0], L.lab[1], room, 34, 22, L.lab[2]) : { lines: [lab], size: fitSize(env, ctx, lab, L.lab[0], L.lab[1], room, n === 4 ? 36 : 40, 24, L.lab[2]) };
            lines.forEach((ln, k) => txt(ctx, ln, 0, ly + k * ls * 1.25, f(L, 'lab', ls, L.fin === 'bold' ? rgba(INK, .75) : L.soft, { alpha: ep(d, .35, .7) })));
          });
          ring(ctx, P.x, P.y, d - .7, { color: L.A, r0: 60, r1: P.w * .6, w: 8, d: .5 });
        });
        ctx.restore();
      };
    },

    // a share, out of 100: a ring fills to it (how much of a film was shot at night, how many takes were kept)
    percent_ring(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .25), v = clamp((Number(s.value) || 0) / 100);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const p = ep(lt, c0, c0 + 1.2, E.outCubic), land = c0 + 1.2, cy = 760 + drift(lt), R = 300;
        const [sx, sy] = shake(lt, hitsOf(land), 7); ctx.save(); ctx.translate(sx + CX, sy + cy);
        const a0 = -Math.PI / 2, a1 = a0 + v * p * Math.PI * 2, e = enter(L, lt - c0 + .3);
        if (e) {
          ctx.globalAlpha = e.a; fade(e.a); ctx.scale(e.s, e.s); ctx.rotate(e.r);
          if (L.fin === 'print') {                      // a pie: the slice is cut out of a cream disc
            ctx.beginPath(); ctx.arc(14, 14, R, 0, 7); ctx.fillStyle = PINK; ctx.fill();
            ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fillStyle = CREAM; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = PINK; ctx.stroke();
            ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, R - 18, a0, a1); ctx.closePath(); ctx.fillStyle = L.A; ctx.fill(); ctx.stroke();
            ctx.beginPath(); ctx.arc(0, 0, R * .5, 0, 7); ctx.fillStyle = CREAM; ctx.fill(); ctx.stroke();
          } else {
            const wdt = L.fin === 'line' ? 10 : L.fin === 'bold' ? 90 : 46;
            if (L.fin === 'glass') panel(ctx, L, -R - 40, -R - 40, R * 2 + 80, R * 2 + 80, { r: R + 40 });
            ctx.lineWidth = wdt; ctx.strokeStyle = L.fin === 'bold' ? rgba(L.B, .25) : 'rgba(255,255,255,.08)';
            ctx.beginPath(); ctx.arc(0, 0, R - wdt / 2, 0, 7); ctx.stroke();
            ctx.lineCap = L.fin === 'bold' ? 'butt' : 'round'; ctx.strokeStyle = L.A;
            if (L.fin !== 'bold') { ctx.shadowColor = L.A; ctx.shadowBlur = 30; }
            if (p > 0) { ctx.beginPath(); ctx.arc(0, 0, R - wdt / 2, a0, a1); ctx.stroke(); }
            ctx.shadowBlur = 0;
            if (L.fin === 'line') for (let k = 0; k < 100; k += 10) { const a = a0 + k / 100 * Math.PI * 2; ctx.strokeStyle = rgba(L.A, .5); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(Math.cos(a) * (R + 14), Math.sin(a) * (R + 14)); ctx.lineTo(Math.cos(a) * (R + 30), Math.sin(a) * (R + 30)); ctx.stroke(); }
            if (p > 0 && p < 1) { ctx.fillStyle = '#fff'; ctx.shadowColor = '#fff'; ctx.shadowBlur = 24; ctx.beginPath(); ctx.arc(Math.cos(a1) * (R - wdt / 2), Math.sin(a1) * (R - wdt / 2), Math.max(8, wdt * .22), 0, 7); ctx.fill(); ctx.shadowBlur = 0; }
          }
          const str = `${fmt(Number(s.value) * p)}%`, size = fitSize(env, ctx, '100%', L.num[0], L.num[1], L.fin === 'print' ? R * .9 : R * 1.15, 170, 50, L.num[2]);
          txt(ctx, str, 0, size * .34, f(L, 'num', size, L.fin === 'print' ? PINK : '#fff'));
          ctx.globalAlpha = 1;
        }
        ctx.restore();
        ring(ctx, CX, cy, lt - land, { color: L.A, r0: R, r1: R + 240, w: 10 });
        if (s.label) { const ls = fitSize(env, ctx, s.label, L.lab[0], L.lab[1], MAXW - 60, 58, 30, L.lab[2]); wordsIn(ctx, s.label, CX, 1170, lt - c0 - .5, f(L, 'lab', ls, '#fff', { stagger: .07 })); }
        if (s.sub) txt(ctx, s.sub, CX, 1240, f(L, 'lab', 30, rgba('#ffffff', .62), { alpha: ep(lt, c0 + 1, c0 + 1.4) }));
      };
    },

    // two to four bars grow to their values; the one the voice is about glows
    bar_compare(env, s, i, T) {
      const bs = (s.bars || []).slice(0, 4), n = bs.length, cs = bs.map((x, k) => at(env, i, T, x.cue, .3 + k * .7));
      const max = Math.max(1, ...bs.map(x => Number(x.value) || 0)), step = Math.min(220, (BOTTOM - 40 - TOP) / n), x0 = 90, maxW = 560;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const y0 = TOP + (BOTTOM - 40 - TOP - step * n) / 2 + 30;
        bs.forEach((x, k) => {
          const d = lt - cs[k]; if (d < 0) return;
          const y = y0 + k * step, p = ep(d, .05, .9, E.outExpo), w = Math.max(24, maxW * (Number(x.value) || 0) / max * p), hi = !!x.hi;
          const lsz = fitSize(env, ctx, x.label || '', L.lab[0], L.lab[1], 700, 40, 24, L.lab[2]);
          txt(ctx, x.label || '', x0, y, f(L, 'lab', lsz, hi ? L.A : '#fff', { align: 'left', alpha: clamp(d * 4) }));
          const bh = Math.min(84, step * .42), by = y + 22;
          ctx.save();
          if (L.fin === 'glass') { panel(ctx, L, x0, by, w, bh, { r: bh / 2, hi }); }
          else if (L.fin === 'bold') { rrect(ctx, x0, by, w, bh, 10); ctx.fillStyle = hi ? L.A : L.B; ctx.fill(); }
          else if (L.fin === 'line') { rrect(ctx, x0, by, w, bh, 6); ctx.strokeStyle = hi ? L.A : L.B; ctx.lineWidth = 3; ctx.shadowColor = hi ? L.A : 'transparent'; ctx.shadowBlur = 20; ctx.stroke(); ctx.fillStyle = rgba(hi ? L.A : L.B, .12); ctx.fill();
            ctx.shadowBlur = 0; ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(hi ? L.A : L.B, .35); ctx.lineWidth = 2; for (let xx = x0 - bh; xx < x0 + w; xx += 18) { ctx.beginPath(); ctx.moveTo(xx, by + bh); ctx.lineTo(xx + bh, by); ctx.stroke(); } ctx.restore(); }
          else { rrect(ctx, x0 + 9, by + 9, w, bh, 4); ctx.fillStyle = hi ? L.A : L.B; ctx.fill(); rrect(ctx, x0, by, w, bh, 4); ctx.fillStyle = CREAM; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = PINK; ctx.stroke();
            if (hi) { ctx.fillStyle = L.A; ctx.fillRect(x0 + 3, by + 3, Math.max(0, w - 6), bh * .35); } }
          ctx.restore();
          const val = `${x.prefix || s.prefix || ''}${fmt((Number(x.value) || 0) * p, x.decimals || 0)}${x.unit ?? s.unit ?? ''}`;
          const vs = fitSize(env, ctx, `${x.prefix || s.prefix || ''}${fmt(Number(x.value) || 0, x.decimals || 0)}${x.unit ?? s.unit ?? ''}`, L.num[0], L.num[1], 900 - (x0 + maxW) - 10, 64, 26, L.num[2]);
          txt(ctx, val, x0 + w + 20, by + bh / 2 + vs * .36, f(L, 'num', vs, hi ? L.A : '#fff', { align: 'left' }));
          if (hi) ring(ctx, x0 + w, by + bh / 2, d - .9, { color: L.A, r0: 20, r1: 180, w: 6, d: .5 });
        });
        if (s.footer) txt(ctx, s.footer, CX, BOTTOM, f(L, 'lab', 28, rgba('#ffffff', .55)));
      };
    },

    // ============ HOOKS ============
    // one word, framed like a film: the letterbox closes in and the word rises out of a mask (the hook's key word)
    keyword(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .15);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        const p = ep(lt, c0 - .1, c0 + .35, E.inOutCubic), word = String(s.word || '').toUpperCase(), cy = 860;
        const bar = lerp(0, 560, p);                      // the cinema bars close to a wide frame
        ctx.save(); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, bar * .9); ctx.fillRect(0, H - bar * 1.15, W, bar * 1.15); ctx.restore();
        const [fam, wt, ls] = L.fin === 'glass' ? ['Inter', 900, -.02] : L.fin === 'line' ? ['Inter', 800, .04] : ['Anton', 400, .02];
        const size = fitSize(env, ctx, word, fam, wt, MAXW - 20, 260, 80, ls), rise = ep(lt, c0 + .15, c0 + .6, E.outExpo);
        const [sx, sy] = shake(lt, hitsOf(c0 + .6), 10);
        ctx.save(); ctx.translate(sx, sy);
        if (L.fin === 'bold') {                            // a block of colour wipes across, the word is printed on it
          setFont(ctx, size, fam, wt, ls); const w = ctx.measureText(word).width + 90, hb = size * 1.15, wp = ep(lt, c0 + .05, c0 + .4, E.inOutCubic);
          ctx.fillStyle = L.A; ctx.fillRect(CX - w / 2, cy - size * .72 - hb * .08, w * wp, hb);
        }
        if (L.fin === 'print') { setFont(ctx, size, fam, wt, ls); const w = ctx.measureText(word).width + 80; ctx.save(); ctx.translate(CX, cy - size * .36); ctx.rotate(-.03 * rise);
          ctx.globalAlpha = rise; ctx.fillStyle = L.A; ctx.fillRect(-w / 2 + 14, -size * .62 + 14, w, size * 1.24); ctx.fillStyle = CREAM; ctx.fillRect(-w / 2, -size * .62, w, size * 1.24); ctx.restore(); ctx.globalAlpha = 1; }
        ctx.save(); ctx.beginPath(); ctx.rect(0, cy - size * 1.05, W, size * 1.3); ctx.clip();
        const col = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff';
        const o = { size, family: fam, weight: wt, ls, color: col };
        if (L.fin === 'glass') Object.assign(o, { glow: rgba(L.A, .8), glowBlur: 60 });
        if (L.fin === 'line') Object.assign(o, { color: rgba('#ffffff', .0), stroke: L.A, strokeW: 4, glow: L.A, glowBlur: 26 });
        if (rise > 0) txt(ctx, word, CX, cy + (1 - rise) * size * 1.1, o);
        if (L.fin === 'line' && lt > c0 + .9) { ctx.save(); ctx.globalAlpha = ep(lt, c0 + .9, c0 + 1.5); txt(ctx, word, CX, cy, { ...o, color: '#fff', stroke: null, noBox: true }); ctx.restore(); }
        ctx.restore();
        ctx.restore();
        streak(ctx, CX, cy - size * .36, lt - c0 - .55, { len: 900, h: 3, color: rgba(L.A, 1) });
        if (s.kicker) { const ks = fitSize(env, ctx, s.kicker, L.lab[0], L.lab[1], MAXW - 80, 44, 26, .2); wordsIn(ctx, s.kicker.toUpperCase(), CX, cy - size - 40, lt - c0 - .55, { size: ks, family: L.lab[0], weight: L.lab[1], ls: .2, color: L.A, stagger: .06 }); }
        if (s.sub) { const ss = fitSize(env, ctx, s.sub, L.lab[0], L.lab[1], MAXW - 80, 38, 24, .1); txt(ctx, s.sub, CX, cy + 150, f(L, 'lab', ss, rgba('#ffffff', .7), { alpha: ep(lt, c0 + .9, c0 + 1.3) })); }
        sweep(ctx, lt, c0 + .7, .9, { alpha: .14 });
      };
    },

    // ============ CAST ============
    // two to four people, each a card with their face (or initials), name and role, arriving as the voice names them
    cast_lineup(env, s, i, T) {
      const ps = (s.people || []).slice(0, 4), n = ps.length, cs = ps.map((x, k) => at(env, i, T, x.cue, .3 + k * .8));
      const h = n <= 2 ? 300 : n === 3 ? 240 : 190, gap = n <= 2 ? 50 : 30, y0 = TOP + (BOTTOM - TOP - (h * n + gap * (n - 1))) / 2 + h / 2;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const cur = cs.reduce((a, c, j) => (lt >= c ? j : a), -1);
        ps.forEach((x, k) => {
          const d = lt - cs[k], y = y0 + k * (h + gap), side = (k % 2 ? 1 : -1) * (L.fin === 'print' ? .012 : 0);
          card(ctx, L, CX, y + drift(lt, k * 1.3) * .6, 840, h, d, { hi: k === cur && n > 1, alt: k % 2 === 1, tilt: side }, () => {
            const r = h * .36, px = -420 + 40 + r;
            portrait(env, ctx, L, env.img[x.image], x.name, px, 0, r, { fx: x.fx, fy: x.fy, zoom: x.zoom });
            const tx = px + r + 40, room = 420 - tx - 36;
            const ns = fitSize(env, ctx, x.name || '', L.name[0], L.name[1], room, n <= 2 ? 78 : 64, 30, L.name[2]);
            txt(ctx, x.name || '', tx, x.role ? -6 : ns * .34, f(L, 'name', ns, L.ink, { align: 'left' }));
            if (x.role) { const rs = fitSize(env, ctx, x.role, L.lab[0], L.lab[1], room, n <= 2 ? 36 : 30, 22, L.lab[2]); txt(ctx, x.role.toUpperCase(), tx, rs + 30, f(L, 'lab', rs, L.fin === 'bold' ? rgba(INK, .7) : L.fin === 'print' ? 'rgba(23,19,14,.6)' : L.A, { align: 'left', alpha: ep(d, .25, .55) })); }
          });
        });
      };
    },

    // one character in focus: a big portrait, the name and role, and two or three traits as bars that fill
    character_card(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .2), tr = (s.traits || []).slice(0, 3), cs = tr.map((x, k) => at(env, i, T, x.cue, .9 + k * .6));
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const top = s.heading ? 430 : 360, h = BOTTOM - top, cy = top + h / 2;
        card(ctx, L, CX, cy + drift(lt) * .5, 840, h, lt - c0, {}, () => {
          const pr = 140, py = -h / 2 + 60 + pr;
          portrait(env, ctx, L, env.img[s.image], s.name, 0, py, pr, { fx: s.fx, fy: s.fy, zoom: s.zoom });
          const ns = fitSize(env, ctx, s.name || '', L.name[0], L.name[1], 740, 92, 40, L.name[2]);
          txt(ctx, s.name || '', 0, py + pr + 40 + ns * .74, f(L, 'name', ns, L.ink));
          let y = py + pr + 40 + ns * .74;
          if (s.role) { y += 58; const rs = fitSize(env, ctx, s.role, L.lab[0], L.lab[1], 700, 34, 22, L.lab[2]); txt(ctx, s.role.toUpperCase(), 0, y, f(L, 'lab', rs, L.fin === 'bold' ? rgba(INK, .7) : L.fin === 'print' ? 'rgba(23,19,14,.62)' : L.A, { alpha: ep(lt - c0, .3, .6) })); }
          const rows = tr.length, rh = Math.min(90, (h / 2 - y - 40) / Math.max(1, rows));
          tr.forEach((x, k) => {
            const d = lt - cs[k]; if (d < 0) return;
            const ry = y + 70 + k * rh, p = ep(d, 0, .7, E.outExpo), v = clamp((Number(x.value) || 0) / 100);
            const ls = fitSize(env, ctx, x.label || '', L.lab[0], L.lab[1], 300, 34, 22, L.lab[2]);
            txt(ctx, (x.label || '').toUpperCase(), -360, ry + 12, f(L, 'lab', ls, L.ink, { align: 'left', alpha: clamp(d * 5) }));
            const bx = 0, bw = 360, bh = 20;
            ctx.save(); rrect(ctx, bx, ry - 8, bw, bh, 10); ctx.fillStyle = L.fin === 'bold' ? rgba(INK, .18) : L.fin === 'print' ? 'rgba(23,19,14,.12)' : 'rgba(255,255,255,.12)'; ctx.fill();
            rrect(ctx, bx, ry - 8, Math.max(bh, bw * v * p), bh, 10); ctx.fillStyle = L.fin === 'bold' ? INK : L.A;
            if (L.fin === 'glass' || L.fin === 'line') { ctx.shadowColor = L.A; ctx.shadowBlur = 18; }
            ctx.fill(); ctx.restore();
          });
        });
      };
    },

    // ============ TIME ============
    // then and now: the earlier picture in grey, the later one wipes in beside it in colour, the gap between them named
    then_now(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .2), c1 = at(env, i, T, s.now_cue, 1.4), Lf = s.left || {}, R = s.right || {};
      const grey = img => img ? env.memo('grey:' + (Lf.image || ''), () => filtered(img, 'grayscale(1) contrast(1.1) brightness(.85)')) : null;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const pw = 400, ph = 640, cy = 800, lx = CX - 215, rx = CX + 215;
        const side = (P, x, d, img, now) => card(ctx, L, x, cy + drift(lt, now ? 2 : 0) * .5, pw, ph, d, { hi: now, alt: !now, tilt: L.fin === 'print' ? (now ? .015 : -.015) : 0 }, () => {
          const ys = fitSize(env, ctx, String(P.year || ''), L.num[0], L.num[1], pw - 60, 120, 50, L.num[2]);
          txt(ctx, String(P.year || ''), 0, -ph / 2 + 40 + ys * .74, f(L, 'num', ys, now ? (L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : L.A) : L.ink));
          const iy = -ph / 2 + 70 + ys * .74, ih = ph - (iy + ph / 2) - 110;
          if (img) { ctx.save(); rrect(ctx, -pw / 2 + 24, iy, pw - 48, ih, L.fin === 'glass' ? 18 : 6); ctx.clip(); cover(ctx, img, -pw / 2 + 24, iy, pw - 48, ih, { fx: P.fx, fy: P.fy, zoom: 1.1 + .04 * Math.sin(lt * .4) }); ctx.restore(); }
          else { ctx.save(); rrect(ctx, -pw / 2 + 24, iy, pw - 48, ih, 10); ctx.fillStyle = L.fin === 'bold' ? rgba(INK, .12) : L.fin === 'print' ? 'rgba(23,19,14,.08)' : 'rgba(255,255,255,.05)'; ctx.fill(); ctx.restore(); }
          if (P.label) { const ls = fitSize(env, ctx, P.label, L.lab[0], L.lab[1], pw - 50, 38, 22, L.lab[2]); txt(ctx, P.label.toUpperCase(), 0, ph / 2 - 46, f(L, 'lab', ls, L.ink)); }
        });
        side(Lf, lx, lt - c0, grey(env.img[Lf.image]), false);
        // the wipe: the later side grows out of the line between them
        const wp = ep(lt, c1 - .05, c1 + .45, E.inOutCubic);
        if (wp > 0) { ctx.save(); ctx.beginPath(); ctx.rect(CX + 10, 0, (pw + 40) * wp, H); ctx.clip(); side(R, rx, lt - c1 + .4, env.img[R.image], true); ctx.restore(); }
        if (wp > 0 && wp < 1) { ctx.save(); ctx.fillStyle = '#fff'; ctx.shadowColor = L.A; ctx.shadowBlur = 40; ctx.fillRect(CX + 10 + (pw + 40) * wp - 3, cy - ph / 2 - 30, 6, ph + 60); ctx.restore(); }
        // the arrow and the gap, under the two cards
        const ap = ep(lt, c1 + .3, c1 + .8, E.outCubic);
        if (ap > 0) {
          ctx.save(); ctx.strokeStyle = L.A; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); const ax0 = lx, ax1 = lerp(lx, rx, ap), ay = cy + ph / 2 + 70;
          ctx.moveTo(ax0, ay); ctx.lineTo(ax1, ay); ctx.stroke(); ctx.beginPath(); ctx.moveTo(ax1 - 22, ay - 16); ctx.lineTo(ax1, ay); ctx.lineTo(ax1 - 22, ay + 16); ctx.stroke(); ctx.restore();
          if (s.gap_label) pill(ctx, s.gap_label.toUpperCase(), CX, cy + ph / 2 + 70, lt - c1 - .6, { size: 34, color: L.fin === 'bold' ? INK : '#fff', bg: L.fin === 'bold' ? L.A : '#111', border: L.A });
        }
        ring(ctx, rx, cy, lt - c1 - .45, { color: L.A, r0: 80, r1: 420, w: 10 });
      };
    },

    // a ruler of years slides under a fixed marker and stops on each year the voice names
    year_scrub(env, s, i, T) {
      const st = (s.stops || []).slice(0, 3), cs = st.map((x, k) => at(env, i, T, x.cue, .5 + k * 1.4));
      const y0 = Number(s.from) || (st[0] ? Number(st[0].year) - 6 : 2000), y1 = Number(s.to) || (st.length ? Number(st[st.length - 1].year) + 4 : 2026), PX = 34;
      const yearAt = lt => {                              // where the ruler stands: eases from stop to stop
        let y = y0;
        st.forEach((x, k) => { const p = ep(lt, cs[k] - .55, cs[k], E.inOutCubic); y = lerp(y, Number(x.year), p); });
        return y;
      };
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const yr = yearAt(lt), ry = 860, ent = ep(lt, 0, .5, E.outCubic);
        // the ruler band
        ctx.save(); ctx.globalAlpha = ent;
        if (L.fin === 'glass') panel(ctx, L, 40, ry - 90, W - 200, 200, { r: 34 });
        else if (L.fin === 'bold') { ctx.fillStyle = L.A; ctx.fillRect(0, ry - 90, W, 200); }
        else if (L.fin === 'print') { ctx.fillStyle = L.A; ctx.fillRect(0, ry - 76, W, 200); ctx.fillStyle = CREAM; ctx.fillRect(0, ry - 90, W, 200); ctx.fillStyle = PINK; ctx.fillRect(0, ry - 90, W, 3); ctx.fillRect(0, ry + 107, W, 3); }
        else { ctx.strokeStyle = rgba(L.A, .6); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, ry - 90); ctx.lineTo(W, ry - 90); ctx.moveTo(0, ry + 110); ctx.lineTo(W, ry + 110); ctx.stroke(); }
        ctx.beginPath(); ctx.rect(40, ry - 90, W - 200, 200); ctx.clip();
        const ink = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff';
        for (let y = Math.floor(y0 - 20); y <= y1 + 20; y++) {
          const x = CX + (y - yr) * PX; if (x < 0 || x > W) continue;
          const big = y % 10 === 0, mid = y % 5 === 0;
          ctx.strokeStyle = big ? ink : rgba(ink === INK ? '#000000' : ink, big ? 1 : mid ? .6 : .3); ctx.lineWidth = big ? 4 : 2;
          ctx.beginPath(); ctx.moveTo(x, ry - 70); ctx.lineTo(x, ry - 70 + (big ? 70 : mid ? 46 : 26)); ctx.stroke();
          if (big && Math.abs(x - CX) > 70) txt(ctx, String(y), x, ry + 70, { size: 34, family: 'Inter', weight: 700, color: rgba(ink === INK ? '#000000' : ink, .55), noBox: true });
        }
        ctx.restore(); ctx.globalAlpha = 1;
        // the fixed marker and the big year above it
        ctx.save(); ctx.fillStyle = L.fin === 'bold' ? '#fff' : L.A; ctx.shadowColor = L.A; ctx.shadowBlur = L.fin === 'bold' || L.fin === 'print' ? 0 : 24;
        ctx.fillRect(CX - 3, ry - 110, 6, 230); ctx.beginPath(); ctx.moveTo(CX - 20, ry - 124); ctx.lineTo(CX + 20, ry - 124); ctx.lineTo(CX, ry - 98); ctx.closePath(); ctx.fill(); ctx.restore();
        const moving = st.some((x, k) => lt > cs[k] - .55 && lt < cs[k]);
        const big = fitSize(env, ctx, '2026', L.num[0], L.num[1], 600, 230, 80, L.num[2]);
        txt(ctx, String(Math.round(yr)), CX, 690, f(L, 'num', big, '#fff', { glow: moving ? rgba(L.A, .9) : null, glowBlur: 40, alpha: ent }));
        // the label of the stop just reached (one at a time, so labels never stack)
        const cur = cs.reduce((a, c, j) => (lt >= c ? j : a), -1);
        if (cur >= 0) {
          const x = st[cur], d = lt - cs[cur], out = cur + 1 < st.length ? ep(lt, cs[cur + 1] - .6, cs[cur + 1] - .45) : 0;
          if (out < 1 && x.label) { const ls = fitSize(env, ctx, x.label, L.lab[0], L.lab[1], MAXW - 60, 60, 30, L.lab[2]);
            ctx.save(); ctx.globalAlpha = 1 - out; wordsIn(ctx, x.label.toUpperCase(), CX, 1110, d, f(L, 'lab', ls, L.A, { stagger: .06 })); ctx.restore(); ctx.globalAlpha = 1; }
          ring(ctx, CX, ry, d, { color: L.A, r0: 30, r1: 300, w: 10, d: .6 });
        }
      };
    },

    // ============ QUOTES ============
    // a short exchange as message bubbles (who said what to whom), each typed in after a moment of "..."
    dialogue(env, s, i, T) {
      const ls = (s.lines || []).slice(0, 4), n = ls.length, cs = ls.map((x, k) => at(env, i, T, x.cue, .4 + k * 1.1));
      const step = Math.min(230, (BOTTOM - TOP) / n), y0 = TOP + (BOTTOM - TOP - step * n) / 2 + 60;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        ls.forEach((x, k) => {
          const right = (x.side || (k % 2 ? 'right' : 'left')) === 'right', d = lt - cs[k], y = y0 + k * step;
          const typing = lt > cs[k] - .55 && d < 0;
          const size = fitSize(env, ctx, x.text || '', 'Inter', 800, 560, 50, 28);
          setFont(ctx, size, 'Inter', 800); const bw = Math.min(640, ctx.measureText(x.text || '').width + 80), bh = size + 60;
          const bx = right ? 910 - bw : 70, cxB = bx + bw / 2;
          if (typing) {                                  // the three dots before the words arrive
            ctx.save(); const tw = 140, tx = right ? 910 - tw : 70; ctx.globalAlpha = .9;
            panel(ctx, L, tx, y, tw, 70, { r: 35, alt: !right });
            for (let j = 0; j < 3; j++) { ctx.beginPath(); ctx.arc(tx + 38 + j * 32, y + 35, 9 * (.7 + .3 * Math.abs(Math.sin(lt * 7 - j))), 0, 7); ctx.fillStyle = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff'; ctx.fill(); }
            ctx.restore(); ctx.globalAlpha = 1;
          }
          if (d < 0) return;
          const p = ep(d, 0, .32, E.outBack);
          if (x.who) txt(ctx, x.who.toUpperCase(), right ? 905 : 75, y - 14, f(L, 'lab', 28, right ? L.A : rgba('#ffffff', .7), { align: right ? 'right' : 'left', alpha: clamp(d * 5) }));
          ctx.save(); ctx.translate(right ? bx + bw : bx, y + bh); ctx.scale(p, p); ctx.translate(-(right ? bx + bw : bx), -(y + bh)); ctx.globalAlpha = clamp(d * 6);
          const fillA = right ? L.A : null;
          if (L.fin === 'glass') { if (right) { ctx.save(); rrect(ctx, bx, y, bw, bh, bh / 2); ctx.fillStyle = L.A; ctx.shadowColor = rgba(L.A, .6); ctx.shadowBlur = 30; ctx.fill(); ctx.restore(); } else panel(ctx, L, bx, y, bw, bh, { r: bh / 2 }); }
          else if (L.fin === 'bold') { rrect(ctx, bx, y, bw, bh, 16); ctx.fillStyle = right ? L.A : L.B; ctx.fill(); }
          else if (L.fin === 'line') panel(ctx, L, bx, y, bw, bh, { r: bh / 2, alt: !right, hi: right, p: ep(d, 0, .4) });
          else panel(ctx, L, bx, y, bw, bh, { r: 22, alt: !right });
          // the tail of the bubble
          ctx.beginPath(); const tx = right ? bx + bw - 30 : bx + 30; ctx.moveTo(tx - 16, y + bh - 4); ctx.lineTo(tx + (right ? 26 : -26), y + bh + 22); ctx.lineTo(tx + 16, y + bh - 4); ctx.closePath();
          ctx.fillStyle = L.fin === 'glass' ? (right ? L.A : 'rgba(255,255,255,.1)') : L.fin === 'bold' ? (right ? L.A : L.B) : L.fin === 'print' ? CREAM : rgba(L.A, .13); ctx.fill();
          const ink = L.fin === 'glass' ? (fillA ? INK : '#fff') : L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff';
          txt(ctx, x.text || '', cxB, y + bh / 2 + size * .36, { size, family: 'Inter', weight: 800, color: ink });
          ctx.restore(); ctx.globalAlpha = 1;
        });
      };
    },

    // the line that matters, big, with a highlighter sweeping over its key word; who said it underneath
    line_highlight(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .2), cm = at(env, i, T, s.mark_cue, 1.1);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const [fam, wt, ls] = L.fin === 'glass' ? ['Inter', 900, -.01] : L.fin === 'line' ? ['Inter', 700, .02] : ['Anton', 400, .01];
        const { lines, size } = words2(env, ctx, String(s.text || ''), fam, wt, MAXW - 40, 120, 52, ls);
        const lh = size * 1.25, top = 800 - (lines.length - 1) * lh / 2;
        quoteMarks(ctx, CX, top - size - 110, 34 * ep(lt, c0 - .1, c0 + .3, E.outBack), rgba(L.A, L.fin === 'line' ? .6 : 1));
        const mark = String(s.mark || '').toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
        const hp = ep(lt, cm, cm + .45, E.inOutCubic);
        lines.forEach((line, k) => {
          const y = top + k * lh, ws = line.split(' ');
          setFont(ctx, size, fam, wt, ls); const gap = size * .28, widths = ws.map(w => ctx.measureText(w).width), tot = widths.reduce((a, b) => a + b, 0) + gap * (ws.length - 1);
          let x = CX - tot / 2;
          ws.forEach((w, j) => {                          // the highlighter behind the marked word
            if (mark && w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '') === mark && hp > 0) {
              ctx.save(); const hx = x - 12, hw = (widths[j] + 24) * hp;
              if (L.fin === 'line') { ctx.strokeStyle = L.A; ctx.lineWidth = 5; ctx.shadowColor = L.A; ctx.shadowBlur = 20; ctx.beginPath(); ctx.moveTo(hx, y + 18); ctx.lineTo(hx + hw, y + 18); ctx.stroke(); }
              else { ctx.fillStyle = L.fin === 'glass' ? rgba(L.A, .85) : L.A; ctx.translate(hx, y - size * .82); ctx.rotate(L.fin === 'print' ? -.02 : 0); rrect(ctx, 0, 0, hw, size * 1.02, L.fin === 'glass' ? 14 : 3); ctx.fill(); }
              ctx.restore();
            }
            x += widths[j] + gap;
          });
          const col = L.fin === 'print' ? CREAM : '#fff';
          wordsIn(ctx, ws, CX, y, lt - c0 - k * .25, { size, family: fam, weight: wt, ls, color: col, stagger: .07 });
        });
        if (s.by) { const by = `— ${String(s.by).toUpperCase()}`, bs = fitSize(env, ctx, by, L.lab[0], L.lab[1], MAXW - 80, 38, 24, L.lab[2]);
          txt(ctx, by, CX, top + (lines.length - 1) * lh + size * .6 + 90, f(L, 'lab', bs, L.A, { alpha: ep(lt, c0 + .6, c0 + 1) })); }
      };
    },

    // ============ COMPARISONS ============
    // two columns, a few rows: a tick, a cross or a short value on each side (the film against the book, two versions)
    spec_compare(env, s, i, T) {
      const rows = (s.rows || []).slice(0, 4), n = rows.length, cs = rows.map((x, k) => at(env, i, T, x.cue, .5 + k * .8)), cw = at(env, i, T, s.winner_cue, 99);
      const colX = [CX - 215, CX + 215], step = Math.min(190, (BOTTOM - 640) / Math.max(1, n));
      const cell = (ctx, L, v, x, y, p, left) => {
        const yes = v === true || v === 'yes', no = v === false || v === 'no';
        const col = yes ? L.A : no ? '#E5484D' : '#fff';
        if (yes) tick(ctx, x, y, 70, p, col, 10); else if (no) cross(ctx, x, y, 64, p, col, 10);
        else { const vs = fitSize(env, ctx, String(v ?? ''), L.num[0], L.num[1], 360, 64, 26, L.num[2]); txt(ctx, String(v ?? ''), x, y + vs * .34, f(L, 'num', vs, '#fff', { alpha: p })); }
      };
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        [s.left, s.right].forEach((title, k) => {
          const win = (s.winner === (k ? 'right' : 'left')) && lt >= cw;
          card(ctx, L, colX[k], 520, 400, 120, lt - .1 - k * .15, { hi: win, alt: k === 1 }, () => {
            const ts = fitSize(env, ctx, String(title || ''), L.name[0], L.name[1], 340, 56, 26, L.name[2]);
            txt(ctx, String(title || '').toUpperCase(), 0, ts * .36, f(L, 'name', ts, L.ink));
          });
          if (win) { crown(ctx, colX[k], 430 - 8 * Math.abs(Math.sin(lt * 3)), 34, L.A); ring(ctx, colX[k], 520, lt - cw, { color: L.A, r0: 60, r1: 320, w: 8 }); }
        });
        rows.forEach((x, k) => {
          const d = lt - cs[k]; if (d < 0) return;
          const y = 660 + k * step + step * .5, p = ep(d, 0, .45, E.outCubic);
          ctx.save(); ctx.globalAlpha = clamp(d * 5) * .5; ctx.strokeStyle = L.fin === 'print' ? CREAM : 'rgba(255,255,255,.25)'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.moveTo(90, y + step * .5 - 6); ctx.lineTo(890, y + step * .5 - 6); ctx.stroke(); ctx.restore(); ctx.globalAlpha = 1;
          const lsz = fitSize(env, ctx, x.label || '', L.lab[0], L.lab[1], 760, 32, 22, L.lab[2]);
          txt(ctx, (x.label || '').toUpperCase(), CX, y - step * .5 + lsz + 8, f(L, 'lab', lsz, L.fin === 'bold' ? L.B : rgba('#ffffff', .6), { alpha: clamp(d * 5) }));
          cell(ctx, L, x.left, colX[0], y + 26, p, true);
          cell(ctx, L, x.right, colX[1], y + 26, ep(d, .15, .6), false);
        });
      };
    },

    // a ranked list counted down to number one, which wears a crown
    rank_list(env, s, i, T) {
      const it = (s.items || []).slice(0, 5), n = it.length;
      // items are listed best first; they arrive from the last rank up to number one
      const cs = it.map((x, k) => at(env, i, T, x.cue, .4 + (n - 1 - k) * .8));
      const step = Math.min(170, (BOTTOM - TOP) / n), y0 = TOP + (BOTTOM - TOP - step * n) / 2 + step / 2;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        it.forEach((x, k) => {
          const d = lt - cs[k], y = y0 + k * step, first = k === 0, h = step - 26;
          card(ctx, L, CX, y, 840, h, d, { hi: first, alt: !first && k % 2 === 1 }, () => {
            const bx = -420 + 24, bs = h - 30;
            ctx.save(); rrect(ctx, bx, -bs / 2, bs, bs, L.fin === 'glass' ? 18 : 6);
            ctx.fillStyle = first ? (L.fin === 'bold' ? INK : L.A) : (L.fin === 'bold' ? rgba(INK, .18) : L.fin === 'print' ? 'rgba(23,19,14,.1)' : 'rgba(255,255,255,.1)'); ctx.fill(); ctx.restore();
            const rs = Math.min(bs * .7, 80);
            txt(ctx, String(k + 1), bx + bs / 2, rs * .36, { size: rs, family: 'Anton', weight: 400, color: first ? (L.fin === 'bold' ? L.A : INK) : L.ink });
            const valStr = x.value != null ? `${x.prefix || s.prefix || ''}${x.value}${x.unit ?? s.unit ?? ''}` : '';
            let vw = 0; if (valStr) { setFont(ctx, 46, L.num[0], L.num[1], L.num[2]); vw = ctx.measureText(valStr).width + 30; }
            const lx = bx + bs + 30, room = 420 - 30 - lx - vw;
            const ls = fitSize(env, ctx, x.label || '', L.name[0], L.name[1], room, first ? 64 : 54, 26, L.name[2]);
            txt(ctx, x.label || '', lx, ls * .36, f(L, 'name', ls, L.ink, { align: 'left' }));
            if (valStr) txt(ctx, valStr, 420 - 30, 16, f(L, 'num', 46, L.fin === 'bold' ? rgba(INK, .75) : L.fin === 'print' ? 'rgba(23,19,14,.7)' : L.A, { align: 'right', alpha: ep(d, .3, .6) }));
          });
          if (first && d > .3) { crown(ctx, CX - 420 + 24 + (h - 30) / 2, y - h / 2 - 12 - 6 * Math.abs(Math.sin(lt * 3)), 26, L.fin === 'bold' ? '#fff' : L.A); ring(ctx, CX, y, d - .35, { color: L.A, r0: 80, r1: 560, w: 10 }); }
        });
      };
    },

    // ============ REVEALS ============
    // a card shows what everyone thinks, then flips to show what is true
    twist_flip(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .2), cf = at(env, i, T, s.flip_cue, 1.4), F = s.front || {}, B = s.back || {};
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const fp = ep(lt, cf, cf + .55, E.inOutCubic), back = fp >= .5, sxs = Math.abs(Math.cos(fp * Math.PI)), [sx, sy] = shake(lt, hitsOf(cf + .55), 10);
        const e = enter(L, lt - c0); if (!e) return;
        const w = 780, h = 640, cy = 810 + drift(lt) * .5;
        ctx.save(); ctx.translate(CX + sx, cy + e.y + sy); ctx.rotate(e.r); ctx.scale(e.s * Math.max(.02, sxs), e.s); ctx.globalAlpha = e.a; fade(e.a);
        const P = back ? B : F;
        panel(ctx, L, -w / 2, -h / 2, w, h, { hi: back, alt: !back, p: e.p });
        if (!back && L.fin !== 'bold' && L.fin !== 'print') { ctx.globalAlpha = e.a * .5; }
        const kick = (P.kicker || (back ? 'WHAT IT WAS' : 'WHAT YOU SAW')).toUpperCase();
        const ks = fitSize(env, ctx, kick, L.lab[0], L.lab[1], w - 100, 38, 22, .2);
        const kcol = L.fin === 'bold' ? rgba(INK, .7) : L.fin === 'print' ? 'rgba(23,19,14,.6)' : back ? L.A : 'rgba(255,255,255,.6)';
        ctx.globalAlpha = e.a;
        txt(ctx, kick, 0, -h / 2 + 90, { size: ks, family: L.lab[0], weight: L.lab[1], ls: .2, color: kcol });
        const { lines, size } = words2(env, ctx, String(P.label || ''), L.name[0], L.name[1], w - 110, 130, 46, L.name[2]);
        const lh = size * 1.15; lines.forEach((ln, k) => txt(ctx, ln.toUpperCase(), 0, (k - (lines.length - 1) / 2) * lh + size * .36 + 30, f(L, 'name', size, back && L.fin === 'glass' ? '#fff' : L.ink)));
        if (!back) { ctx.save(); ctx.strokeStyle = L.fin === 'bold' ? rgba(INK, .4) : L.fin === 'print' ? 'rgba(23,19,14,.4)' : 'rgba(255,255,255,.35)'; ctx.setLineDash([18, 14]); ctx.lineWidth = 3; rrect(ctx, -w / 2 + 30, -h / 2 + 30, w - 60, h - 60, 20); ctx.stroke(); ctx.restore(); }
        ctx.restore(); ctx.globalAlpha = 1;
        ring(ctx, CX, cy, lt - cf - .55, { color: L.A, r0: 200, r1: 700, w: 14 });
        flash(ctx, lt, cf + .5, { alpha: .25, d: .25 });
      };
    },

    // darkness; a spotlight searches the frame and locks onto the thing that matters (on a still, or on the word itself)
    spotlight_reveal(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, 1.2), img = env.img[s.image], spot = s.spot || { x: .5, y: .5 };
      const box = { x: 90, y: 420, w: 800, h: 820 };
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        if (s.kicker) { const ks = fitSize(env, ctx, s.kicker, L.lab[0], L.lab[1], MAXW - 60, 46, 26, .2); wordsIn(ctx, s.kicker.toUpperCase(), CX, 330, lt, { size: ks, family: L.lab[0], weight: L.lab[1], ls: .2, color: L.A, stagger: .07 }); }
        const ib = [box.x + 10, box.y + 10, box.w - 20, box.h - 20], look = { fx: s.fx, fy: s.fy, zoom: 1.08 + .03 * Math.sin(lt * .5) };
        const [tx, ty] = img ? lensOn(img, ...ib, look, box.x + spot.x * box.w, box.y + spot.y * box.h, spot.on === 'thing') : [CX, 830];
        const find = ep(lt, c0 - .5, c0, E.inOutCubic);
        const wx = CX + Math.sin(lt * 1.6) * 260, wy = 830 + Math.cos(lt * 1.1) * 240;
        const lx = lerp(wx, tx, find), ly = lerp(wy, ty, find), r = lerp(150, img ? 190 : 330, ep(lt, c0, c0 + .4, E.outBack));
        if (img) { ctx.save(); const e = enter(L, lt + .3); panel(ctx, L, box.x, box.y, box.w, box.h, { r: 24, p: e ? e.p : 1 }); rrect(ctx, box.x + 10, box.y + 10, box.w - 20, box.h - 20, 18); ctx.clip();
          cover(ctx, img, ...ib, look); ctx.restore(); }
        else if (s.label) {
          const [fam, wt, ls] = L.fin === 'glass' ? ['Inter', 900, -.01] : ['Anton', 400, .01];
          const { lines, size } = words2(env, ctx, String(s.label).toUpperCase(), fam, wt, MAXW - 40, 170, 60, ls);
          lines.forEach((ln, k) => txt(ctx, ln, CX, 830 + (k - (lines.length - 1) / 2) * size * 1.12 + size * .36, { size, family: fam, weight: wt, ls, color: L.A }));
        }
        // the dark with a hole of light
        const dk = env.memo('spot-dark', () => makeCanvas(W, H)), d = dk.getContext('2d');
        d.globalCompositeOperation = 'source-over'; d.clearRect(0, 0, W, H); d.fillStyle = 'rgba(0,0,0,.9)'; d.fillRect(0, 0, W, H);
        d.globalCompositeOperation = 'destination-out'; const g = d.createRadialGradient(lx, ly, r * .55, lx, ly, r);
        g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); d.fillStyle = g; d.beginPath(); d.arc(lx, ly, r, 0, 7); d.fill();
        ctx.drawImage(dk, 0, 0);
        ctx.save(); ctx.globalCompositeOperation = 'lighter'; const lg = ctx.createRadialGradient(lx, ly, 0, lx, ly, r); lg.addColorStop(0, rgba(L.A, .16)); lg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = lg; ctx.fillRect(lx - r, ly - r, r * 2, r * 2); ctx.restore();
        ctx.save(); ctx.strokeStyle = rgba(L.A, .85 * find); ctx.lineWidth = L.fin === 'line' ? 3 : 6; ctx.setLineDash(L.fin === 'line' ? [14, 10] : []); ctx.beginPath(); ctx.arc(lx, ly, r * .82, 0, 7); ctx.stroke(); ctx.restore();
        ring(ctx, lx, ly, lt - c0, { color: L.A, r0: r * .8, r1: r * 2.2, w: 10 });
        if (img && s.label) { const below = ty < 840, py = below ? Math.min(1180, ty + r + 50) : Math.max(470, ty - r - 50);
          pill(ctx, String(s.label).toUpperCase(), inX(ctx, String(s.label).toUpperCase(), tx, py, 40), py, lt - c0 - .35, { size: 40, color: L.fin === 'bold' ? INK : '#fff', bg: L.fin === 'bold' ? L.A : '#0b0d12', border: L.A }); }
      };
    },

    // a line of text with one word blacked out; the bar is pulled away and the word is revealed
    redacted(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .2), cr = at(env, i, T, s.reveal_cue, 1.3);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const w = 840, h = 700, cy = 830, e = enter(L, lt - c0); if (!e) return;
        ctx.save(); ctx.translate(CX, cy + e.y); ctx.rotate(e.r + (L.fin === 'print' ? -.012 : 0)); ctx.scale(e.s, e.s); ctx.globalAlpha = e.a; fade(e.a);
        panel(ctx, L, -w / 2, -h / 2, w, h, { p: e.p, alt: true });
        const ink = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff', barCol = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : L.fin === 'line' ? rgba(L.A, .9) : 'rgba(0,0,0,.85)';
        if (s.kicker) { const ks = fitSize(env, ctx, s.kicker, L.lab[0], L.lab[1], w - 120, 34, 20, .22); txt(ctx, s.kicker.toUpperCase(), -w / 2 + 60, -h / 2 + 80, { size: ks, family: L.lab[0], weight: L.lab[1], ls: .22, color: L.fin === 'bold' ? rgba(INK, .7) : L.A, align: 'left' }); }
        // file lines with no words: the page look
        const r = rng(7); ctx.fillStyle = L.fin === 'bold' ? rgba(INK, .14) : L.fin === 'print' ? 'rgba(23,19,14,.12)' : 'rgba(255,255,255,.08)';
        for (const yy of [-h / 2 + 130, -h / 2 + 175, h / 2 - 150, h / 2 - 105]) { ctx.fillRect(-w / 2 + 60, yy, (w - 120) * (.55 + .45 * r()), 16); }
        const [fam, wt, ls] = L.fin === 'glass' ? ['Inter', 900, -.01] : L.fin === 'line' ? ['Inter', 700, .02] : ['Anton', 400, .01];
        const { lines, size } = words2(env, ctx, String(s.text || ''), fam, wt, w - 120, 96, 44, ls), lh = size * 1.3;
        const hide = String(s.hide || '').toLowerCase().replace(/[^\p{L}\p{N}]/gu, ''), rp = ep(lt, cr, cr + .45, E.inOutCubic);
        lines.forEach((line, k) => {
          const y = (k - (lines.length - 1) / 2) * lh + size * .36, ws = line.split(' ');
          setFont(ctx, size, fam, wt, ls); const gap = size * .28, wd = ws.map(x => ctx.measureText(x).width), tot = wd.reduce((a, b) => a + b, 0) + gap * (ws.length - 1);
          let x = -tot / 2;
          ws.forEach((wrd, j) => {
            const isHidden = hide && wrd.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '') === hide;
            if (!isHidden || rp > 0) txt(ctx, wrd, x, y, { size, family: fam, weight: wt, ls, align: 'left', color: isHidden ? (L.fin === 'bold' ? '#fff' : L.A) : ink, glow: isHidden && L.fin !== 'print' && L.fin !== 'bold' ? L.A : null, glowBlur: 30 });
            if (isHidden && rp < 1) {                    // the bar, pulled away to the right
              const bx = x - 10 + (wd[j] + 20) * rp, bw = (wd[j] + 20) * (1 - rp);
              ctx.save(); ctx.fillStyle = barCol; if (L.fin === 'glass') { ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 20; }
              rrect(ctx, bx, y - size * .82, bw, size * 1.02, L.fin === 'glass' ? 12 : 2); ctx.fill();
              if (L.fin === 'line') { ctx.save(); ctx.clip(); ctx.strokeStyle = 'rgba(0,0,0,.5)'; ctx.lineWidth = 4; for (let hx = bx - 60; hx < bx + bw; hx += 16) { ctx.beginPath(); ctx.moveTo(hx, y + size * .2); ctx.lineTo(hx + 60, y - size * .82); ctx.stroke(); } ctx.restore(); }
              ctx.restore();
            }
            x += wd[j] + gap;
          });
        });
        ctx.restore(); ctx.globalAlpha = 1;
        if (s.stamp && lt > cr + .4) {                    // an optional stamp, slammed at an angle in the empty corner
          ctx.save(); ctx.translate(CX + 160, cy + h / 2 - 50); ctx.rotate(-.14);
          const sp = ep(lt, cr + .4, cr + .7, E.outBack), st = String(s.stamp).toUpperCase(), ss = fitSize(env, ctx, st, 'Anton', 400, 280, 64, 30);
          ctx.scale(lerp(2, 1, sp), lerp(2, 1, sp)); ctx.globalAlpha = clamp(sp * 2); setFont(ctx, ss, 'Anton', 400); const sw = ctx.measureText(st).width + 50;
          ctx.strokeStyle = L.A; ctx.lineWidth = 6; ctx.strokeRect(-sw / 2, -ss * .9, sw, ss * 1.25);
          txt(ctx, st, 0, ss * .1, { size: ss, family: 'Anton', weight: 400, color: L.A, free: true }); ctx.restore(); ctx.globalAlpha = 1;
        }
        flash(ctx, lt, cr + .4, { alpha: .14, d: .2 });
      };
    },

    // ============ PLACES ============
    // a drawn map: a route travels between two to four places, a pin drops at each with its name
    map_route(env, s, i, T) {
      const st = (s.stops || []).slice(0, 4), cs = st.map((x, k) => at(env, i, T, x.cue, .4 + k * 1.1));
      const box = { x: 90, y: TOP + 10, w: 800, h: BOTTOM - TOP - 70 }, P = st.map(x => [box.x + 60 + clamp(Number(x.x)) * (box.w - 120), box.y + 60 + clamp(Number(x.y)) * (box.h - 120)]);
      const path = (u) => {                               // a smooth curve through the stops, u from 0 to n-1
        const k = Math.min(P.length - 2, Math.max(0, Math.floor(u))), q = u - k, a = P[k], b = P[k + 1];
        if (!b) return a;
        const mx = (a[0] + b[0]) / 2 + (b[1] - a[1]) * .25, my = (a[1] + b[1]) / 2 - (b[0] - a[0]) * .25;
        const x = (1 - q) * (1 - q) * a[0] + 2 * (1 - q) * q * mx + q * q * b[0], y = (1 - q) * (1 - q) * a[1] + 2 * (1 - q) * q * my + q * q * b[1];
        return [x, y];
      };
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const e = enter(L, lt + .2);
        ctx.save(); if (e) ctx.globalAlpha = e.a;
        panel(ctx, L, box.x, box.y, box.w, box.h, { r: 28, p: e ? e.p : 1, alt: true });
        ctx.beginPath(); rrect(ctx, box.x + 6, box.y + 6, box.w - 12, box.h - 12, 24); ctx.clip();
        // contour lines and a faint grid: an invented landscape, never a real map's artwork
        const lineCol = L.fin === 'bold' ? rgba(INK, .16) : L.fin === 'print' ? 'rgba(23,19,14,.13)' : rgba(L.A, .12);
        ctx.strokeStyle = lineCol; ctx.lineWidth = 2;
        for (let k = 0; k < 9; k++) { ctx.beginPath(); for (let x = box.x; x <= box.x + box.w; x += 20) { const y = box.y + 80 + k * 90 + Math.sin(x * .008 + k * 1.3 + t * .2) * 26 + Math.sin(x * .021 + k) * 10; x === box.x ? ctx.moveTo(x, y) : ctx.lineTo(x, y); } ctx.stroke(); }
        ctx.strokeStyle = L.fin === 'bold' ? rgba(INK, .08) : L.fin === 'print' ? 'rgba(23,19,14,.07)' : 'rgba(255,255,255,.05)';
        for (let x = box.x; x < box.x + box.w; x += 80) { ctx.beginPath(); ctx.moveTo(x, box.y); ctx.lineTo(x, box.y + box.h); ctx.stroke(); }
        for (let y = box.y; y < box.y + box.h; y += 80) { ctx.beginPath(); ctx.moveTo(box.x, y); ctx.lineTo(box.x + box.w, y); ctx.stroke(); }
        // the route, drawn up to where the traveller is
        let u = 0; st.forEach((x, k) => { if (k > 0) u = lerp(u, k, ep(lt, cs[k] - .9, cs[k], E.inOutCubic)); });
        const routeCol = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : L.A;
        if (P.length > 1 && lt >= cs[0]) {
          ctx.save(); ctx.strokeStyle = routeCol; ctx.lineWidth = L.fin === 'line' ? 4 : 7; ctx.lineCap = 'round'; ctx.setLineDash(L.fin === 'print' ? [20, 14] : []);
          if (L.fin === 'glass' || L.fin === 'line') { ctx.shadowColor = L.A; ctx.shadowBlur = 22; }
          ctx.beginPath(); const N = Math.max(2, Math.ceil(u * 40)); for (let j = 0; j <= N; j++) { const [x, y] = path(u * j / N); j ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.restore();
          const [hx, hy] = path(u); ctx.save(); ctx.fillStyle = '#fff'; ctx.shadowColor = L.A; ctx.shadowBlur = 30; ctx.beginPath(); ctx.arc(hx, hy, 13 + 3 * Math.sin(lt * 8), 0, 7); ctx.fill(); ctx.restore();
        }
        ctx.restore(); ctx.globalAlpha = 1;
        // pins and their names (names step aside so they never sit on each other)
        const keep = [];
        st.forEach((x, k) => {
          const d = lt - cs[k]; if (d < 0) return;
          const [px, py] = P[k], drop = ep(d, 0, .4, E.outBack);
          pinShape(ctx, px, py - (1 - drop) * 200, 52, k === st.length - 1 ? L.A : (L.fin === 'bold' ? INK : L.B), L.fin === 'print' ? CREAM : '#0b0d12');
          ring(ctx, px, py, d - .35, { color: L.A, r0: 10, r1: 130, w: 6, d: .5 });
          if (x.label) pill(ctx, String(x.label).toUpperCase(), inX(ctx, String(x.label).toUpperCase(), px, py + 46, 32), py + 46, d - .25, { size: 32, color: L.fin === 'bold' ? INK : '#fff', bg: L.fin === 'bold' ? L.A : '#0b0d12', border: L.A, keep });
        });
        if (s.distance) {
          const D = s.distance, cd = at(env, i, T, D.cue, cs[cs.length - 1] ?? 1), p = ep(lt, cd, cd + 1, E.outExpo);
          if (lt >= cd) { const str = `${fmt((Number(D.to) || 0) * p)} ${D.unit || ''}`.trim(); txt(ctx, str, box.x + box.w - 30, box.y + box.h - 30, f(L, 'num', 52, L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff', { align: 'right' })); }
        }
      };
    },

    // one place: a pin drops onto a dotted globe with a radar sweep; the place name and its coordinates type in
    location_pin(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .5);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const cy = 760, R = 330, e = enter(L, lt + .2), dotCol = L.fin === 'print' ? PINK : L.fin === 'bold' ? INK : '#fff';
        ctx.save(); if (e) { ctx.globalAlpha = e.a; ctx.translate(CX, cy + e.y); ctx.scale(e.s, e.s); } else ctx.translate(CX, cy);
        if (L.fin === 'bold') { ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fillStyle = L.A; ctx.fill(); }
        if (L.fin === 'print') { ctx.beginPath(); ctx.arc(14, 14, R, 0, 7); ctx.fillStyle = L.A; ctx.fill(); ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.fillStyle = CREAM; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = PINK; ctx.stroke(); }
        if (L.fin === 'glass') panel(ctx, L, -R, -R, R * 2, R * 2, { r: R });
        if (L.fin === 'line') { ctx.strokeStyle = rgba(L.A, .7); ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(0, 0, R, 0, 7); ctx.stroke();
          for (const k of [.3, .6, .85]) { ctx.beginPath(); ctx.ellipse(0, 0, R * k, R, 0, 0, 7); ctx.stroke(); } ctx.beginPath(); ctx.moveTo(-R, 0); ctx.lineTo(R, 0); ctx.stroke(); }
        // the dotted globe, slowly turning
        const spin = t * .15;
        for (let la = -80; la <= 80; la += 10) for (let lo = 0; lo < 360; lo += 10) {
          const phi = la * Math.PI / 180, lam = lo * Math.PI / 180 + spin, z = Math.cos(phi) * Math.cos(lam); if (z < 0) continue;
          const x = Math.cos(phi) * Math.sin(lam) * (R - 26), y = -Math.sin(phi) * (R - 26), lit = Math.hypot(x, y) < 70 * ep(lt, c0 + .2, c0 + 1.2);
          ctx.fillStyle = lit ? L.fin === 'bold' ? '#fff' : L.A : rgba(dotCol === INK ? '#000000' : dotCol, .12 + .35 * z); ctx.beginPath(); ctx.arc(x, y, 3.2 + 2 * z, 0, 7); ctx.fill();
        }
        // the radar sweep
        ctx.save(); ctx.rotate(lt * 1.4); const g = ctx.createLinearGradient(0, 0, R, 0); g.addColorStop(0, rgba(L.A, .0)); g.addColorStop(1, rgba(L.fin === 'bold' ? '#ffffff' : L.A, .28));
        ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, R - 8, -.5, 0); ctx.closePath(); ctx.fillStyle = g; ctx.fill(); ctx.restore();
        ctx.restore(); ctx.globalAlpha = 1;
        const d = lt - c0, drop = ep(d, 0, .5, E.outBack);
        if (d >= 0) { for (const k of [0, .35, .7]) ring(ctx, CX, cy, d - .45 - k, { color: L.A, r0: 20, r1: 320, w: 6, d: .9 });
          ctx.save(); ctx.globalAlpha = .4 * drop; ctx.fillStyle = '#000'; ctx.beginPath(); ctx.ellipse(CX, cy + 4, 30 * drop, 9 * drop, 0, 0, 7); ctx.fill(); ctx.restore(); ctx.globalAlpha = 1;
          pinShape(ctx, CX, cy - (1 - drop) * 420, 92, L.fin === 'bold' ? '#fff' : L.A, L.fin === 'print' ? CREAM : '#0b0d12'); }
        if (s.place) { const ps = fitSize(env, ctx, String(s.place).toUpperCase(), L.name[0], L.name[1], MAXW - 40, 104, 40, L.name[2]); slam(ctx, String(s.place).toUpperCase(), CX, 1185, d - .45, { size: ps, family: L.name[0], weight: L.name[1], ls: L.name[2], color: '#fff' }); }
        if (s.sub) { const str = String(s.sub), n = Math.round(str.length * ep(lt, c0 + .8, c0 + 1.6)); if (n > 0) txt(ctx, str.slice(0, n), CX, 1255, { size: 32, family: 'Inter', weight: 700, ls: .14, color: L.A }); }
      };
    },

    // ============ CHAPTERS ============
    // a section break: a big number rises, the chapter's name slides in beside a row of progress marks
    chapter_card(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .1), num = String(s.number ?? 1).padStart(2, '0'), of = Number(s.of) || 0;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        const rise = ep(lt, c0, c0 + .55, E.outExpo), cy = 840;
        const [fam, wt] = L.fin === 'glass' ? ['Inter', 900] : ['Anton', 400], size = 440;
        if (s.kicker) { const ks = fitSize(env, ctx, s.kicker, L.lab[0], L.lab[1], MAXW, 40, 24, .3); txt(ctx, s.kicker.toUpperCase(), CX, cy - size * .78 - 40, { size: ks, family: L.lab[0], weight: L.lab[1], ls: .3, color: L.A, alpha: ep(lt, c0 + .2, c0 + .5) }); }
        if (L.fin === 'bold' || L.fin === 'print') { setFont(ctx, size, fam, wt); const w = ctx.measureText(num).width + 80, hh = size * .86, p = ep(lt, c0 - .05, c0 + .3, E.inOutCubic);
          if (L.fin === 'print') { ctx.fillStyle = L.A; ctx.fillRect(CX - w / 2 + 16, cy - hh + 30 + 16, w * p, hh); }
          ctx.fillStyle = L.fin === 'bold' ? L.A : CREAM; ctx.fillRect(CX - w / 2, cy - hh + 30, w * p, hh); }
        ctx.save(); ctx.beginPath(); ctx.rect(0, cy - size * .9, W, size * 1.05); ctx.clip();
        const col = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff';
        const o = { size, family: fam, weight: wt, color: col, ls: -.01 };
        if (L.fin === 'line') Object.assign(o, { color: 'rgba(255,255,255,0)', stroke: L.A, strokeW: 5, glow: L.A, glowBlur: 30 });
        if (L.fin === 'glass') Object.assign(o, { glow: rgba(L.A, .7), glowBlur: 70 });
        txt(ctx, num, CX, cy + (1 - rise) * size, o);
        ctx.restore();
        if (s.title) { const ts = fitSize(env, ctx, s.title.toUpperCase(), L.name[0], L.name[1], MAXW - 40, 96, 40, L.name[2]);
          wordsIn(ctx, s.title.toUpperCase(), CX, cy + 170, lt - c0 - .35, { size: ts, family: L.name[0], weight: L.name[1], ls: L.name[2], color: L.fin === 'print' ? CREAM : '#fff', stagger: .08 }); }
        if (of > 1) { const n = Math.min(of, 8), w = 70, g = 16, x0 = CX - (n * w + (n - 1) * g) / 2;
          for (let k = 0; k < n; k++) { const p = ep(lt, c0 + .5 + k * .05, c0 + .8 + k * .05); ctx.fillStyle = k < Number(s.number) ? L.A : 'rgba(255,255,255,.18)'; ctx.globalAlpha = p; rrect(ctx, x0 + k * (w + g), cy + 250, w, 10, 5); ctx.fill(); } ctx.globalAlpha = 1; }
        streak(ctx, CX, cy - size * .3, lt - c0 - .5, { len: 800, h: 3, color: rgba(L.A, 1) });
      };
    },

    // ============ ENDINGS ============
    // the payoff in two to four words, sealed: a stamp, a badge, a seal or an ink mark, by finish
    payoff_stamp(env, s, i, T) {
      const c0 = at(env, i, T, s.cue, .4);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        if (s.kicker) { const ks = fitSize(env, ctx, s.kicker, L.lab[0], L.lab[1], MAXW - 40, 48, 26, .16); wordsIn(ctx, s.kicker.toUpperCase(), CX, 560, lt - .1, { size: ks, family: L.lab[0], weight: L.lab[1], ls: .16, color: '#fff', stagger: .07 }); }
        const d = lt - c0, cy = 860, [sx, sy] = shake(lt, hitsOf(c0 + .22), 14); if (d < 0) return;
        const sp = L.fin === 'line' ? ep(d, 0, .6, E.outCubic) : ep(d, 0, .26, E.outQuad), sc = L.fin === 'line' ? 1 : lerp(2.3, 1, sp);
        const text = String(s.text || '').toUpperCase(), fam = L.fin === 'glass' ? 'Inter' : 'Anton', wt = L.fin === 'glass' ? 900 : 400;
        const { lines, size } = words2(env, ctx, text, fam, wt, L.fin === 'line' ? 460 : 640, 110, 40);
        ctx.save(); ctx.translate(CX + sx, cy + sy); ctx.rotate(L.fin === 'bold' || L.fin === 'print' ? -.08 : 0); ctx.scale(sc, sc); ctx.globalAlpha = clamp(sp * 2);
        const lh = size * (L.fin === 'bold' || L.fin === 'print' ? 1.28 : 1.1), th = lh * lines.length;   // tilted lines need more air
        setFont(ctx, size, fam, wt); const tw = Math.max(...lines.map(x => ctx.measureText(x).width));
        if (L.fin === 'glass') { panel(ctx, L, -tw / 2 - 90, -th / 2 - 60, tw + 180, th + 120, { r: (th + 120) / 2, hi: true }); tick(ctx, -tw / 2 - 30, 0, 46, ep(d, .25, .6), L.A, 8); }
        else if (L.fin === 'bold') { ctx.fillStyle = L.A; ctx.fillRect(-tw / 2 - 60, -th / 2 - 50, tw + 120, th + 100); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.strokeRect(-tw / 2 - 40, -th / 2 - 30, tw + 80, th + 60); }
        else if (L.fin === 'line') { const r = Math.max(tw, th) / 2 + 90; ctx.strokeStyle = L.A; ctx.shadowColor = L.A; ctx.shadowBlur = 24; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.arc(0, 0, r, -Math.PI / 2, -Math.PI / 2 + sp * Math.PI * 2); ctx.stroke(); ctx.setLineDash([10, 12]); ctx.lineDashOffset = -lt * 30; ctx.beginPath(); ctx.arc(0, 0, r + 26, 0, 7); ctx.stroke(); ctx.setLineDash([]); ctx.shadowBlur = 0; }
        else { const r = rng(5); ctx.strokeStyle = L.A; ctx.lineWidth = 9; ctx.beginPath();          // a rubber stamp: a rough double border in ink
          for (let k = 0; k <= 40; k++) { const a = k / 40, x = -tw / 2 - 50 + (tw + 100) * a + (r() - .5) * 4; k ? ctx.lineTo(x, -th / 2 - 40 + (r() - .5) * 5) : ctx.moveTo(x, -th / 2 - 40); }
          ctx.lineTo(tw / 2 + 50, th / 2 + 40); ctx.lineTo(-tw / 2 - 50, th / 2 + 40); ctx.closePath(); ctx.stroke(); }
        const col = L.fin === 'bold' ? INK : L.fin === 'print' ? L.A : '#fff';
        lines.forEach((ln, k) => txt(ctx, ln, 0, (k - (lines.length - 1) / 2) * lh + size * .36, { size, family: fam, weight: wt, color: col, free: true }));
        ctx.restore(); ctx.globalAlpha = 1;
        if (L.fin !== 'line') { ring(ctx, CX, cy, d - .24, { color: L.A, r0: 120, r1: 760, w: 18 }); flash(ctx, lt, c0 + .24, { alpha: .22, d: .22 }); }
        if (L.fin === 'print' && d > .24) { const r = rng(9); ctx.save(); ctx.fillStyle = rgba(L.A, .7); for (let k = 0; k < 14; k++) { const a = r() * 6.28, rr = 260 + r() * 160; ctx.globalAlpha = .7 * (1 - ep(d, .24, 1.2)); ctx.beginPath(); ctx.arc(CX + Math.cos(a) * rr, cy + Math.sin(a) * rr * .6, 4 + r() * 10, 0, 7); ctx.fill(); } ctx.restore(); ctx.globalAlpha = 1; }
      };
    },

    // ============ PROCESS ============
    // the steps or conditions, ticked off one by one (done, not done, or still waiting)
    checklist(env, s, i, T) {
      const it = (s.items || []).slice(0, 5), n = it.length, cs = it.map((x, k) => at(env, i, T, x.cue, .4 + k * .8));
      const step = Math.min(170, (BOTTOM - TOP) / n), y0 = TOP + (BOTTOM - TOP - step * n) / 2 + step / 2;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        it.forEach((x, k) => {
          const d = lt - cs[k], y = y0 + k * step, h = step - 30, state = x.state || 'yes';
          const shown = lt > cs[k] - .5;                  // each row is set out a moment early, empty, then ticked on its word
          if (!shown) return;
          card(ctx, L, CX, y, 840, h, lt - cs[k] + .5, { hi: d >= 0 && state === 'yes' && k === cs.reduce((a, c, j) => (lt >= c ? j : a), -1), alt: k % 2 === 1 }, () => {
            const bx = -420 + 30 + 40, bs = Math.min(76, h - 30);
            ctx.save(); rrect(ctx, bx - bs / 2, -bs / 2, bs, bs, L.fin === 'glass' ? bs / 2 : 8); ctx.lineWidth = 4;
            ctx.strokeStyle = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : 'rgba(255,255,255,.55)'; ctx.stroke(); ctx.restore();
            const p = ep(d, 0, .4, E.outCubic), col = L.fin === 'bold' ? INK : L.fin === 'print' ? L.A : L.A;
            if (state === 'yes') tick(ctx, bx, 0, bs * .9, p, col, 8);
            else if (state === 'no') cross(ctx, bx, 0, bs * .8, p, '#E5484D', 8);
            else if (d >= 0) for (let j = 0; j < 3; j++) { ctx.beginPath(); ctx.arc(bx - 18 + j * 18, 0, 5 * (.6 + .4 * Math.abs(Math.sin(lt * 5 - j))), 0, 7); ctx.fillStyle = L.ink; ctx.fill(); }
            const ls = fitSize(env, ctx, x.label || '', L.name[0], L.name[1], 840 - 160 - 60, Math.min(62, h * .5), 26, L.name[2]);
            txt(ctx, x.label || '', bx + bs / 2 + 40, ls * .36, f(L, 'name', ls, L.ink, { align: 'left', alpha: d >= 0 ? 1 : .45 }));
            if (state === 'no' && p >= 1) { setFont(ctx, ls, L.name[0], L.name[1], L.name[2]); const w = ctx.measureText(x.label || '').width; ctx.fillStyle = '#E5484D'; ctx.fillRect(bx + bs / 2 + 40, -4, w * ep(d, .4, .7), 6); }
          });
        });
      };
    },

    // ============ TENSION ============
    // a heart monitor: the trace runs, the rate climbs, and it spikes on the moments the voice names
    heartbeat(env, s, i, T) {
      const pk = (s.peaks || []).slice(0, 3), cs = pk.map((x, k) => at(env, i, T, x.cue, .8 + k * 1.2)), dur = Math.max(1, T.end - T.start);
      const b0 = Number((s.bpm || [])[0]) || 72, b1 = Number((s.bpm || [])[1]) || 140;
      const phase = tt => b0 / 60 * tt + (b1 - b0) / 60 * tt * tt / (2 * dur);
      const wave = q => { q -= Math.floor(q); return .12 * Math.exp(-((q - .12) ** 2) / .0015) - .18 * Math.exp(-((q - .27) ** 2) / .0002) + 1 * Math.exp(-((q - .3) ** 2) / .00025) - .3 * Math.exp(-((q - .33) ** 2) / .0003) + .22 * Math.exp(-((q - .55) ** 2) / .004); };
      const sig = tt => wave(phase(Math.max(0, tt))) + cs.reduce((a, c) => a + 2.2 * Math.exp(-((tt - c) ** 2) / .0025) - .9 * Math.exp(-((tt - c - .07) ** 2) / .0015), 0);
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const box = { x: 90, y: 500, w: 800, h: 520 }, e = enter(L, lt + .2);
        ctx.save(); if (e) ctx.globalAlpha = e.a; fade(e.a);
        panel(ctx, L, box.x, box.y, box.w, box.h, { r: 26, p: e ? e.p : 1 });
        const gridCol = L.fin === 'bold' ? rgba(INK, .14) : L.fin === 'print' ? 'rgba(23,19,14,.1)' : rgba(L.A, .1);
        ctx.strokeStyle = gridCol; ctx.lineWidth = 1.5;
        for (let x = box.x + 40; x < box.x + box.w; x += 40) { ctx.beginPath(); ctx.moveTo(x, box.y + 110); ctx.lineTo(x, box.y + box.h - 30); ctx.stroke(); }
        for (let y = box.y + 110; y < box.y + box.h - 20; y += 40) { ctx.beginPath(); ctx.moveTo(box.x + 20, y); ctx.lineTo(box.x + box.w - 20, y); ctx.stroke(); }
        // the trace: the newest moment at the head, older moments to the left
        const base = box.y + 330, amp = 150, speed = 360, head = box.x + box.w - 70, col = L.fin === 'bold' ? INK : L.fin === 'print' ? L.A : L.A;
        ctx.save(); ctx.beginPath(); ctx.rect(box.x + 20, box.y + 100, box.w - 40, box.h - 120); ctx.clip();
        ctx.strokeStyle = col; ctx.lineWidth = L.fin === 'line' ? 3 : 5; ctx.lineJoin = 'round';
        if (L.fin === 'glass' || L.fin === 'line') { ctx.shadowColor = L.A; ctx.shadowBlur = 20; }
        ctx.beginPath();
        for (let x = box.x + 20; x <= head; x += 3) { const tt = lt - (head - x) / speed, y = base - sig(tt) * amp * (tt < 0 ? 0 : 1); x === box.x + 20 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
        ctx.stroke(); ctx.restore();
        const hy = base - sig(lt) * amp; ctx.save(); ctx.fillStyle = '#fff'; ctx.shadowColor = L.A; ctx.shadowBlur = 30; ctx.beginPath(); ctx.arc(head, hy, 11, 0, 7); ctx.fill(); ctx.restore();
        // the rate, top right of the monitor, with a heart that beats with it
        const bpm = Math.round(lerp(b0, b1, clamp(lt / dur))), q = phase(lt) % 1, beat = Math.exp(-((q - .3) ** 2) / .003);
        heart(ctx, box.x + box.w - 250, box.y + 62, 32 * (1 + .25 * beat), L.fin === 'bold' ? INK : '#E5484D');
        txt(ctx, String(bpm), box.x + box.w - 40, box.y + 84, f(L, 'num', 64, L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : '#fff', { align: 'right' }));
        if (s.label) { const ls = fitSize(env, ctx, s.label, L.lab[0], L.lab[1], 420, 32, 20, L.lab[2]); txt(ctx, s.label.toUpperCase(), box.x + 40, box.y + 74, f(L, 'lab', ls, L.fin === 'bold' ? rgba(INK, .7) : L.fin === 'print' ? 'rgba(23,19,14,.62)' : L.A, { align: 'left' })); }
        ctx.restore(); ctx.globalAlpha = 1;
        // the name of the peak just hit, under the monitor (one at a time)
        const cur = cs.reduce((a, c, j) => (lt >= c ? j : a), -1);
        if (cur >= 0 && pk[cur].label) { const d = lt - cs[cur], ls = fitSize(env, ctx, pk[cur].label.toUpperCase(), L.name[0], L.name[1], MAXW - 40, 90, 36, L.name[2]);
          slam(ctx, pk[cur].label.toUpperCase(), CX, 1170, d, { size: ls, family: L.name[0], weight: L.name[1], ls: L.name[2], color: '#fff' });
          flash(ctx, lt, cs[cur], { alpha: .2, d: .18, color: '#E5484D' }); }
      };
    },

    // ============ CAST: who is related to whom ============
    // a family tree (Boss, 13 Dec: "a family tree diagram of how the family works"): people as cards in up to three rows
    // (generations), drawn in as the voice names them; lines grow between them (child, married, rival); one person is
    // crowned at the payoff. Up to 7 people, at most 3 to a row, so every name stays big.
    family_tree(env, s, i, T) {
      const ps = (s.people || []).slice(0, 7), ids = ps.map((x, k) => String(x.id || k));
      const cs = ps.map((x, k) => at(env, i, T, x.cue, .3 + k * .7));
      const gens = [...new Set(ps.map(x => clamp(Math.round(Number(x.gen) || 0), 0, 2)))].sort();
      const rows = gens.map(g => ps.map((x, k) => k).filter(k => clamp(Math.round(Number(ps[k].gen) || 0), 0, 2) === g).slice(0, 3));
      const top = s.heading ? 470 : 420, rh = rows.length > 2 ? 220 : 260, gap = rows.length > 2 ? 50 : 120;
      const y0 = top + (BOTTOM - 60 - top - (rows.length * rh + (rows.length - 1) * gap)) / 2 + rh / 2;
      const pos = {};
      rows.forEach((row, r) => row.forEach((k, j) => {
        const n = row.length, w = n === 1 ? 520 : n === 2 ? 410 : 290, span = n * w + (n - 1) * 24;
        pos[k] = { x: CX - span / 2 + w / 2 + j * (w + 24), y: y0 + r * (rh + gap), w, h: rh };
      }));
      const byId = id => ids.indexOf(String(id));
      const links = (s.links || []).map(l => ({ ...l, a: byId(l.from), b: byId(l.to) })).filter(l => l.a >= 0 && l.b >= 0 && pos[l.a] && pos[l.b]);
      const lc = links.map(l => l.cue ? at(env, i, T, l.cue, Math.max(cs[l.a], cs[l.b])) : Math.max(cs[l.a], cs[l.b]) + .15);
      const F = s.focus || {}, fk = byId(F.id), fc = fk >= 0 ? at(env, i, T, F.cue, cs[fk] + 1) : Infinity;
      return (ctx, lt, t) => {
        K.stage(env, ctx, t); fade(1); const L = Lk(env, s);
        heading(env, ctx, L, s.heading, lt, CX, MAXW);
        const lineCol = L.fin === 'bold' ? INK : L.fin === 'print' ? PINK : L.A;
        // the lines first, under the cards
        links.forEach((l, j) => {
          const p = ep(lt, lc[j], lc[j] + .7, E.inOutCubic); if (p <= 0) return;
          const A = pos[l.a], B = pos[l.b], type = l.type || 'child';
          ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
          ctx.strokeStyle = type === 'rival' ? '#E5484D' : lineCol; ctx.lineWidth = L.fin === 'line' ? 4 : 6;
          if (type === 'rival') ctx.setLineDash([18, 14]);
          if (L.fin === 'glass' || L.fin === 'line') { ctx.shadowColor = type === 'rival' ? '#E5484D' : L.A; ctx.shadowBlur = 18; }
          let pts;
          if (type === 'child') {                     // down from the parent, across, down into the child
            const ya = A.y + A.h / 2, yb = B.y - B.h / 2, ym = (ya + yb) / 2;
            pts = [[A.x, ya], [A.x, ym], [B.x, ym], [B.x, yb]];
          } else if (Math.abs(A.y - B.y) < 2) {      // the same row: side to side
            const dir = B.x > A.x ? 1 : -1; pts = [[A.x + dir * A.w / 2, A.y], [B.x - dir * B.w / 2, B.y]];
          } else {                                    // another row: a straight line between the card edges
            const dir = B.y > A.y ? 1 : -1; pts = [[A.x, A.y + dir * A.h / 2], [B.x, B.y - dir * B.h / 2]];
          }
          const seg = pts.slice(1).map((q, k) => Math.hypot(q[0] - pts[k][0], q[1] - pts[k][1])), tot = seg.reduce((a, b) => a + b, 0);
          let left = tot * p; ctx.beginPath(); ctx.moveTo(...pts[0]);
          for (let k = 0; k < seg.length && left > 0; k++) { const r = Math.min(1, left / seg[k]); ctx.lineTo(lerp(pts[k][0], pts[k + 1][0], r), lerp(pts[k][1], pts[k + 1][1], r)); left -= seg[k]; }
          ctx.stroke(); ctx.setLineDash([]); ctx.shadowBlur = 0;
          const mid = [(pts[0][0] + pts[pts.length - 1][0]) / 2, (pts[0][1] + pts[pts.length - 1][1]) / 2], q = ep(lt, lc[j] + .5, lc[j] + .8, E.outBack);
          if (q > 0 && type === 'married') heart(ctx, mid[0], mid[1] + 6, 30 * q, L.fin === 'bold' ? INK : '#E5484D');
          if (q > 0 && type === 'rival') cross(ctx, mid[0], mid[1], 34, q, '#E5484D', 8);
          ctx.restore();
        });
        // the people
        const cur = cs.reduce((a, c, j) => (lt >= c ? j : a), -1);
        ps.forEach((x, k) => {
          const P = pos[k]; if (!P) return;
          const d = lt - cs[k], crowned = k === fk && lt >= fc;
          card(ctx, L, P.x, P.y + drift(lt, k * 1.1) * .4, P.w, P.h, d, { hi: crowned || (k === cur && fk < 0), alt: Number(x.gen) % 2 === 1 }, () => {
            const r = 38, py = -P.h / 2 + 20 + r;
            portrait(env, ctx, L, env.img[x.image], x.name, 0, py, r, { fx: x.fx, fy: x.fy, zoom: x.zoom });
            const nm = String(x.name || '').toUpperCase(), w2 = words2(env, ctx, nm, L.name[0], L.name[1], P.w - 36, 42, 24, L.name[2]);
            const ny = py + r + 10 + w2.size * .8;
            w2.lines.forEach((ln, j) => txt(ctx, ln, 0, ny + j * w2.size * 1.02, f(L, 'name', w2.size, L.ink)));
            if (x.role) { const rr = String(x.role).toUpperCase(), rs = fitSize(env, ctx, rr, L.lab[0], L.lab[1], P.w - 40, 24, 16, L.lab[2]);
              txt(ctx, rr, 0, P.h / 2 - 14, f(L, 'lab', rs, L.fin === 'bold' ? rgba(INK, .7) : L.fin === 'print' ? 'rgba(23,19,14,.62)' : L.A, { alpha: ep(d, .25, .55) })); }
          });
          if (crowned) { const q = ep(lt, fc, fc + .45, E.outBack); crown(ctx, P.x, P.y - P.h / 2 - 34 - 10 * (1 - q), 38 * q, L.fin === 'bold' ? INK : '#F5C451');
            ring(ctx, P.x, P.y, lt - fc, { color: L.A, r0: 40, r1: 260, w: 7, d: .6 }); }
        });
        if (fk >= 0 && F.label && lt >= fc) { const P = pos[fk], lab = String(F.label).toUpperCase(), y = Math.min(BOTTOM - 10, P.y + P.h / 2 + 50);
          pill(ctx, lab, inX(ctx, lab, P.x, y, 34), y, lt - fc - .2, { size: 34, color: L.fin === 'bold' ? INK : '#fff', bg: L.fin === 'bold' ? L.A : '#0b0d12', border: L.A });
          flash(ctx, lt, fc, { alpha: .18, d: .2, color: L.A }); }
      };
    },
  };
}
