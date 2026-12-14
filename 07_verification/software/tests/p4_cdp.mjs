// PASS_D70_P4: headless-shell check of the dashboard (D53: own localhost page only).
// usage: node p4_cdp.mjs <url> <w> <h> <outprefix>
// Prints JSON: layout numbers (flow wrap, cascade size, horizontal overflow), chip texts, metric-like strings in the
// rendered text; writes <outprefix>_text.txt and screenshots of the flow and cascade cards.
import { spawn } from "node:child_process";
import { writeFileSync } from "node:fs";
const [url, w, h, out] = process.argv.slice(2);
const H = process.env.HOME + "/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell";
const port = 9900 + Math.floor(Math.random() * 90);
const ch = spawn(H, ["--no-sandbox", "--hide-scrollbars", `--remote-debugging-port=${port}`, `--window-size=${w},${h}`, "about:blank"], { stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let tgt;
for (let i = 0; i < 50 && !tgt; i++) { await sleep(200); try { tgt = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === "page"); } catch {} }
const ws = new WebSocket(tgt.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
let id = 0; const pend = {};
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pend[d.id]) { pend[d.id](d.result); delete pend[d.id]; } };
const send = (method, params = {}) => new Promise((r) => { pend[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
const ev = async (e) => (await send("Runtime.evaluate", { expression: e, returnByValue: true, awaitPromise: true })).result.value;
try {
  await send("Emulation.setDeviceMetricsOverride", { width: +w, height: +h, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url });
  await sleep(6000);
  await ev(`(() => { const b = document.getElementById('tile-run'); if (b && !b.disabled) b.click(); return 1; })()`);
  await sleep(3000);
  const m = await ev(`(() => { const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return {top: Math.round(b.top + scrollY), h: Math.round(b.height), w: Math.round(b.width)}; };
    const f = document.getElementById('flow');
    const txt = document.body.innerText;
    const metr = (txt.match(/(accuracy|recall|precision|mAP|MAE|F1|0\\.9\\d{2}|0\\.8[5-9]\\d)[^\\n]{0,50}/gi) || []);
    return {viewport: innerWidth + 'x' + innerHeight, page_h: document.documentElement.scrollHeight,
            cascade: r('#cascade-card'), drone_canvas: r('#drone-canvas'), ground: r('#ground-list'), flow: r('#flow'),
            cascade_fits_viewport: (() => { const b = document.getElementById('cascade-card').getBoundingClientRect(); return b.height <= innerHeight; })(),
            flow_h_overflow: f.scrollWidth - f.clientWidth, flow_wrap: getComputedStyle(f).flexWrap,
            page_h_overflow: document.documentElement.scrollWidth - innerWidth,
            chips: document.getElementById('model-chips').innerText.replace(/\\n+/g, ' | '),
            nlp_chip: document.getElementById('nlp-chip').innerText, cam_model: document.getElementById('cam-model').innerText,
            brief_chip: document.getElementById('brief-chip').innerText, drone_msg: document.getElementById('drone-msg').innerText,
            metric_like: metr.slice(0, 20), text_len: txt.length, _txt: txt}; })()`);
  writeFileSync(`${out}_text.txt`, m._txt); delete m._txt;
  console.log(JSON.stringify(m));
  for (const sec of ["cascade-card", "flow-card"]) {
    await ev(`(document.getElementById('${sec}').scrollIntoView(), 1)`); await sleep(500);
    const s = await send("Page.captureScreenshot", { format: "png" });
    writeFileSync(`${out}_${sec}.png`, Buffer.from(s.data, "base64"));
  }
} finally { ws.close(); ch.kill(); }
process.exit(0);
