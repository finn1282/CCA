// PASS_D70_P10b: headless-shell check of the Phase B dashboard against a LOCAL app (own localhost page only, D53).
// usage: node p10b_cdp.mjs <url> <w> <h> <outdir> <label> [kill_pid_after_load]
// Prints one JSON object: every network request (origin check), console errors / exceptions, status-rail texts,
// per-view layout (overflow, empty bottom strip), the seven presentation anchors, D51 metric scan over all text,
// titles and the map hover cards, links (token kept, same origin), M6 line clamp, offline state if a pid is given.
import { spawn } from "node:child_process";
import { writeFileSync, mkdirSync } from "node:fs";
const [url, w, h, outdir, label, killPid] = process.argv.slice(2);
mkdirSync(outdir, { recursive: true });
const H = process.env.HOME + "/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell";
const port = 20000 + Math.floor(Math.random() * 20000);
const ch = spawn(H, ["--no-sandbox", "--hide-scrollbars", `--remote-debugging-port=${port}`, `--window-size=${w},${h}`, "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let tgt;
for (let i = 0; i < 60 && !tgt; i++) { await sleep(200); try { tgt = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page"); } catch {} }
if (!tgt) { ch.kill(); console.error("no devtools target"); process.exit(3); }
const ws = new WebSocket(tgt.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = {}; const reqs = []; const errs = [];
ws.onmessage = (m) => {
  const d = JSON.parse(m.data);
  if (d.id && pend[d.id]) { pend[d.id](d.result || d.error); delete pend[d.id]; return; }
  if (d.method === "Network.requestWillBeSent") reqs.push({ url: d.params.request.url, tok: JSON.stringify(d.params.request.headers || {}).includes("X-Admin-Token") });
  if (d.method === "Runtime.exceptionThrown") errs.push("EXC " + (d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 200));
  if (d.method === "Runtime.consoleAPICalled" && ["error", "warning", "assert"].includes(d.params.type)) errs.push(d.params.type + " " + d.params.args.map((a) => a.value ?? a.description ?? "").join(" ").slice(0, 200));
  if (d.method === "Log.entryAdded" && ["error", "warning"].includes(d.params.entry.level)) errs.push("LOG " + d.params.entry.level + " " + d.params.entry.text.slice(0, 160) + " " + (d.params.entry.url || ""));
};
const send = (method, params = {}) => new Promise((r) => { pend[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const ev = async (e) => { const r = await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true }); return r.result ? r.result.value : r; };
const shot = async (name) => { const r = await send("Page.captureScreenshot", { format: "png" }); writeFileSync(`${outdir}/${label}_${name}.png`, Buffer.from(r.data, "base64")); };
const RAIL = `(() => { const t = (i) => { const e = document.getElementById(i); return e ? e.innerText.replace(/\\s+/g, " ").trim() : null; };
  const b = document.getElementById('offline-banner');
  return {mode: t('mode'), conn: t('conn'), chain: t('chain-chip'), nlp: t('nlp-chip'), models: t('model-chips'), layer: t('layer-lab'),
    rec_age: t('rec-age'), brief_chip: t('brief-chip'), banner: b && !b.classList.contains('hidden') ? t('offline-banner') : null,
    cam_lab: t('cam-lab'), sat_lab: t('sat-lab'), drone_lab: t('drone-lab'), m1: (document.body.innerText.match(/M1[^\\n]{0,40}PROVISIONAL|PROVISIONAL/g) || []).length,
    tileA1: (document.querySelector('#map [data-b="DEMO-A1"]') || {}).innerText?.replace(/\s+/g, ' '),
    chain_cls: document.getElementById('chain-chip').className, nlp_cls: document.getElementById('nlp-chip').className,
    live_words: [...document.querySelectorAll('.view.on *, header *, .rail *')].filter((e) => e.children.length === 0 && /\blive\b/i.test(e.textContent) && e.offsetParent).map((e) => e.textContent.trim().slice(0, 40) + ' [' + (e.className || e.parentElement.className) + ']').slice(0, 12),
    node_title: (document.querySelector('#live-card h2') || {}).textContent,
    buttons_disabled: [...document.querySelectorAll('button.btn')].filter((x) => x.disabled).map((x) => x.id)}; })()`;
const out = { label, url, viewport: `${w}x${h}` };
try {
  await send("Network.enable"); await send("Runtime.enable"); await send("Log.enable"); await send("Page.enable");
  const mobile = +w < 600;
  await send("Emulation.setDeviceMetricsOverride", { width: +w, height: +h, deviceScaleFactor: 1, mobile });
  await send("Page.navigate", { url });
  await sleep(8000);
  out.rail = await ev(RAIL);
  const isHarv = url.includes("/harvester");
  if (isHarv) {
    out.harvester = await ev(`(() => ({text: document.body.innerText.slice(0, 900), hover: document.documentElement.scrollWidth > innerWidth,
      sw: document.documentElement.scrollWidth, iw: innerWidth, links: [...document.querySelectorAll('a')].map((a) => a.href)}))()`);
    await shot("harvester");
  } else {
    // views
    out.views = {};
    for (const v of ["overview", "decisions", "field", "screening", "evidence", "models"]) {
      await ev(`location.hash = 'view-${v}'`); await sleep(1500);
      out.views[v] = await ev(`(() => { const v = document.getElementById('view-${v}'); const r = v.getBoundingClientRect();
        const cards = [...v.querySelectorAll(':scope .card, :scope > * .card')].filter((c) => c.offsetParent);
        const bottom = Math.max(...cards.map((c) => c.getBoundingClientRect().bottom));
        return {on: v.classList.contains('on'), view_h: Math.round(r.height), view_bottom: Math.round(r.bottom), scroll_h: v.scrollHeight, client_h: v.clientHeight,
          v_scroll: v.scrollHeight > v.clientHeight + 2, h_overflow: document.documentElement.scrollWidth > innerWidth,
          cards_bottom: Math.round(bottom), empty_bottom_px: Math.round(r.bottom - bottom)}; })()`);
      await shot("view_" + v);
    }
    // anchors
    out.anchors = {};
    for (const a of ["mode", "flow-card", "rec-card", "cam-card", "harvest-card", "cascade-card", "ev-card"]) {
      await ev(`location.hash = ''`); await sleep(300);
      await ev(`location.hash = '${a}'`); await sleep(1200);
      out.anchors[a] = await ev(`(() => { const on = document.querySelector('.view.on'); const e = document.getElementById('${a}'); const r = e.getBoundingClientRect();
        return {view: on && on.id, in_view: r.bottom > 0 && r.top < innerHeight && r.width > 0, title: document.getElementById('view-title').textContent}; })()`);
    }
    // map hover cards (all blocks)
    await ev(`location.hash = 'view-overview'`); await sleep(800);
    out.tips = await ev(`(async () => { const o = []; for (const b of document.querySelectorAll('#map .blk')) { b.dispatchEvent(new MouseEvent('mouseenter')); await new Promise((r) => setTimeout(r, 60)); o.push(document.getElementById('map-tip').innerText.replace(/\\s+/g, ' ')); } return o; })()`);
    // map layers (provenance labels)
    out.layers = await ev(`(async () => { const o = {}; for (const b of document.querySelectorAll('#layers button')) { b.click(); await new Promise((r) => setTimeout(r, 400)); o[b.textContent.trim()] = document.getElementById('layer-lab').innerText.replace(/\\s+/g, ' '); } document.querySelector('#layers button').click(); return o; })()`);
    // M6 clamp
    await ev(`location.hash = 'rec-card'`); await sleep(800);
    out.m6 = await ev(`(() => { const e = document.getElementById('rec-ml'); const lh = parseFloat(getComputedStyle(e).lineHeight) || 16; return {h: e.clientHeight, sh: e.scrollHeight, lines_shown: Math.round(e.clientHeight / lh), text: e.innerText.slice(0, 200), title: e.title.slice(0, 200)}; })()`);
    // links
    out.links = await ev(`(() => [...document.querySelectorAll('a[href]')].map((a) => a.href).filter((u) => !u.includes('#') || u.includes('token')).slice(0, 40))()`);
    // D51 scan: all text incl. hidden views, titles, aria labels, tips
    const all = await ev(`(() => document.body.textContent + ' || ' + [...document.querySelectorAll('[title],[aria-label]')].map((e) => (e.title || '') + ' ' + (e.getAttribute('aria-label') || '')).join(' | '))()`);
    const blob = all + " || " + (out.tips || []).join(" | ");
    writeFileSync(`${outdir}/${label}_text.txt`, blob);
    out.metric_hits = [...new Set(blob.match(/(accuracy|acc\.|recall|precision|mAP\d*|F1|AUC|IoU|MAE|RMSE|R²|kappa|top-1)[^|\n]{0,40}\d[^|\n]{0,10}|\b0\.(8[5-9]|9\d)\d*\b[^|\n]{0,20}|\b(8[5-9]|9\d)(\.\d)?\s?%[^|\n]{0,30}/gi) || [])].slice(0, 30);
    // Models view card text
    await ev(`location.hash = 'view-models'`); await sleep(1000);
    out.models_text = await ev(`document.getElementById('models').innerText.replace(/\\s+/g, ' ').slice(0, 1500)`);
    await ev(`location.hash = 'view-decisions'`); await sleep(1500);
    await shot("decisions_again");
  }
  if (killPid) {
    await ev(`location.hash = 'view-overview'`);
    process.kill(+killPid, "SIGTERM");
    await sleep(9000);
    out.offline_rail = await ev(RAIL);
    await shot("offline_overview");
    await ev(`location.hash = 'view-decisions'`); await sleep(1500);
    await shot("offline_decisions");
    out.offline_rail_decisions = await ev(RAIL);
    await ev(`location.hash = 'view-overview'`);
    if (process.env.WAIT_RECOVER) { await sleep(+process.env.WAIT_RECOVER); out.recovered_rail = await ev(RAIL); await shot("recovered_overview"); }
  }
} catch (e) { out.error = String(e); }
const origin = new URL(url).origin;
out.requests_total = reqs.length;
out.external = [...new Set(reqs.map((r) => r.url).filter((u) => !u.startsWith(origin) && !u.startsWith("data:") && !u.startsWith("blob:")))];
out.token_header_to_other_origin = reqs.filter((r) => r.tok && !r.url.startsWith(origin)).map((r) => r.url);
out.token_in_url_other_origin = reqs.filter((r) => r.url.includes("token=") && !r.url.startsWith(origin)).map((r) => r.url);
out.errors = [...new Set(errs)];
console.log(JSON.stringify(out, null, 1));
ch.kill(); ws.close(); process.exit(0);
