#!/usr/bin/env node
/*
 * Headless check of the course viewer (viewer/index.html) on any assembled course.
 *
 *   node tests/viewer_check.cjs [folder]
 *
 * folder   holds index.html and data.js (an assembled site/). Without it, a temp folder is
 *          made from viewer/index.html and tests/fixtures/sample/data.js.
 * PLAYWRIGHT  path to the playwright package (it is not a dependency of this repo); without it,
 *             a playwright that Node finds by itself (npm install -g playwright, or NODE_PATH).
 * SHOTS       a folder for screenshots; none are taken when it is not set.
 *
 * It reads window.COURSE to find the projects, lessons and weeks to visit. At six window
 * sizes and at depth Quick and Deep it opens every address and looks for: an empty page, a
 * script error, a console error, sideways scroll, a tap target under 44 px or a field under
 * 16 px on a phone, text wider than its box, boxes that overlap, and "undefined" or a
 * separator character in the text. Then it walks one reader's task on a phone. Exit code 1
 * when it finds a problem.
 */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');

let chromium;
try { ({ chromium } = require(process.env.PLAYWRIGHT || 'playwright')); } catch (e) {
  console.error('Playwright not found: set PLAYWRIGHT to the path of a playwright package (' + String(e.message).split('\n')[0] + ').');
  process.exit(2);
}
const ROOT = path.resolve(__dirname, '..');
const SHOTS = process.env.SHOTS || '';
if (SHOTS) fs.mkdirSync(SHOTS, { recursive: true });

function tempDir(tag) { return fs.mkdtempSync(path.join(os.tmpdir(), 'c2t-viewer-' + tag + '-')); }
let dir = process.argv[2];
if (!dir) {
  dir = tempDir('sample');
  fs.copyFileSync(path.join(ROOT, 'viewer', 'index.html'), path.join(dir, 'index.html'));
  fs.copyFileSync(path.join(ROOT, 'tests', 'fixtures', 'sample', 'data.js'), path.join(dir, 'data.js'));
}
dir = path.resolve(dir);
for (const f of ['index.html', 'data.js']) if (!fs.existsSync(path.join(dir, f))) { console.error(`FAILED ${f} is not in ${dir}`); process.exit(1); }
const URL = 'file://' + path.join(dir, 'index.html');
const bare = tempDir('bare');
fs.copyFileSync(path.join(dir, 'index.html'), path.join(bare, 'index.html'));

const SIZES = [[320, 568], [375, 667], [390, 664], [402, 681], [768, 1024], [1280, 800]];
const enc = encodeURIComponent;
const problems = [];
const log = [];
const problem = m => problems.push(m);
const expect = (ok, m) => { if (!ok) problem(m); return !!ok; };
const reEsc = s => String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

function routesFor(C) {
  const R = ['#/', '#/me', '#/nope', '#/p/no-such-project'];
  for (const p of C.projects) {
    const b = '#/p/' + enc(p.id);
    R.push(b, b + '/lessons', b + '/map', b + '/report', b + '/lesson/no-such-lesson');
    if ((p.test || []).length) R.push(b + '/quiz/test');
    for (const l of p.lessons || []) {
      R.push(b + '/lesson/' + enc(l.id));
      const last = (l.sections || []).slice(-1)[0];
      if (last) R.push(b + '/lesson/' + enc(l.id) + '/' + enc(last.id));
      R.push(b + '/quiz/lesson/' + enc(l.id));   // a lesson without a quiz must answer its quiz address too
    }
    for (const w of p.weeks || []) {
      R.push(b + '/week/' + enc(w.id));
      if ((w.quiz || []).length) R.push(b + '/quiz/week/' + enc(w.id));
    }
  }
  return R;
}

// Runs in the page: what is wrong with what is drawn now. scope: 'main' or '#sheet'.
function inspect(scope) {
  const W = window.innerWidth, phone = W < 768, root = document.querySelector(scope);
  const out = { over: document.documentElement.scrollWidth - W, small: [], tiny: [], wide: [], overlap: [], edge: [], words: [], graph: [], empty: !root || !root.innerText.trim() };
  if (!root) return out;
  // the map's graph: its parts are placed by script, so the rules for boxes in the flow do not reach them
  const g = root.querySelector('#graph');
  if (g) {
    const gb = g.getBoundingClientRect(), ns = [...g.querySelectorAll('.node')].map(n => ({ id: n.dataset.id, r: n.getBoundingClientRect() }));
    if (!ns.length) out.graph.push('no part drawn');
    if (gb.height < 44) out.graph.push('no height');
    ns.forEach((a, i) => {
      if (a.r.left < gb.left - 0.5 || a.r.right > gb.right + 0.5 || a.r.top < gb.top - 0.5 || a.r.bottom > gb.bottom + 0.5) out.graph.push('outside the graph: ' + a.id);
      ns.slice(i + 1).forEach(c => { if (Math.min(a.r.right, c.r.right) - Math.max(a.r.left, c.r.left) > 0.5 && Math.min(a.r.bottom, c.r.bottom) - Math.max(a.r.top, c.r.top) > 0.5) out.graph.push('parts overlap: ' + a.id + ' / ' + c.id); });
    });
    g.querySelectorAll('.e').forEach(e => { const b = e.getBoundingClientRect(); if (/NaN|undefined/.test(e.getAttribute('d')) || b.left < gb.left - 14 || b.right > gb.right + 14) out.graph.push('arrow badly drawn: ' + e.dataset.a + ' > ' + e.dataset.b); });
  }
  const vis = el => { const b = el.getBoundingClientRect(); return b.width > 0 && b.height > 0 ? b : null; };
  const name = el => `${el.tagName.toLowerCase()}${el.className ? '.' + String(el.className).trim().split(/\s+/).join('.') : ''}|${(el.innerText || el.value || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 28)}`;
  const targets = scope === 'main' ? 'main a, main button, main input, main textarea, .foot a, .top a' : scope + ' a, ' + scope + ' button, ' + scope + ' input, ' + scope + ' textarea';
  document.querySelectorAll(targets).forEach(el => {
    const b = vis(el); if (!b) return;
    if (phone && !el.classList.contains('term') && el.type !== 'checkbox' && Math.min(b.height, b.width) < 43.5) out.small.push(`${name(el)}|${Math.round(b.width)}x${Math.round(b.height)}`);
    if (b.right > W + 0.5 || b.left < -0.5) out.small.push('OFFSCREEN ' + name(el));
  });
  root.querySelectorAll('input[type=text], textarea').forEach(el => { if (vis(el) && parseFloat(getComputedStyle(el).fontSize) < 16) out.tiny.push(el.id || name(el)); });
  root.querySelectorAll('button, a, td, th, p, h1, h2, h3, li, .card, .tag, .chip, .part, pre').forEach(el => {
    if (!vis(el)) return; const cs = getComputedStyle(el); if (cs.display === 'inline') return;
    if (el.scrollWidth > el.clientWidth + 1 && cs.overflowX !== 'auto' && cs.overflowX !== 'scroll') out.wide.push(name(el));
  });
  const boxes = [...root.querySelectorAll('*')].filter(el => { const cs = getComputedStyle(el); return cs.display !== 'inline' && cs.position !== 'absolute' && cs.position !== 'fixed' && vis(el); });
  const byParent = new Map();
  boxes.forEach(el => { const p = el.parentElement; if (!byParent.has(p)) byParent.set(p, []); byParent.get(p).push(el); });
  byParent.forEach(kids => {
    for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
      const a = kids[i].getBoundingClientRect(), b = kids[j].getBoundingClientRect();
      const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (x > 2 && y > 2) out.overlap.push(name(kids[i]) + ' / ' + name(kids[j]));
    }
  });
  // the 16 px edge: what is inside a card or a sheet keeps its padding, and nothing in the page touches the window's sides
  const boxesWithEdge = [...root.querySelectorAll('.card')].concat(scope === '#sheet' ? [root] : []);
  boxesWithEdge.forEach(box => {
    const c = box.getBoundingClientRect(); if (!c.width) return;
    box.querySelectorAll('p, h1, h2, h3, li, button, a, label, input, textarea, pre, table, .pair, .pic, .seg').forEach(el => {
      if (box !== root && el.closest('.card') !== box) return;
      const cs = getComputedStyle(el); if (cs.position === 'absolute' || cs.position === 'fixed') return;
      const b = vis(el); if (!b) return;
      if (b.left - c.left < 12 || c.right - b.right < 12) out.edge.push(name(el));
    });
  });
  if (scope === 'main') [...root.children].forEach(el => { const b = vis(el); if (b && (b.left < 12 || W - b.right < 12)) out.edge.push(name(el)); });
  const text = root.innerText;
  const bad = text.match(/\bundefined\b|\bNaN\b|\[object Object\]|—| · /g);
  if (bad) out.words = [...new Set(bad)];
  return out;
}

function report(tag, r) {
  if (r.over > 0) problem(`${tag} sideways scroll ${r.over}px`);
  if (r.empty) problem(`${tag} empty`);
  if (r.small.length) problem(`${tag} small or off screen: ${[...new Set(r.small)].join(' ; ')}`);
  if (r.tiny.length) problem(`${tag} field under 16px: ${r.tiny.join(', ')}`);
  if (r.wide.length) problem(`${tag} text wider than its box: ${[...new Set(r.wide)].slice(0, 6).join(' ; ')}`);
  if (r.overlap.length) problem(`${tag} overlap: ${[...new Set(r.overlap)].slice(0, 6).join(' ; ')}`);
  if (r.edge.length) problem(`${tag} closer than 12 px to the edge of its card or the window: ${[...new Set(r.edge)].slice(0, 6).join(' ; ')}`);
  if (r.words.length) problem(`${tag} bad text: ${r.words.join(', ')}`);
  if (r.graph.length) problem(`${tag} the graph: ${[...new Set(r.graph)].slice(0, 6).join(' ; ')}`);
}

function watch(page, tag, ignore) {
  page.on('pageerror', e => problem(`[${tag}] pageerror ${e.message}`));
  page.on('console', m => { if (m.type() === 'error' && !(ignore && ignore.test(m.text()))) problem(`[${tag}] console ${m.text()}`); });
}

const first = e => String(e && e.message || e).split('\n')[0];
async function tap(page, sel, tag) {
  try { await page.locator(sel).first().click({ timeout: 3000 }); return true; } catch (e) { problem(`${tag} cannot be tapped: ${first(e)}`); return false; }
}
async function closeSheet(page, tag) {
  try { await page.click('#sheet [data-a=close]', { timeout: 3000 }); } catch (e) { problem(`${tag} its close button cannot be tapped: ${first(e)}`); await page.keyboard.press('Escape'); }
}
async function step(name, fn) {
  try { await fn(); } catch (e) { problem(`walk: step "${name}" failed: ${first(e)}`); }
}

async function setState(page, key, patch) {
  await page.evaluate(([k, p]) => { const s = JSON.parse(localStorage.getItem(k) || '{}'); Object.assign(s, p); localStorage.setItem(k, JSON.stringify(s)); }, [key, patch]);
  await page.reload();
}

// The longest run of characters without a space in a text.
const longestWord = t => String(t || '').split(/\s+/).reduce((m, w) => Math.max(m, w.length), 0);
// On the lessons shown at a depth: the source sheet and the term sheet whose text holds the longest word.
function longestSheets(p, depth) {
  let src = null, term = null;
  const terms = Object.assign({}, p.terms || {});
  for (const l of p.lessons || []) {
    const lt = Object.assign({}, terms, l.terms || {});
    for (const sec of l.sections || []) {
      if ((sec.level || 1) > depth) continue;
      (sec.evidence || []).forEach((e, i) => {
        const n = Math.max(longestWord(e && e.path), longestWord(e && e.quote));
        if (!src || n > src.n) src = { n, lesson: l.id, what: `source sheet ${l.id}/${sec.id} ${i + 1}`, sel: `main .chip[data-a=ev][data-b="${sec.id}"][data-i="${i}"]` };
      });
      for (const m of String(sec.text || '').matchAll(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g)) {
        const k = m[2] || m[1], n = longestWord(lt[k]);
        if (lt[k] != null && (!term || n > term.n)) term = { n, lesson: l.id, what: `term sheet ${k}`, sel: `main .term[data-t="${k.replace(/"/g, '\\"')}"]` };
      }
    }
  }
  return [src, term].filter(Boolean);
}

async function sweep(browser, C, key, sizes, opts) {
  opts = opts || {};
  const routes = routesFor(C);
  let n = 0;
  for (const [w, h] of sizes) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: w < 768, isMobile: w < 768 });
    if (opts.init) await ctx.addInitScript(opts.init);
    const page = await ctx.newPage();
    page.setDefaultTimeout(5000);
    const tag = (opts.tag || '') + w;
    watch(page, tag);
    await page.goto(URL);
    for (const depth of [1, 3]) {
      await setState(page, key, { depth });
      for (const r of routes) {
        await page.evaluate(x => { location.hash = x; }, r);
        await page.waitForTimeout(30);
        report(`[${tag}] d${depth} ${r}`, await page.evaluate(inspect, 'main'));
        n++;
      }
      // the sheets: a source, a term and a part, on the first lesson that has them
      const p = C.projects[0];
      const l = (p.lessons || []).find(x => (x.sections || []).some(s => (s.evidence || []).length && (s.level || 1) <= depth));
      if (l) {
        await page.evaluate(x => { location.hash = x; }, '#/p/' + enc(p.id) + '/lesson/' + enc(l.id));
        await page.waitForTimeout(30);
        if (await tap(page, 'main .chip', `[${tag}] d${depth} source chip`)) {
          report(`[${tag}] d${depth} source sheet`, await page.evaluate(inspect, '#sheet'));
          await closeSheet(page, `[${tag}] d${depth} source sheet`);
        }
      }
      // the source and the term with the longest string without a space: paths and addresses must break, not run out
      for (const t of longestSheets(p, depth)) {
        await page.evaluate(x => { location.hash = x; }, '#/p/' + enc(p.id) + '/lesson/' + enc(t.lesson));
        await page.waitForTimeout(30);
        if (await tap(page, t.sel, `[${tag}] d${depth} ${t.what}`)) {
          report(`[${tag}] d${depth} ${t.what}`, await page.evaluate(inspect, '#sheet'));
          await closeSheet(page, `[${tag}] d${depth} ${t.what}`);
        }
      }
      if ((p.parts || []).length) {
        await page.evaluate(x => { location.hash = x; }, '#/p/' + enc(p.id) + '/map');
        await page.waitForTimeout(30);
        const longest = [...p.parts].sort((a, b) => b.name.length - a.name.length)[0];
        if (await tap(page, `main .part[data-id="${longest.id}"]`, `[${tag}] d${depth} part ${longest.id}`)) {
          report(`[${tag}] d${depth} part sheet`, await page.evaluate(inspect, '#sheet'));
          await closeSheet(page, `[${tag}] d${depth} part sheet`);
        }
        if (await page.locator('main .seg button[data-k=mapAll][data-v=true]').count()) {
          await page.click('main .seg button[data-k=mapAll][data-v=true]'); await page.waitForTimeout(30);
          report(`[${tag}] d${depth} map with all parts`, await page.evaluate(inspect, 'main')); n++;
          await page.click('main .seg button[data-k=mapAll][data-v=false]'); await page.waitForTimeout(30);
        }
      }
    }
    if (SHOTS && opts.shots) for (const [r, f] of opts.shots) {
      await page.evaluate(x => { location.hash = x; }, r); await page.waitForTimeout(60);
      await page.screenshot({ path: path.join(SHOTS, `${f}-${w}.png`), fullPage: true });
    }
    await ctx.close();
  }
  return n;
}

// Answer the question on screen, right or wrong on purpose, and check how it is marked.
// An option of a "one" question is found by its place in the file (data-i), never by its place on screen:
// the viewer shows the options in a new order on every attempt. Returns what was picked.
async function answer(page, q, right) {
  let pick = null;
  if (q.type === 'one') {
    pick = right ? q.answer : (q.answer + 1) % q.options.length;
    await page.locator(`main .opt[data-a=pick][data-i="${pick}"]`).click();
    expect(await page.locator(`main .opt[data-a=pick][data-i="${q.answer}"].ok`).count() === 1, `quiz: the right option of "${q.question.slice(0, 40)}" is not marked right`);
    if (!right) expect(await page.locator(`main .opt[data-a=pick][data-i="${pick}"].no`).count() === 1, `quiz: the picked wrong option of "${q.question.slice(0, 40)}" is not marked wrong`);
    expect(await page.locator('main .opt.ok').count() === 1 && await page.locator('main .opt.no').count() === (right ? 0 : 1), `quiz: "${q.question.slice(0, 40)}" marks the wrong options`);
  } else if (q.type === 'part') {
    let id = q.answer;
    if (!right) id = await page.evaluate(a => [...document.querySelectorAll('main .part')].map(b => b.dataset.id).find(x => x !== a), q.answer);
    pick = id;
    await page.locator(`main .part[data-id="${id}"]`).click();
  } else {
    const items = right ? q.items : [...q.items].reverse();
    for (const t of items) await page.locator('main .opt[data-a=seq]').filter({ hasText: new RegExp('^\\s*' + reEsc(t) + '\\s*$') }).first().click();
    await page.click('main [data-a=seqcheck]');
  }
  const ok = await page.locator('#why.ok').count();
  expect(!!ok === !!right, `quiz: a ${right ? 'right' : 'wrong'} answer to "${q.question.slice(0, 40)}" showed as ${ok ? 'right' : 'wrong'}`);
  report(`quiz "${q.question.slice(0, 40)}" with its why`, await page.evaluate(inspect, 'main'));
  return pick;
}
async function runQuiz(page, qs, wrongFirst) {
  const picks = [];
  for (let i = 0; i < qs.length; i++) {
    picks.push(await answer(page, qs[i], !(wrongFirst && i === 0)));
    await page.click('main [data-a=next]');
  }
  report('quiz result', await page.evaluate(inspect, 'main'));
  return picks;
}
const byDepth = (qs, d) => (qs || []).filter(q => (q.level || 1) <= d);
const clip = page => page.evaluate(() => navigator.clipboard.readText()).catch(() => null);
const text = async (page, sel) => ((await page.locator(sel).first().innerText().catch(() => '')) || '').replace(/\s+/g, ' ').trim();
// The rule of the ask card, read from the data: a lesson covers a starred part at a depth when it has every
// level up to that depth, and, when a quiz is asked, a question at or under it. A lesson on request may stop early.
const lv = x => +(x && x.level) || 1;
const reach = l => { const h = new Set((l.sections || []).map(lv)); let k = 0; while (h.has(k + 1)) k++; return k; };
const quizAt = (l, d) => (l.quiz || []).some(q => lv(q) <= d);
const covers = (l, d, qz) => reach(l) >= d && (!qz || quizAt(l, d));
const lessonsOf = (p, x) => (x.lessons || []).map(i => p.lessons.find(l => l.id === i)).filter(Boolean);
const DEPTH_WORD = { 1: 'quick', 2: 'normal', 3: 'deep' };
const DEPTH_NAME = { 1: 'Quick', 2: 'Normal', 3: 'Deep' };
// Put the starred parts and the ask card's choices in this browser's state, then reload.
async function setAsk(page, key, pid, want, depth, quiz) {
  await page.evaluate(([k, pid, want, depth, quiz]) => { const s = JSON.parse(localStorage.getItem(k) || '{}'); s.p = s.p || {}; s.p[pid] = s.p[pid] || {}; s.p[pid].want = want; s.askDepth = depth; s.askQuiz = quiz; localStorage.setItem(k, JSON.stringify(s)); }, [key, pid, want, depth, quiz]);
  await page.reload(); await page.waitForTimeout(40);
}
const stateOf = (page, key) => page.evaluate(k => JSON.parse(localStorage.getItem(k) || '{}'), key);

async function walk(browser, C, key) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 664 }, hasTouch: true, isMobile: true, permissions: ['clipboard-read', 'clipboard-write'] });
  const page = await ctx.newPage();
  watch(page, 'walk');
  const shot = async (n, full) => { if (SHOTS) await page.screenshot({ path: path.join(SHOTS, n + '.png'), fullPage: !!full }); };
  const p = C.projects[0], b = '#/p/' + enc(p.id), single = C.projects.length === 1;
  page.setDefaultTimeout(5000);
  const go = async h => { await page.goto(URL + h); await page.waitForTimeout(60); };
  const [la, lb] = [p.lessons[0], p.lessons[1] || p.lessons[0]];
  const depthNow = 2;
  await step('start', async () => {
    await go('');
    await shot('01-home');
    if (!single) { await page.locator('main a.card.item').first().click(); await page.waitForTimeout(60); }
    expect((await text(page, 'main h1')) === p.name, `walk: the first project's page does not open (h1 "${await text(page, 'main h1')}")`);
    await shot('02-project', true);
  });

  // test first
  await step('test first', async () => {
    if ((p.test || []).length) {
      const link = page.locator('main a', { hasText: 'Test what I know' });
      if (expect(await link.count(), 'walk: no "Test what I know" on a fresh project page')) {
        await link.click(); await page.waitForTimeout(40);
        await shot('03-test-question');
        const picks = await runQuiz(page, p.test, true);
        const h1 = await text(page, 'main h1');
        log.push('test result: ' + h1);
        const q0 = p.test[0], pn = id => (p.parts.find(x => x.id === id) || {}).name;
        const want = q0.type === 'one' ? [q0.options[picks[0]], q0.options[q0.answer]] : q0.type === 'part' ? [pn(picks[0]), pn(q0.answer)] : null;
        if (want) {
          const got = [await text(page, 'main .missed li .mine'), await text(page, 'main .missed li .right')];
          expect(got[0] === want[0] && got[1] === want[1], `walk: the test result says your answer "${got[0]}" and right answer "${got[1]}", not "${want[0]}" and "${want[1]}"`);
          log.push(`test result marks: yours "${got[0]}", right "${got[1]}"`);
        }
        const missed = p.lessons.find(l => l.id === p.test[0].lesson);
        if (missed) expect(await page.locator('main .card', { hasText: 'Lessons for what you missed' }).locator(`a[href$="/lesson/${enc(missed.id)}"]`).count(), 'walk: the test result does not list the lesson of the missed question');
        await shot('04-test-result', true);
        await page.locator('main a', { hasText: 'Back to ' + p.name }).click(); await page.waitForTimeout(60);
        log.push('project after test: "From your test" cards ' + (await page.locator('main h2', { hasText: 'From your test' }).count()));
      }
    }

  });

  // read a lesson: sources, a term, the not fully checked mark
  await step('read a lesson', async () => {
    const lesson0 = p.lessons.find(l => l.sections.some(s => (s.evidence || []).length)) || p.lessons[0];
    if (lesson0) {
      await go(b + '/lesson/' + enc(lesson0.id));
      await shot('05-lesson', true);
      const chip = page.locator('main .chip').first();
      if (await chip.count()) {
        const want = (await chip.innerText()).trim().replace(/ \(\d+\)$/, '');   // a file quoted twice is numbered
        await chip.click();
        expect(await page.locator('#sheet pre').count(), 'walk: the source sheet has no quote');
        await shot('06-source');
        await page.click('#sheet button:has-text("Copy path")'); await page.waitForTimeout(80);
        const got = await clip(page);
        if (got !== null) expect(got === want, `walk: Copy path copied "${got}", not "${want}"`);
        log.push('source sheet: ' + (await text(page, '#sheet code')) + ', toast ' + (await text(page, '#toast')));
        await page.click('#sheet [data-a=close]');
      }
      const term = page.locator('main .term').first();
      if (await term.count()) {
        await term.click();
        const t = await text(page, '#sheet');
        expect(!/no note in the course/.test(t), 'walk: a term in a lesson has no note: ' + t.slice(0, 60));
        log.push('term sheet: ' + t.slice(0, 70));
        await page.click('#sheet [data-a=close]');
      }
    }
    const openSec = [];
    for (const l of p.lessons) for (const s of l.sections) if (s.check && s.check !== 'supported') openSec.push([l, s]);
    const shown = openSec.find(([, s]) => (s.level || 1) <= depthNow && (s.evidence || []).length);
    if (shown) {
      const [l, s] = shown;
      await go(b + '/lesson/' + enc(l.id) + '/' + enc(s.id));
      const sec = page.locator('#sec-' + s.id);
      expect(await sec.locator('.tag', { hasText: 'Not fully checked' }).count(), `walk: ${l.id}/${s.id} (${s.check}) has no "Not fully checked" tag`);
      await sec.locator('.chip').first().click();
      const t = await text(page, '#sheet');
      const words = { partly: 'only confirm part', not_found: 'could not find', wrong: 'says otherwise', unchecked: 'No checker has looked' }[s.check];
      expect(t.includes(words), `walk: the source sheet of a "${s.check}" section does not say so: ${t.slice(0, 80)}`);
      log.push(`not fully checked: ${l.id}/${s.id} (${s.check}) says "${words}"`);
      await shot('07-not-fully-checked');
      await page.click('#sheet [data-a=close]');
    }
    const unchecked = openSec.find(([, s]) => s.check === 'unchecked');
    if (unchecked) {
      const [l, s] = unchecked;
      await go(b + '/lesson/' + enc(l.id) + '/' + enc(s.id));
      if ((s.level || 1) > depthNow) {
        expect(await page.locator('main button', { hasText: 'Show it' }).count(), 'walk: a deeper section followed by its address offers no "Show it"');
        await page.click('main button:has-text("Show it")'); await page.waitForTimeout(60);
      }
      expect(await page.locator('#sec-' + s.id + ' .tag', { hasText: 'Not fully checked' }).count(), `walk: the unchecked section ${l.id}/${s.id} has no tag`);
      await page.locator('#sec-' + s.id + ' .chip').first().click().catch(() => {});
      if (await page.evaluate(() => document.getElementById('sheet').open)) {
        expect((await text(page, '#sheet')).includes('No checker has looked'), 'walk: the unchecked section\'s sheet does not say no checker looked');
        await page.click('#sheet [data-a=close]');
      }
      await setState(page, key, { depth: depthNow });
    }

  });

  // a quiz with each type of question, every answer right
  await step('quiz types', async () => {
    const types = new Set();
    let order = null, partQ = null;
    for (const l of p.lessons) {
      const qs = byDepth(l.quiz, depthNow);
      if (!qs.length || qs.every(q => types.has(q.type))) continue;
      await go(b + '/lesson/' + enc(l.id));
      await page.locator(`main a[href$="/quiz/lesson/${enc(l.id)}"]`).click(); await page.waitForTimeout(40);
      for (let i = 0; i < qs.length; i++) {
        const q = qs[i];
        if (q.type === 'order' && !order) { order = l.id; await shot('08-order-before'); }
        await answer(page, q, true);
        if (q.type === 'part' && !partQ) { partQ = l.id; await shot('09-part-question'); }
        types.add(q.type);
        await page.click('main [data-a=next]');
      }
      const h1 = await text(page, 'main h1');
      expect(h1 === 'All right', `walk: quiz of ${l.id} answered right shows "${h1}"`);
      await page.waitForTimeout(450);
      log.push(`quiz ${l.id}: ${h1}, toast "${await text(page, '#toast')}"`);
      if (types.size === 3) break;
    }
    log.push('question types answered: ' + [...types].sort().join(', '));
    expect(types.size === 3 || ![...p.lessons].some(l => byDepth(l.quiz, depthNow).some(q => !types.has(q.type))), 'walk: not every question type was answered');
    await shot('10-quiz-result');

  });

  // a "one" question shows its options in a new order on every attempt, and a finished quiz opened again starts over
  await step('option order', async () => {
    const cand = p.lessons.map(l => ({ l, qs: byDepth(l.quiz, depthNow) })).filter(x => x.qs.length && x.qs[0].type === 'one').sort((a, b) => a.qs.length - b.qs.length)[0];
    if (!cand) { log.push('option order: no lesson quiz starts with a "one" question'); return; }
    const { l, qs } = cand, q = qs[0], places = [], orders = new Set();
    for (let k = 0; k < 12; k++) {
      await page.evaluate(h => { location.hash = h; }, b + '/lesson/' + enc(l.id)); await page.waitForTimeout(20);
      await page.locator(`main a[href$="/quiz/lesson/${enc(l.id)}"]`).click(); await page.waitForTimeout(20);
      expect(/Question 1 of/.test(await text(page, 'main')), `walk: opening the quiz of ${l.id} again (attempt ${k + 1}) does not start a new attempt`);
      const shown = await page.evaluate(() => [...document.querySelectorAll('main .opt[data-a=pick]')].map(x => +x.dataset.i));
      orders.add(shown.join(''));
      places.push(shown.indexOf(q.answer));
      await runQuiz(page, qs, k % 2 === 1);
      expect(/right/i.test(await text(page, 'main h1')), `walk: attempt ${k + 1} of ${l.id} does not end on its result`);
    }
    expect(new Set(places).size >= 2, `walk: in 12 attempts the right option of "${q.question.slice(0, 40)}" was always shown at place ${places[0] + 1}`);
    expect([...orders].some(o => o !== q.options.map((_, i) => i).join('')), 'walk: in 12 attempts the options were always in the file\'s order');
    log.push(`option order: right option of ${l.id} shown at places ${places.map(x => x + 1).join(' ')}, ${orders.size} different orders`);
  });

  // the newest week
  await step('the week', async () => {
    const wk = (p.weeks || [])[0];
    if (wk) {
      await go(b + '/week/' + enc(wk.id));
      await shot('11-week', true);
      const qs = byDepth(wk.quiz, depthNow).length ? byDepth(wk.quiz, depthNow) : wk.quiz;
      if (qs.length) {
        await page.locator(`main a[href$="/quiz/week/${enc(wk.id)}"]`).click(); await page.waitForTimeout(40);
        await runQuiz(page, qs, false);
        log.push('week quiz: ' + await text(page, 'main h1'));
      } else await page.click('main [data-a=weekdone]');
      await go(single ? '' : b);
      expect(await page.locator('main .tag', { hasText: 'You are up to date' }).count(), 'walk: the week card does not say "You are up to date" after the week');
      const upd = p.lessons.filter(l => l.updated === wk.id || (wk.updates || {})[l.id]);
      await go(b + '/lessons');
      const tags = await page.locator('main .tag', { hasText: 'Updated' }).count();
      expect(tags === upd.length, `walk: the library shows ${tags} "Updated" tags, the newest week updates ${upd.length} lessons`);
      log.push(`updated lessons: ${tags} tagged`);
      const withNew = upd.find(l => l.sections.some(s => s.week === wk.id || ((wk.updates || {})[l.id] || []).includes(s.id)));
      if (withNew) {
        await go(b + '/lesson/' + enc(withNew.id));
        const n = await page.locator('main .sec .tag', { hasText: /^New$/ }).count();
        expect(n > 0, `walk: lesson ${withNew.id} shows no "New" section`);
        log.push(`"New" sections in ${withNew.id}: ${n}`);
      }
      if ((p.weeks || []).length > 1) {
        await go(single ? '' : b);
        expect(await page.locator('main h2', { hasText: 'Earlier weeks' }).count(), 'walk: no "Earlier weeks" with more than one week');
      }
    }

  });

  // the map: open every part
  await step('the map', async () => {
    if ((p.parts || []).length) {
      await go(b + '/map');
      await shot('12-map', true);
      const ids = await page.evaluate(() => [...document.querySelectorAll('main .part')].map(x => x.dataset.id));
      for (let i = 0; i < ids.length; i++) {
        await page.locator(`main .part[data-id="${ids[i]}"]`).click();
        const x = p.parts.find(y => y.id === ids[i]);
        const t = await text(page, '#sheet');
        if (!(x.lessons || []).length) expect(t.includes('No lesson yet'), `walk: part ${x.id} has no lesson and its sheet does not say "No lesson yet"`);
        if (i === 0) await shot('13-part-sheet');
        if (!(x.lessons || []).length && !walk.noLessonShot) { walk.noLessonShot = 1; await shot('13b-part-no-lesson'); }
        await page.click('#sheet [data-a=close]');
      }
      const note = await text(page, '#seen-note');
      expect(note === `${p.parts.length} of ${p.parts.length} parts opened`, 'walk: map note says ' + note);
      // the graph: one arrow for every need, in both views, and a tapped part lights its own arrows
      const ids0 = new Set(p.parts.map(x => x.id)), needs = [];
      p.parts.forEach(x => [...new Set(x.needs || [])].forEach(y => { if (ids0.has(y) && y !== x.id) needs.push(x.id + '>' + y); }));
      const drawn = () => page.evaluate(() => ({ nodes: [...document.querySelectorAll('#graph .node')].map(x => x.dataset.id), arrows: [...document.querySelectorAll('#graph .e')].map(x => x.dataset.a + '>' + x.dataset.b), hot: [...document.querySelectorAll('#graph .e.hot')].map(x => x.dataset.a + '>' + x.dataset.b), sel: document.getElementById('graph').classList.contains('sel') }));
      const same = (a, b) => a.length === b.length && [...a].sort().join() === [...b].sort().join();
      await page.locator('#graph').click({ position: { x: 2, y: 2 } });
      const hasSwitch = await page.locator('main .seg button[data-k=mapAll]').count();
      let g1 = await drawn();
      expect(!g1.sel, 'walk: a tap on the ground of the graph does not let the part go');
      const shown = new Set(g1.nodes), touching = needs.filter(e => e.split('>').some(i => shown.has(i)));
      expect(same(g1.arrows, hasSwitch ? touching : needs), `walk: the graph draws ${g1.arrows.length} arrows for ${(hasSwitch ? touching : needs).length} needs of the parts it shows`);
      if (hasSwitch) {
        expect(g1.nodes.length < p.parts.length, 'walk: the main view shows every part');
        await shot('12b-map-main');
        await page.click('main .seg button[data-k=mapAll][data-v=true]'); await page.waitForTimeout(40);
        g1 = await drawn();
        expect(g1.nodes.length === p.parts.length && same(g1.arrows, needs), `walk: all parts: ${g1.nodes.length} parts and ${g1.arrows.length} arrows, the map has ${p.parts.length} and ${needs.length}`);
        await shot('12c-map-all', true);
        await page.reload(); await page.waitForTimeout(60);
        expect((await drawn()).nodes.length === p.parts.length, 'walk: the choice of all parts is not kept');
      }
      const busy = p.parts.map(x => ({ id: x.id, mine: needs.filter(e => e.split('>').includes(x.id)) })).sort((a, b) => b.mine.length - a.mine.length)[0];
      if (busy.mine.length) {
        await page.locator(`#graph .node[data-id="${busy.id}"]`).click();
        expect(await page.evaluate(() => document.getElementById('sheet').open), 'walk: a part of the graph opens no sheet');
        await page.click('#sheet [data-a=close]');
        g1 = await drawn();
        expect(g1.sel && same(g1.hot, busy.mine), `walk: part ${busy.id} lights ${g1.hot.length} arrows, it has ${busy.mine.length}`);
        await shot('12d-map-part-lit', true);
        log.push(`graph: ${needs.length} needs drawn as arrows; ${busy.id} lights ${g1.hot.length}`);
      }
      if (hasSwitch) { await page.click('main .seg button[data-k=mapAll][data-v=false]'); await page.waitForTimeout(40); }
      log.push('map: ' + note + ', parts without a lesson ' + p.parts.filter(x => !(x.lessons || []).length).length);
    }

  });

  // want to learn: the star on a part's sheet keeps a list in this browser, and Ask for a lesson takes it along
  await step('want to learn', async () => {
    if (!(p.parts || []).length) return;
    await go(b + '/map');
    const kept = () => page.evaluate(([k, id]) => ((JSON.parse(localStorage.getItem(k) || '{}').p || {})[id] || {}).want || [], [key, p.id]);
    // a part of the main view with a lesson that has Normal and a quiz (the card's first choices), else any with a lesson
    const nodes = (await page.evaluate(() => [...document.querySelectorAll('#graph .node')].map(n => n.dataset.id))).map(id => p.parts.find(y => y.id === id)).filter(Boolean);
    const x = nodes.find(y => lessonsOf(p, y).some(l => covers(l, 2, true))) || nodes.find(y => (y.lessons || []).length) || p.parts[0];
    await page.locator(`#graph .node[data-id="${x.id}"]`).click();
    const star = page.locator('#sheet [data-a=want]');
    expect((await star.getAttribute('aria-pressed')) === 'false', 'walk: the star is on before it was tapped');
    const w0 = await star.evaluate(e => e.getBoundingClientRect().width);
    await star.click(); await page.waitForTimeout(40);
    expect((await star.getAttribute('aria-pressed')) === 'true' && (await text(page, '#sheet [data-a=want]')).includes('★'), 'walk: the star does not turn on');
    expect(Math.abs((await star.evaluate(e => e.getBoundingClientRect().width)) - w0) < 1, 'walk: the star button changes its width when pressed');
    report('[walk] part sheet with the star on', await page.evaluate(inspect, '#sheet'));
    await shot('13c-part-sheet-star');
    await page.click('#sheet [data-a=close]');
    expect((await kept()).join() === x.id, 'walk: the wanted part is not kept in this browser: ' + (await kept()).join());
    expect(await page.locator(`#graph .node.want[data-id="${x.id}"]`).count() === 1, 'walk: the graph does not mark the wanted part');
    expect((await text(page, '#wantbox')).includes(x.name), 'walk: the map page does not list the wanted part');
    expect(await page.locator(`main .parts.lines .part[data-id="${x.id}"] .wantm`).count() === 1, 'walk: the list of parts does not mark the wanted part');
    report('[walk] map with a wanted part', await page.evaluate(inspect, 'main'));
    await shot('12e-map-want', true);
    await page.reload(); await page.waitForTimeout(60);
    expect(await page.locator(`#graph .node.want[data-id="${x.id}"]`).count() === 1 && (await kept()).join() === x.id, 'walk: the wanted part is gone after a reload');
    await page.click('#wantbox [data-a=toask]'); await page.waitForTimeout(80);
    expect(await page.locator(`#askwant [data-a=unwant][data-id="${x.id}"]`).count() === 1, 'walk: Ask for a lesson does not show the wanted part');
    expect(await page.evaluate(() => { const r = document.getElementById('askcard').getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; }), 'walk: the ask card is not in view after "Ask for a lesson"');
    await page.fill('#askq', '');
    await page.click('main [data-a=ask]'); await page.waitForTimeout(60);
    const st0 = await stateOf(page, key), d0 = +st0.askDepth || 2, qz0 = st0.askQuiz !== false;
    const full = lessonsOf(p, x).filter(l => covers(l, d0, qz0));
    const found = await page.evaluate(() => [...document.querySelectorAll('#askres a.item .t')].map(e => e.innerText.trim()));
    const cmd = (await page.locator('#askcmd').count()) ? await text(page, '#askcmd') : '';
    if (full.length) {
      // (a) a starred part with a lesson that has the depth and the quiz asked for, no question: those lessons, no command
      expect(!cmd && !(await text(page, 'main')).includes('/learn'), `walk: ${x.id} has a lesson at ${DEPTH_NAME[d0]}${qz0 ? ' with a quiz' : ''}, yet the card hands out a command: ${cmd}`);
      expect(found.length === Math.min(full.length, 4) && found.every(t => full.some(l => l.title === t)), `walk: for ${x.id} the card offers ${found.join(' | ')}; the lessons that cover it are ${full.map(l => l.title).join(' | ')}`);
      expect(/cover the parts? you marked/.test(await text(page, '#askres h3')), 'walk: the lessons of a covered part are not headed as covering it: ' + await text(page, '#askres h3'));
      expect((await text(page, '#askres')).includes('Type a question'), 'walk: the card does not say that a question gets a command');
    } else expect(cmd.startsWith(`/learn --parts ${x.id} --depth `), 'walk: the command for a wanted part is ' + cmd);
    report('[walk] ask with a wanted part', await page.evaluate(inspect, 'main'));
    await shot('14b-ask-want', true);
    log.push(`want to learn: ${x.id}, no question: ${cmd ? 'command ' + cmd : 'no command'}, lessons offered ${found.length}`);
    // (b) the same part with a typed question: the lessons that may answer it, then the command with the question and the part
    const q = `What does the ${x.name} do?`;
    await page.fill('#askq', q);
    await page.click('main [data-a=ask]'); await page.waitForTimeout(60);
    const cmdQ = await text(page, '#askcmd'), wantQ = `/learn "${q.replace(/"/g, "'")}" --parts ${x.id} --depth ${DEPTH_WORD[d0]}${qz0 ? ' --quiz' : ''}`;
    expect(cmdQ === wantQ, `walk: with a question and a starred part the command is "${cmdQ}", not "${wantQ}"`);
    expect(await page.evaluate(() => { const h = document.querySelector('#askres h3'), pre = document.getElementById('askcmd'); return !!h && !!pre && /may answer it/.test(h.innerText) && !!(h.compareDocumentPosition(pre) & Node.DOCUMENT_POSITION_FOLLOWING); }), 'walk: with a question the lessons that may answer it do not come before the command');
    expect((await text(page, '#askres')).includes('If your agent does not know /learn, use /code-to-tutorial:learn'), 'walk: no line for an agent that does not know /learn');
    await page.click('main [data-a=copycmd]'); await page.waitForTimeout(80);
    const c1 = await clip(page); if (c1 !== null) expect(c1 === wantQ, 'walk: Copy copied ' + JSON.stringify(c1) + ', not the command alone');
    report('[walk] ask with a wanted part and a question', await page.evaluate(inspect, 'main'));
    await shot('14c-ask-want-question', true);
    log.push(`want to learn: ${x.id} with a question: ${cmdQ}`);
    await page.fill('#askq', '');
    await page.click(`#askwant [data-a=unwant][data-id="${x.id}"]`); await page.waitForTimeout(60);
    expect((await kept()).length === 0 && await page.locator('#askwant').count() === 0, 'walk: the × does not take the part off the list');
    await page.click('main [data-a=ask]'); await page.waitForTimeout(40);
    expect((await text(page, '#toast')).includes('Type a question'), 'walk: asking with no question and no part says nothing');
    await page.reload(); await page.waitForTimeout(60);
  });

  // (c) what a starred part lacks: a part whose lessons stop before Normal, and a part without a lesson, get the
  // command and a line that says what is missing; at Quick without a quiz the short lesson is enough
  await step('ask what is missing', async () => {
    const short = p.parts.find(x => { const ls = lessonsOf(p, x); return ls.length && ls.every(l => reach(l) < 2) && ls.some(l => reach(l) >= 1); });
    const none = p.parts.find(x => !lessonsOf(p, x).length);
    if (!short && !none) { log.push('ask what is missing: every part has a lesson at Normal'); return; }
    for (const [x, tag] of [[short, '14d-ask-short-lesson'], [none, '14e-ask-no-lesson']]) {
      if (!x) continue;
      const ls = lessonsOf(p, x);
      await setAsk(page, key, p.id, [x.id], 2, true);
      await go(single ? '' : b);
      await page.click('main [data-a=ask]'); await page.waitForTimeout(60);
      const cmd = await text(page, '#askcmd'), line = await text(page, '#askres .lacks'), want = `/learn --parts ${x.id} --depth normal --quiz`;
      expect(cmd === want, `walk: starred ${x.id} at Normal with a quiz: the command is "${cmd}", not "${want}"`);
      const say = !ls.length ? [`${x.name} has no lesson yet`] : [x.name, 'no deeper than ' + DEPTH_NAME[Math.max(...ls.map(reach))]].concat(ls.some(l => quizAt(l, 2)) ? [] : ['no quiz']);
      expect(say.every(w => line.includes(w)), `walk: for ${x.id} the card says "${line}", not what is missing (${say.join(', ')})`);
      const found = await page.evaluate(() => [...document.querySelectorAll('#askres a.item .t')].map(e => e.innerText.trim()));
      expect(found.length === Math.min(ls.length, 4) && found.every(t => ls.some(l => l.title === t)), `walk: the lessons ${x.id} has are not shown: ${found.join(' | ')}`);
      report(`[walk] ask, ${x.id} lacks`, await page.evaluate(inspect, 'main'));
      await shot(tag, true);
      log.push(`ask what is missing: ${x.id} says "${line}", command ${cmd}`);
      if (ls.length) {
        // at Quick without a quiz its lesson is enough: the lesson, and no command
        await page.click('main [data-k=askDepth][data-v="1"]'); await page.uncheck('#askquiz'); await page.waitForTimeout(40);
        const t = await text(page, '#askres');
        expect(!(await page.locator('#askcmd').count()) && ls.filter(l => reach(l) >= 1).every(l => t.includes(l.title)), `walk: at Quick without a quiz ${x.id}'s lesson is enough, yet the card says: ${t.slice(0, 120)}`);
        log.push(`ask what is missing: ${x.id} at Quick without a quiz: ${(await page.locator('#askcmd').count()) ? 'command' : 'no command'}`);
      }
    }
    await setAsk(page, key, p.id, [], 2, true);
  });

  // ask for a lesson
  await step('ask for a lesson', async () => {
    await go(single ? '' : b);
    const asked = (p.lessons[1] || p.lessons[0]).title;
    await page.fill('#askq', asked);
    await page.click('main [data-k=askDepth][data-v="3"]');
    expect((await page.inputValue('#askq')) === asked, 'walk: the typed question was lost after tapping the depth');
    await page.uncheck('#askquiz');
    expect((await page.inputValue('#askq')) === asked, 'walk: the typed question was lost after the quiz box');
    await page.click('main [data-a=ask]'); await page.waitForTimeout(60);
    const cmd = await text(page, '#askcmd');
    const want = `/learn "${asked.replace(/"/g, "'")}" --depth deep`;
    expect(cmd === want, `walk: ask command is "${cmd}", not "${want}"`);
    const hits = await page.locator('#askres a.item').count();
    expect(hits >= 1 && hits <= 3, `walk: asking a lesson's own title found ${hits} lessons`);
    await page.check('#askquiz');
    expect((await text(page, '#askcmd')) === want + ' --quiz', 'walk: ticking "With a quiz" does not add --quiz');
    await page.click('main [data-a=copycmd]'); await page.waitForTimeout(80);
    const c2 = await clip(page); if (c2 !== null) expect(c2 === want + ' --quiz', 'walk: Copy copied ' + c2);
    log.push(`ask: ${hits} found, command ${await text(page, '#askcmd')}`);
    await shot('14-ask', true);
    await page.locator('#askres a.item').first().click(); await page.waitForTimeout(60);
    await page.goBack(); await page.waitForTimeout(80);
    expect((await page.inputValue('#askq').catch(() => '')) === asked && await page.locator('#askcmd').count(), 'walk: after Back from a found lesson the question or its results are gone');

  });

  // how this was checked
  await step('the report', async () => {
    await page.locator('main a', { hasText: 'How this was checked' }).click(); await page.waitForTimeout(60);
    const rep = await text(page, 'main');
    if (p.checked && p.checked.commit) expect(rep.includes(p.checked.commit), 'walk: the report page does not name the commit');
    if (p.report && typeof p.report.claims === 'number') expect(rep.includes(`${p.report.claims} statements`), 'walk: the report page does not count the statements');
    const oq = (p.report && p.report.open_questions) || [];
    expect((await page.locator('main .oq li').count()) === oq.length, `walk: the report lists ${await page.locator('main .oq li').count()} open questions, the course has ${oq.length}`);
    log.push('report: ' + (await text(page, 'main .facts')).slice(0, 220));
    await shot('15-report', true);

  });

  // lessons on request: under their own step, each says what was asked; (d) one without a quiz offers none, its quiz
  // address says so, and it is marked done by hand; (e) one checked at another commit names that commit; (f) a section
  // checked at its own commit (added later) names that commit on its source sheet
  await step('lessons on request', async () => {
    const asked = p.lessons.filter(l => l.asked && typeof l.asked === 'object');
    if (!asked.length) { log.push('lessons on request: none in this course'); return; }
    const stp = p.steps.find(s => s.asked);
    await go(b + '/lessons');
    const card = page.locator('main .card').filter({ has: page.locator('h2', { hasText: new RegExp('^' + reEsc(stp ? stp.name : 'Asked for') + '$') }) });
    expect(await card.count() === 1, 'walk: the library has no card for the step of lessons on request');
    for (const l of asked) expect(await card.locator(`a[href$="/lesson/${enc(l.id)}"]`).count() === 1, `walk: ${l.id} does not stand under the step of lessons on request`);
    expect(!(await card.locator('.grp-n').count()), 'walk: the step of lessons on request is numbered like a step of the course');
    report('[walk] library with lessons on request', await page.evaluate(inspect, 'main'));
    await shot('19a-library-asked', true);
    for (const l of asked) {
      await go(b + '/lesson/' + enc(l.id));
      const line = await text(page, 'main .asked'), a = l.asked, q = String(a.question || '').replace(/\s+/g, ' ').trim();
      const names = (a.parts || []).map(i => (p.parts.find(x => x.id === i) || {}).name || i);
      expect(q ? line.startsWith('Asked: ') && line.includes(q) : line.startsWith('Asked for: ') && names.every(n => line.includes(n)), `walk: ${l.id} says "${line}"`);
      if (a.on) expect(line.includes(String(a.on).slice(0, 4)), `walk: ${l.id} does not give the day it was asked: "${line}"`);
      log.push(`asked: ${l.id} "${line}"`);
    }
    const nq = asked.find(l => !(l.quiz || []).length);
    if (nq) {
      const top = Math.max(...nq.sections.map(lv));
      await setState(page, key, { depth: 3 });
      await go(b + '/lesson/' + enc(nq.id));
      const t = await text(page, 'main');
      expect(!(await page.locator('main a[href*="/quiz/"]').count()) && !/Take the quiz/.test(t), `walk: ${nq.id} has no quiz, yet its page offers one`);
      expect(await page.locator('main .sec').count() === nq.sections.length, `walk: at Deep ${nq.id} does not show all its ${nq.sections.length} sections`);
      if (top < 3) expect(t.includes('This lesson goes no deeper than ' + DEPTH_NAME[top]), `walk: at Deep ${nq.id} does not say it goes no deeper than ${DEPTH_NAME[top]}`);
      report('[walk] lesson on request at Deep', await page.evaluate(inspect, 'main'));
      await shot('19b-asked-lesson-deep', true);
      await go(b + '/quiz/lesson/' + enc(nq.id));
      const qt = await text(page, 'main');
      expect(/no quiz/i.test(qt) && !/Question \d+ of/.test(qt) && !(await page.locator('main .opt, main .part').count()) && (await page.locator(`main a[href$="/lesson/${enc(nq.id)}"]`).count()) >= 1, `walk: the quiz address of ${nq.id} shows: ${qt.slice(0, 90)}`);
      report('[walk] quiz address of a lesson without a quiz', await page.evaluate(inspect, 'main'));
      await shot('19c-asked-quiz-address');
      log.push(`no quiz: ${nq.id}'s quiz address says "${qt.slice(0, 70)}"`);
      await page.locator(`main a.btn[href$="/lesson/${enc(nq.id)}"]`).click(); await page.waitForTimeout(60);
      await page.click('main [data-a=done]'); await page.waitForTimeout(60);
      const s = ((await stateOf(page, key)).p || {})[p.id] || {};
      expect(!!(s.done || {})[nq.id] && (await page.locator('main .tag.good', { hasText: 'Done' }).count()) === 1, `walk: ${nq.id} without a quiz cannot be marked done`);
      if (top < 3) expect(!(s.deep || {})[nq.id], `walk: ${nq.id} goes no deeper than ${DEPTH_NAME[top]}, yet done at Deep counts as gone deep`);
      log.push(`no quiz: ${nq.id} marked done ${!!(s.done || {})[nq.id]}, counted as deep ${!!(s.deep || {})[nq.id]}`);
      await setState(page, key, { depth: depthNow });
    }
    const cm = p.lessons.find(l => l.commit && l.commit !== (p.checked || {}).commit);
    if (cm) {
      await go(b + '/lesson/' + enc(cm.id));
      expect((await text(page, 'main')).includes(cm.commit), `walk: ${cm.id} was checked at ${cm.commit}, its page does not say so`);
      report('[walk] lesson checked at another commit', await page.evaluate(inspect, 'main'));
      await shot('19d-asked-commit', true);
      const sec = cm.sections.find(x => x.check === 'supported' && (x.evidence || []).length && lv(x) <= depthNow);
      if (sec) {
        await page.locator(`#sec-${sec.id} .chip`).first().click();
        const t = await text(page, '#sheet');
        const want = typeof sec.commit === 'string' && sec.commit ? sec.commit : cm.commit;
        expect(t.includes('at commit ' + want + '.'), `walk: the source sheet of ${cm.id}/${sec.id} does not name its commit ${want}: ${t.slice(-90)}`);
        await shot('19e-asked-commit-source');
        await page.click('#sheet [data-a=close]');
      }
      log.push(`checked at another commit: ${cm.id} names ${cm.commit}`);
    }
    const own = [];
    p.lessons.forEach(l => l.sections.forEach(x => { if (typeof x.commit === 'string' && x.commit && x.check === 'supported' && (x.evidence || []).length) own.push([l, x]); }));
    if (own.length) {
      const [l, x] = own[0];
      await setState(page, key, { depth: 3 });
      await go(b + '/lesson/' + enc(l.id));
      await page.locator(`#sec-${x.id} .chip`).first().click();
      const t = await text(page, '#sheet');
      expect(t.includes('at commit ' + x.commit + '.'), `walk: the source sheet of ${l.id}/${x.id} does not name its own commit ${x.commit}: ${t.slice(-90)}`);
      await shot('19f-section-commit-source');
      await page.click('#sheet [data-a=close]');
      await setState(page, key, { depth: depthNow });
      log.push(`section checked at its own commit: ${l.id}/${x.id} names ${x.commit}`);
    }
  });

  // feedback
  await step('feedback', async () => {
    await go(b + '/lesson/' + enc(la.id));
    await page.click('main [data-a=fb][data-v=down]');
    await page.fill('#fbt', 'The picture was hard to read');
    await page.click('#sheet [data-a=fbsend]'); await page.waitForTimeout(60);
    await go(b + '/lesson/' + enc(lb.id));
    await page.click('main [data-a=fb][data-v=up]'); await page.waitForTimeout(40);
    expect(await page.locator('main [data-a=fb][data-v=up][aria-pressed=true]').count(), 'walk: Yes does not show as pressed');

  });

  // me: sign in, feedback note, badges
  await step('me', async () => {
    await go('#/me');
    await page.click('main [data-a=signin]');
    expect((await text(page, '#sheet')).includes('this browser'), 'walk: sign-in does not say it stays in this browser');
    await page.fill('#nm', 'Robin Test'); await page.keyboard.press('Enter'); await page.waitForTimeout(80);
    expect((await text(page, 'main h1')) === 'Robin Test', 'walk: signed in, but the page is not named');
    const fbText = await text(page, 'main .card:has(h2:text("Feedback you gave"))');
    expect(/2 times/.test(fbText), 'walk: feedback count: ' + fbText);
    await page.click('main [data-a=copyfb]'); await page.waitForTimeout(80);
    const note = await clip(page);
    if (note !== null) expect(note.includes(la.id) && note.includes('down') && note.includes('hard to read') && note.includes('up'), 'walk: the feedback note is ' + JSON.stringify(note));
    log.push('feedback note: ' + JSON.stringify(note));
    const on = await page.locator('main .badge.on').count(), all = await page.locator('main .badge').count();
    log.push(`me: badges ${on} of ${all}`);
    await shot('16-me', true);

  });

  // went deep: finish a lesson at depth Deep
  await step('went deep', async () => {
    await setState(page, key, { depth: 3 });
    // a lesson with a Deep part: one that stops before Deep does not count as gone deep
    const hasDeep = l => (l.sections || []).some(x => lv(x) >= 3);
    const deepL = p.lessons.find(l => !(l.quiz || []).length && hasDeep(l)) || [...p.lessons].reverse().find(hasDeep) || p.lessons[p.lessons.length - 1];
    await go(b + '/lesson/' + enc(deepL.id));
    await page.click('main [data-a=done]'); await page.waitForTimeout(60);
    await go('#/me');
    expect(await page.locator('main .badge.on', { hasText: 'Went deep' }).count(), 'walk: "Went deep" not earned after a lesson done at depth Deep');
    for (const name of ['First lesson', 'Perfect quiz', 'Map walker']) expect(await page.locator('main .badge.on', { hasText: name }).count(), `walk: badge "${name}" not earned`);
    if ((p.weeks || []).length) expect(await page.locator('main .badge.on', { hasText: 'Up to date' }).count(), 'walk: badge "Up to date" not earned');

  });

  // dark
  await step('dark', async () => {
    await page.click('main [data-k=theme][data-v=dark]'); await page.waitForTimeout(60);
    const dark = await page.evaluate(() => [document.documentElement.dataset.theme, getComputedStyle(document.body).backgroundColor]);
    expect(dark[0] === 'dark' && dark[1] !== 'rgb(243, 244, 247)', 'walk: dark theme not applied: ' + dark.join(' '));
    await shot('17-me-dark');
    await go(b + '/lesson/' + enc((p.lessons.find(l => l.sections.some(s => s.kind === 'unknown')) || la).id));
    await shot('18-lesson-dark', true);
    await go('#/me');
    await page.click('main [data-k=theme][data-v=light]');

  });

  // quizzes off, badges off
  await step('switches off', async () => {
    await page.click('main [data-k=quizzes][data-v=false]');
    await go(b + '/lesson/' + enc(la.id));
    expect(!(await page.locator('main a[href*="/quiz/"]').count()), 'walk: quizzes off, but a lesson still links its quiz');
    await go('#/me');
    await page.click('main [data-k=games][data-v=false]');
    expect(!(await page.locator('main .badge').count()) && !(await page.locator('main .ring').count()), 'walk: badges off, but the Me page still shows badges or rings');
    await go(single ? '' : b);
    expect(!(await page.locator('main .ring').count()), 'walk: badges off, but the project page shows a ring');
    await go('#/me');
    await page.click('main [data-k=games][data-v=true]');
    await page.click('main [data-k=quizzes][data-v=true]');
  });

  // Back: closes a sheet by going back one address, and a quiz keeps its place
  await step('back', async () => {
    if ((p.parts || []).length) {
      await go(b + '/lessons');
      await page.evaluate(h => { location.hash = h; }, b + '/map'); await page.waitForTimeout(40);
      await page.locator('main .part').first().click();
      await page.goBack(); await page.waitForTimeout(60);
      const s = await page.evaluate(() => [document.getElementById('sheet').open, location.hash]);
      expect(!s[0] && s[1] === b + '/lessons', 'walk: Back with a sheet open: ' + s.join(' '));
    }
    const qL = p.lessons.find(l => byDepth(l.quiz, 3).length > 1);
    if (qL) {
      await go(b + '/lesson/' + enc(qL.id));
      await page.locator(`main a[href$="/quiz/lesson/${enc(qL.id)}"]`).click(); await page.waitForTimeout(40);
      await answer(page, byDepth(qL.quiz, 3)[0], true);
      await page.click('main [data-a=next]');
      await page.goBack(); await page.waitForTimeout(40);
      await page.goForward(); await page.waitForTimeout(40);
      const t = await text(page, 'main');
      expect(/Question 2 of/.test(t), 'walk: Back and Forward lost the place in a quiz: ' + t.slice(0, 60));
    }
  });
  expect(await page.evaluate(k => !!localStorage.getItem(k), key), `walk: nothing kept under ${key}`);
  log.push('storage key: ' + key);
  await ctx.close();

  // a laptop
  const d = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const p2 = await d.newPage(); watch(p2, 'desk');
  const asked = p.lessons.filter(l => l.asked).map(l => [b + '/lesson/' + enc(l.id), '24-desk-' + l.id]);
  for (const [h, n] of [[single ? '' : b, '20-desk-project'], [b + '/lesson/' + enc(p.lessons[0].id), '21-desk-lesson'], [b + '/map', '22-desk-map'], [b + '/report', '23-desk-report'], [b + '/lessons', '25-desk-lessons']].concat(asked)) {
    await p2.goto(URL + h); await p2.waitForTimeout(60);
    if (SHOTS) await p2.screenshot({ path: path.join(SHOTS, n + '.png'), fullPage: true });
  }
  await d.close();
}

(async () => {
  const browser = await chromium.launch();
  const first = await browser.newPage();
  watch(first, 'load');
  await first.goto(URL);
  const C = await first.evaluate(() => window.COURSE || null);
  await first.close();
  if (!C || !Array.isArray(C.projects) || !C.projects.length) { console.error('FAILED window.COURSE is missing in ' + dir); process.exit(1); }
  for (const p of C.projects) for (const k of ['parts', 'groups', 'lessons', 'weeks', 'test']) p[k] = p[k] || [];
  const key = 'c2t.v1.' + C.projects[0].id;
  const P0 = C.projects[0], b0 = '#/p/' + enc(P0.id);

  const askedL = (P0.lessons || []).filter(l => l.asked).map(l => [b0 + '/lesson/' + enc(l.id), 'lesson-' + l.id]);
  let n = await sweep(browser, C, key, SIZES, { shots: [[b0 + '/map', 'map'], [b0 + '/lesson/' + enc((P0.lessons[0] || {}).id), 'lesson']].concat(askedL) });

  // one project: the start address is that project's page
  if (C.projects.length > 1) {
    const init = () => { let c; Object.defineProperty(window, 'COURSE', { configurable: true, get() { return c; }, set(v) { if (v && v.projects) v.projects = v.projects.slice(0, 1); c = v; } }); };
    const C1 = Object.assign({}, C, { projects: [P0] });
    n += await sweep(browser, C1, key, [[320, 568]], { init, tag: 'one-' });
    const ctx = await browser.newContext({ viewport: { width: 320, height: 568 }, hasTouch: true, isMobile: true });
    await ctx.addInitScript(init);
    const page = await ctx.newPage(); watch(page, 'one');
    await page.goto(URL); await page.waitForTimeout(60);
    expect((await text(page, 'main h1')) === P0.name, 'one project: the start address does not show the project');
    expect(!(await page.locator('main a', { hasText: 'Projects' }).count()), 'one project: the project page still links a list of projects');
    const hrefs = await page.evaluate(() => [...document.querySelectorAll('.foot a')].map(a => a.getAttribute('href')));
    expect(hrefs.join(' ') === `#/ ${b0}/lessons ${b0}/map #/me`, 'one project: the foot bar links ' + hrefs.join(' '));
    await page.goto(URL + b0 + '/lessons'); await page.waitForTimeout(40);
    expect((await page.locator('main a.crumb').getAttribute('href')) === '#/', 'one project: the library\'s way back is not the start');
    if (SHOTS) { await page.goto(URL); await page.waitForTimeout(60); await page.screenshot({ path: path.join(SHOTS, '00-one-project-320.png'), fullPage: true }); }
    log.push('one project: start shows ' + P0.name);
    await ctx.close();
  } else {
    const page = await browser.newPage(); watch(page, 'one');
    await page.goto(URL); await page.waitForTimeout(60);
    expect((await text(page, 'main h1')) === P0.name, 'one project: the start address does not show the project');
    await page.close();
  }

  // no data.js: one plain sentence
  const nb = await browser.newPage(); watch(nb, 'bare', /ERR_FILE_NOT_FOUND|Failed to load resource/);
  await nb.goto('file://' + path.join(bare, 'index.html')); await nb.waitForTimeout(60);
  const t = await text(nb, 'main');
  expect(/course data/.test(t) && /not found/.test(t), 'no data.js: the page says ' + t);
  log.push('no data.js: ' + t);
  await nb.close();

  await walk(browser, C, key);
  await browser.close();

  console.log(`FOLDER ${dir}`);
  console.log(`ADDRESSES ${n} checked (${routesFor(C).length} a size and depth, ${SIZES.length} sizes, depth Quick and Deep)`);
  console.log('WALK'); log.forEach(l => console.log('  ' + l));
  const uniq = [...new Set(problems)];
  console.log('PROBLEMS ' + uniq.length); uniq.slice(0, 80).forEach(x => console.log('  ' + x));
  process.exit(uniq.length ? 1 : 0);
})().catch(e => { console.error('FAILED', e); process.exit(1); });
