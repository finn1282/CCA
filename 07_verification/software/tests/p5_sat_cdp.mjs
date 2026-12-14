// PASS_D70_P5: headless check that the dashboard shows REAL DATA for a (synthetic) satellite.json (D53: own localhost).
// usage: node p5_sat_cdp.mjs <url>
import { spawn } from "node:child_process";
const [url] = process.argv.slice(2);
const H = process.env.HOME + "/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell";
const port = 9900 + Math.floor(Math.random() * 90);
const ch = spawn(H, ["--no-sandbox", `--remote-debugging-port=${port}`, "--window-size=1920,1080", "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let tgt;
for (let i = 0; i < 50 && !tgt; i++) { await sleep(200); try { tgt = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page"); } catch {} }
const ws = new WebSocket(tgt.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = {};
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) { pend[d.id](d.result); delete pend[d.id]; } };
const send = (method, params = {}) => new Promise((r) => { pend[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result.value;
try {
  await send("Page.navigate", { url });
  await sleep(6000);
  await ev(`(() => { const b = [...document.querySelectorAll('button')].find((x) => /ndvi/i.test(x.textContent) || x.dataset.layer === 'ndvi'); if (b) b.click(); return !!b; })()`);
  await sleep(800);
  console.log(JSON.stringify(await ev(`(() => ({ sat_lab: document.getElementById('sat-lab')?.innerText,
    sat_src: document.getElementById('sat-src')?.innerText,
    sat_img_visible: !document.getElementById('sat-img')?.classList.contains('hidden'),
    sat_img_loaded: document.getElementById('sat-img')?.complete,
    ndvi_chart_visible: !document.getElementById('ndvi-chart')?.parentElement.classList.contains('hidden'),
    m5_card: [...document.querySelectorAll('*')].map((e) => e.innerText || '').find((t) => /^M5/.test(t) && t.length < 200) || null,
    simulated_near_sat: /SIMULATED until the Earth Engine/.test(document.body.innerText),
    sentinel_legend: /Sentinel-2/.test(document.body.innerText) }))()`)));
} finally { ws.close(); ch.kill(); }
