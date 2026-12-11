// Draws every page and every sheet of the Control Room in a pretend browser (no real browser, no Drive, nothing sent).
// Run by tests/test_control_room_page.py:  node tests/control_room_page.js <built page.html>
"use strict";
const fs = require("fs"), vm = require("vm");
const html = fs.readFileSync(process.argv[2], "utf8");
const code = html.slice(html.lastIndexOf("<script>") + 8, html.lastIndexOf("</script>"));
const out = [];
let failed = 0;
const check = (ok, what) => { console.log((ok ? "ok   " : "FAIL ") + what); if (!ok) failed++; };

function el(id) {
  const e = { id, innerHTML: "", textContent: "", value: "", hidden: false, dataset: {}, className: "", attrs: {},
    classList: { toggle() {}, add() {}, remove() {}, contains: () => false },
    setAttribute(k, v) { this.attrs[k] = v; }, removeAttribute(k) { delete this.attrs[k]; }, getAttribute(k) { return this.attrs[k]; },
    querySelector: () => el("inner"), querySelectorAll: () => [], insertAdjacentHTML() {}, focus() {}, scrollIntoView() {}, closest: () => null };
  return e;
}
const els = {}, get = id => els[id] || (els[id] = el(id));
const listeners = {};
const document = {
  hidden: false, activeElement: null, body: el("body"),
  querySelector: s => /^#[\w-]+$/.test(s) ? get(s.slice(1)) : (s.includes("#sheet-root .sheet") ? (get("sheet-root").innerHTML.includes('class="sheet"') ? el("sheet") : null) : null),
  querySelectorAll: () => [], getElementById: id => els[id] || null, createRange: () => ({ selectNodeContents() {} }),
  addEventListener: (t, f) => { (listeners[t] = listeners[t] || []).push(f); } };
const location = { hash: "" };
const ctx = { document, location, console, setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, scrollTo() {}, getSelection: () => ({ removeAllRanges() {}, addRange() {} }),
  addEventListener: (t, f) => { (listeners["w:" + t] = listeners["w:" + t] || []).push(f); },
  localStorage: { getItem: () => null, setItem() {} }, navigator: {}, TextDecoder, atob: s => Buffer.from(s, "base64").toString("binary"), Uint8Array, Date, JSON, Math, Promise };
ctx.window = ctx;
vm.createContext(ctx);
vm.runInContext(code + "\n;globalThis.__P = () => P; globalThis.__set = v => { P = v; };", ctx);

const bad = h => /undefined|\[object Object\]|NaN(?![a-z])/.test(h.replace(/<[^>]*>/g, " ").replace(/data-[a-z-]+="[^"]*"/g, ""));
function draw(hash, label) {
  location.hash = hash; listeners["w:hashchange"].forEach(f => f());
  const h = get("view").innerHTML + get("sheet-root").innerHTML;
  check(h.length > 200 && !bad(h), `${label}: draws ${hash || "#today"} cleanly`);
  if (bad(h)) console.log("   ", (h.replace(/<[^>]*>/g, " ").match(/.{0,60}(undefined|\[object Object\]|NaN).{0,40}/) || [""])[0]);
  return h;
}
function click(act, data) {     // presses a button with data-act and the given data-*
  const t = { dataset: Object.assign({ act }, data || {}), classList: { contains: () => false } };
  t.closest = sel => sel === "[data-act]" ? t : null;
  listeners.click.forEach(f => f({ target: t }));
  return get("sheet-root").innerHTML;
}

const PAGES = ["", "#schedule", "#results", "#insights", "#breakdowns", "#numbers", "#series", "#add-series", "#setup", "#dayplan", "#manual", "#usage",
  "#history", "#health", "#sources", "#guide", "#next", "#money"];
let s = null;
for (const mode of ["example", "live"]) {
  if (mode === "live") {          // the same data as a live status: every view must still draw
    const p = JSON.parse(JSON.stringify(ctx.__P())); p.example = false; p.updated_iso = new Date().toISOString(); p.updated = "today 10:00";
    p.failed_runs = [{ job: "make", at: "today 09:00", iso: new Date().toISOString(), result: "failure", run: "https://example.invalid/run" }];
    p.actions = [{ id: "a1", at: "today 09:10 IST", what: "hold a reel", outcome: "applied", can_undo: true }];
    p.inbox = "inbox-id"; p.graphs = "graphs-id";
    ctx.__set(p);
  }
  for (const h of PAGES) draw(h, mode);
  s = (ctx.__P().series || [])[0];
  if (s) { const page = draw("#s-" + s.id, mode); check(page.includes("The 7 blocks"), `${mode}: one series shows its 7 blocks`); }
}
const today = draw("", "today");
check(today.includes('data-act="mode"') && today.includes("js-count"), "Today has the master switch and the countdown");
check(today.includes("Needs you") || today.includes("Nothing needs you"), "Today says what needs you, or that nothing does");
check(today.includes("Your call today") && today.includes("For your info") && today.includes('class="nrow'), "Today sorts notices into groups, one line each");
const reels = (ctx.__P().today || {}).reels || [];
const ready = reels.find(r => r.state === "ready");
check(!!ready, "the example has a ready reel");
if (ready) {
  check(click("switch-sheet").includes("Master switch"), "the master switch opens as a sheet");
  click("close");
  check(click("mode", { id: "hold_posts" }).includes("Switch to Hold posts?"), "Hold posts asks first");
  click("close");
  check(click("words", { id: ready.id }).includes('data-path="'), "Change words opens with the reel's words");
  click("close");
  check(click("love", { id: ready.id }).includes("What worked?"), "Love it opens its reasons");
  click("close");
  check(click("notgood", { id: ready.id }).includes("What was off?"), "Not good opens its reasons");
  click("close");
  check(click("skip", { id: ready.id }).includes("Skip it"), "Skip asks first, as a danger");
  click("close");
  check(click("post_now", { id: ready.id }).includes("Post it"), "Post now asks first");
  click("close");
  check(click("remake", { id: ready.id }).includes("rm-hook"), "New version asks for the hook");
  click("close");
  check(click("more", { id: ready.id }).includes('class="menu"'), "More lists the rest of a reel's buttons");
  click("close");
  check(get("sheet-root").innerHTML === "", "Cancel closes the sheet");
}
if (s) {
  location.hash = "#s-" + s.id; listeners["w:hashchange"].forEach(f => f());
  check(click("train", { id: s.id }).includes("tr-url"), "Train with samples opens as a sheet");
  click("close");
  check(click("retire", { id: s.id }).includes("Retire it"), "Retire asks first");
  click("close");
}
location.hash = "#setup"; listeners["w:hashchange"].forEach(f => f());
check(click("phase", { id: "rehearsal" }).includes("Back to rehearsal?"), "the phase asks first");
click("close");
const guide = draw("#guide", "guide");
check(guide.includes('class="gsec"') && guide.includes("guide-q"), "the guide has folding sections and a search box");
// every relay action the page can send is still reachable (nothing lost in the redesign)
for (const a of ["switch", "\"set\"", "\"series\"", "\"note\"", "\"hold\"", "\"unhold\"", "\"skip\"", "\"post_now\"", "\"retry\"", "\"edit\"", "\"remake\"", "\"feedback\"", "\"idea\"", "\"ack\"", "\"undo\"",
  "series_add", "day_plan", "series_remove", "\"test\"", "\"sample\"", "manual_done"])
  check(code.includes("do: " + a) || code.includes("do: \"" + a + "\"") || new RegExp("do: (act|\"" + a.replace(/"/g, "") + "\")").test(code) || code.includes(a), `the page can still send ${a.replace(/"/g, "")}`);
console.log(failed ? `\n${failed} FAILED` : "\nALL PASSED");
process.exit(failed ? 1 : 0);
