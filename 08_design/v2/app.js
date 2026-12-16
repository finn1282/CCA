// SawitSense console (08_design prototype): vanilla JS + vendored Chart.js. All backend access goes through api.js
// (window.SawitAPI), so the same file runs on fixtures (prototype) or on the live /api/v1 (integration).
// Logic, polling budget and honesty rules are ported 1:1 from 03_software/src/static/app.js; element IDs are kept.
const A = window.SawitAPI;
const API = A.base;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const lab = (s) => `<span class="lab ${esc(String(s).split(" ")[0])}">${esc(s)}</span>`;
const get = (p) => A.get(p);
const post = (p, b) => A.post(p, b);
const GLYPH = { ok: "✓", watch: "◆", act: "▲", none: "–" };
const LED2S = { green: "ok", amber: "watch", red: "act" };
const pretty = (a) => String(a || "").replace(/_/g, " ");
const hhmmss = (t) => (t || "").slice(11, 19);
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;

function toast(msg, kind = "") {
  const t = document.createElement("div"); t.className = "toast " + kind; t.textContent = msg;
  $("toasts").appendChild(t); setTimeout(() => t.remove(), 4200);
}
function countTo(el, to) {   // subtle count-up for KPI numbers on change
  const from = parseFloat(el.textContent) || 0;
  if (reduced || !isFinite(to) || from === to) { el.textContent = to; return; }
  const t0 = performance.now(), d = 500;
  const f = (t) => { const k = Math.min(1, (t - t0) / d); el.textContent = Math.round(from + (to - from) * (1 - (1 - k) ** 3)); if (k < 1) requestAnimationFrame(f); };
  requestAnimationFrame(f);
}

// ---------- router: views + #<card-id> deep links (the presentation frame navigates with #mode, #flow-card, #rec-card …)
const VIEWS = [...document.querySelectorAll(".view")];
function showView(name, focusEl) {
  const v = $("view-" + name) || VIEWS[0];
  VIEWS.forEach((x) => x.classList.toggle("on", x === v));
  document.querySelectorAll(".nav").forEach((n) => { if (n.dataset.view === v.id.slice(5)) n.setAttribute("aria-current", "page"); else n.removeAttribute("aria-current"); });
  $("view-title").textContent = v.dataset.title;
  if (focusEl && focusEl !== v && v.contains(focusEl)) {
    const card = focusEl.closest(".card") || focusEl;
    requestAnimationFrame(() => { card.scrollIntoView({ block: "nearest" }); card.classList.remove("flash"); void card.offsetWidth; card.classList.add("flash"); });
  } else v.scrollTop = 0;
  window.dispatchEvent(new Event("resize"));   // charts/timeline size to the now-visible view
  if (v.id === "view-decisions") renderTimeline(false);
}
function route() {
  const id = decodeURIComponent(location.hash.slice(1));
  if (!id) return showView("overview");
  if (id.startsWith("view-")) return showView(id.slice(5));
  const el = $(id);
  const v = el && el.closest(".view");
  if (v) showView(v.id.slice(5), el); else if (el) showView("overview"); else showView("overview");
}
window.addEventListener("hashchange", route);
document.querySelectorAll(".nav").forEach((n) => (n.onclick = () => { history.replaceState(null, "", "#view-" + n.dataset.view); showView(n.dataset.view); }));

// ---------- theme (dark default, light option; ?theme= or the toggle)
function applyChartDefaults() {
  Chart.defaults.font.family = css("--sans") || "system-ui";
  Chart.defaults.font.size = Math.round(parseFloat(getComputedStyle(document.documentElement).fontSize) * 0.8);
  Chart.defaults.color = css("--chart-ink");
  Chart.defaults.borderColor = css("--chart-grid");
  Object.assign(Chart.defaults.plugins.tooltip, { backgroundColor: css("--surface-3"), titleColor: css("--ink"), bodyColor: css("--ink-2"),
    borderColor: css("--line-strong"), borderWidth: 1, padding: 10, cornerRadius: 8, titleFont: { weight: "700" }, displayColors: true, boxPadding: 4 });
  Chart.defaults.plugins.title.color = css("--ink");
  Chart.defaults.plugins.title.font = { weight: "700", size: Chart.defaults.font.size + 1 };
  Chart.defaults.plugins.title.align = "start";
  Chart.defaults.elements.bar.borderRadius = 4;
  Chart.defaults.scale.grid.color = css("--chart-grid");
  Chart.defaults.scale.border = { display: false };
}
function resetCharts() {
  Object.keys(charts).forEach((k) => { charts[k].destroy(); delete charts[k]; });
  [crewChart, zChart, ndviChart].forEach((c) => c && c.destroy()); crewChart = zChart = ndviChart = null;
  applyChartDefaults();
  if (soilDevice) renderChart(soilDevice).catch(() => {});
  renderHarvest().catch(() => {}); if (cascadeData) renderCascade().catch(() => {});
  renderMap(); renderTimeline(false);
}
$("theme").onclick = () => {
  const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = t; try { localStorage.setItem("sawit-theme", t); } catch (e) {}
  resetCharts();
};
applyChartDefaults();
let fsBase = getComputedStyle(document.documentElement).fontSize;
window.addEventListener("resize", () => { const f = getComputedStyle(document.documentElement).fontSize; if (f !== fsBase) { fsBase = f; resetCharts(); } else renderTimeline(false); });

let soilDevice = null, currentEv = null, lastRipenessEv = null, selBlock = null;
let latestSoil = [], plan = null, cascadeData = null, satData = null, lastLatest = null;

// ---------- live soil + recommendation
const TILES = [
  ["soil_moisture_pct", "Soil moisture", "%"], ["soil_ph", "Soil pH", ""], ["tds_ppm", "TDS", "ppm"],
  ["ec_us_cm", "EC", "µS/cm"], ["soil_temp_c", "Soil temp", "°C"], ["air_temp_c", "Air temp", "°C"], ["air_rh_pct", "Air RH", "%"],
];
function tileStatus(k, v, cal) {   // visual hint only; the decision is the server's
  const t = (META && META.thresholds) || {};
  if (v == null) return "";
  if (k === "soil_moisture_pct") return v < t.moisture_low ? "act" : v > t.moisture_high ? "watch" : "";
  if (k === "soil_ph") return v < t.ph_lime ? "act" : v < t.ph_watch_top || v > t.ph_high ? "watch" : "";
  if (k === "tds_ppm" && cal && cal.tds_baseline_ppm) { const b = cal.tds_baseline_ppm, m = cal.tds_margin ?? 0.3; return v < b * (1 - m) || v > b * (1 + m) ? "watch" : ""; }
  return "";
}
let prevTiles = {};
function renderSoil(s, serverTime) {
  $("soil-dev").textContent = `${s.device_id} · block ${s.block_id} · seq ${s.seq ?? "—"} · ${hhmmss(s.received_at)} UTC`;
  $("tiles").innerHTML = TILES.map(([k, l, u]) => {
    const v = s.reading[k];
    const lb = k === "ec_us_cm" && s.reading.ec_derived ? "EC (≈TDS/0.5)" : l;
    const st = tileStatus(k, v, s.calibration);
    const tick = prevTiles[k] !== undefined && prevTiles[k] !== v ? " tick" : "";
    return `<div class="tile ${v == null ? "null" : ""} ${st ? "s-" + st : ""}${tick}" title="${esc(lb)}${st ? " · " + st : ""}"><div class="v">${v == null ? "sensor offline" : esc(v) + (u ? `<small>${u}</small>` : "")}</div><div class="l">${st ? GLYPH[st] + " " : ""}${lb}</div></div>`;
  }).join("") + `<div class="tile"><div class="v" style="font-size:var(--fs-md)">${esc(s.reading.rssi_dbm ?? "—")}<small>dBm</small></div><div class="l">${s.buffered ? "buffered replay" : "signal"}</div></div>`;
  prevTiles = { ...s.reading };
  const r = s.recommendation;
  const actChanged = currentEv && currentEv !== s.evidence_id && $("rec-main").querySelector(".act").textContent !== pretty(r.action);
  currentEv = s.evidence_id;
  $("rec-main").querySelector(".led").className = "led " + r.led;
  const act = $("rec-main").querySelector(".act");
  act.textContent = pretty(r.action);
  if (actChanged) { act.classList.remove("changed"); void act.offsetWidth; act.classList.add("changed"); }
  $("rec-block").textContent = `Block ${s.block_id} · ${LED2S[r.led] === "act" ? "▲ act now" : LED2S[r.led] === "watch" ? "◆ watch" : "✓ ok"}`;
  const pc = Math.round(r.confidence * 100);
  $("rec-conf").innerHTML = `confidence ${pc}%${r.needs_review ? ' · <span class="flag">⚑ needs review</span>' : ""}<div class="meter" aria-hidden="true"><i style="width:${pc}%"></i></div>`;
  $("rec-reason").textContent = r.reason; $("rec-reason").title = r.reason;
  $("rec-actions").innerHTML = r.actions.map((a) =>
    `<li class="sev-${esc(a.severity)}"><span class="rid">${esc(a.rule_id)}</span><span><b>${esc(pretty(a.action))}</b> · ${esc(a.reason)}</span></li>`).join("") +
    (r.notes || []).map((n) => `<li class="sev-low"><span class="rid">NOTE</span><span>${esc(n)}</span></li>`).join("");
  $("rec-cf").textContent = r.counterfactual || ""; $("rec-cf").classList.toggle("hidden", !r.counterfactual);
  $("rec-sim").classList.toggle("hidden", !r.simulated);
  if (r.ml) {
    const att = r.ml.attributions.map((a) => `${a.feature} ${a.contribution > 0 ? "+" : ""}${a.contribution}`).join(", ");
    $("rec-ml").innerHTML = `${lab("SIMULATED")} M6 tree (${esc(r.ml.model_version)}, simulated training data): ${r.ml.agrees_with_rules ? "agrees" : "<b>DISAGREES</b>"} with rules` + (att ? ` · drivers: ${esc(att)}` : "");
    $("rec-ml").title = `M6 tree (${r.ml.model_version}, simulated training data): ${r.ml.agrees_with_rules ? "agrees" : "DISAGREES"} with rules` + (att ? ` · drivers: ${att}` : "");
  } else { $("rec-ml").textContent = ""; $("rec-ml").title = ""; }
  $("rec-ev").textContent = s.evidence_id;
  const rv = s.reviews || [];
  $("rec-review").textContent = rv.length ? rv.map((x) => `${x.decision} by ${x.by}${x.override_action ? " → " + x.override_action : ""}`).join("; ") : "";
  const age = serverTime ? (Date.parse(serverTime) - Date.parse(s.received_at)) / 1000 : 0;
  const stale = age > 120;
  $("rec-age").className = "lab " + (stale ? "STALE" : "LIVE");
  $("rec-age").textContent = stale ? `reading ${age > 5400 ? Math.round(age / 3600) + " h" : Math.round(age / 60) + " min"} old` : "LIVE";
}

// ---------- D2: four sensor charts with threshold bands (S-31: bands follow INTERFACES §4 via /meta)
let META = null, lastCal = null;
const charts = {};
const ACTION_COLOR = (a) => (a === "irrigate" || a === "lime" ? css("--act") : a === "ok" ? css("--ok") : css("--watch"));
const alpha = (hex, a) => { const h = hex.replace("#", ""); const n = parseInt(h.length === 3 ? h.replace(/./g, "$&$&") : h, 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };
const bandsPlugin = {   // filled bands drawn before the datasets + action-change markers (no annotation library)
  id: "bands",
  beforeDatasetsDraw(c, _a, opt) {
    const { ctx, chartArea: ar, scales: { x, y } } = c;
    if (!ar) return;
    ctx.save();
    for (const b of opt.bands || []) {
      const top = y.getPixelForValue(Math.min(b.to, y.max)), bot = y.getPixelForValue(Math.max(b.from, y.min));
      if (bot <= top) continue;
      ctx.fillStyle = alpha(css(b.color), 0.14);
      ctx.fillRect(ar.left, top, ar.right - ar.left, bot - top);
      if (b.hatch) {
        ctx.strokeStyle = alpha(css(b.color), 0.35); ctx.beginPath();
        for (let xx = ar.left - (bot - top); xx < ar.right; xx += 8) { ctx.moveTo(xx, bot); ctx.lineTo(xx + (bot - top), top); }
        ctx.save(); ctx.rect(ar.left, top, ar.right - ar.left, bot - top); ctx.clip(); ctx.stroke(); ctx.restore();
      }
    }
    for (const m of opt.markers || []) {
      const px = x.getPixelForValue(m.i);
      ctx.strokeStyle = m.color; ctx.lineWidth = 2; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(px, ar.top); ctx.lineTo(px, ar.bottom); ctx.stroke();
    }
    ctx.restore();
  },
};
function bandsFor(key) {
  const t = (META && META.thresholds) || {};
  if (key === "soil_moisture_pct") return [{ from: 0, to: t.moisture_low, color: "--act" },
    { from: t.moisture_low, to: t.moisture_high, color: "--ok" }, { from: t.moisture_high, to: 100, color: "--watch" }];
  if (key === "soil_ph") return [{ from: 0, to: t.ph_lime, color: "--act" }, { from: t.ph_lime, to: t.ph_watch_top, color: "--watch" },
    { from: t.ph_watch_top, to: t.ph_typical_top, color: "--ok" }, { from: t.ph_typical_top, to: t.ph_high, color: "--ok", hatch: true },
    { from: t.ph_high, to: 14, color: "--watch" }];
  if (key === "tds_ppm" && lastCal && lastCal.tds_baseline) {
    const b = lastCal.tds_baseline, m = lastCal.tds_margin ?? t.tds_default_margin;
    return [{ from: 0, to: b * (1 - m), color: "--watch" }, { from: b * (1 - m), to: b * (1 + m), color: "--ok" }, { from: b * (1 + m), to: 1e6, color: "--watch" }];
  }
  return [];
}
const SERIES = [["ch-moist", "soil_moisture_pct", "Soil moisture %", 0, 100], ["ch-ph", "soil_ph", "Soil pH", 3, 8],
  ["ch-tds", "tds_ppm", "TDS ppm", 0, null], ["ch-temp", "soil_temp_c", "Soil temp °C", null, null]];
async function renderChart(device) {
  const rows = await get(`/readings?device_id=${encodeURIComponent(device)}&limit=60`);
  $("soil-series-dev").textContent = `${device} · last ${rows.length} readings`;
  const labels = rows.map((r) => hhmmss(r.captured_at || r.received_at));
  const markers = [];
  rows.forEach((r, i) => { if (i > 0 && r.action !== rows[i - 1].action) markers.push({ i, color: ACTION_COLOR(r.action) }); });
  const ink = css("--ink-2");
  for (const [id, key, label, min, max] of SERIES) {
    const data = rows.map((r) => r[key]);
    const hollow = rows.map((r) => (r.buffered ? css("--surface-2") : ink));
    const last = data[data.length - 1];
    const opts = { bands: bandsFor(key), markers };
    const title = `${label}${last != null ? "  ·  now " + last : ""}`;
    if (!charts[id]) {
      charts[id] = new Chart($(id), {
        type: "line", plugins: [bandsPlugin],
        data: { labels, datasets: [{ label, data, borderColor: ink, borderWidth: 2.5, pointBackgroundColor: hollow, pointBorderColor: ink, pointRadius: 2.5, pointHoverRadius: 6, tension: 0.25, spanGaps: false }] },
        options: { animation: { duration: reduced ? 0 : 350 }, maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
          plugins: { legend: { display: false }, title: { display: true, text: title, padding: { top: 2, bottom: 12 } }, bands: opts   /* P10b-m-2: top y tick clear of the title */ },
          scales: { x: { ticks: { maxTicksLimit: 4, maxRotation: 0 }, grid: { display: false } }, y: { ticks: { maxTicksLimit: 4 }, ...(min != null ? { suggestedMin: min } : {}), ...(max != null ? { suggestedMax: max } : {}) } } },
      });
    } else {
      const c = charts[id];
      c.data.labels = labels; c.data.datasets[0].data = data; c.data.datasets[0].pointBackgroundColor = hollow;
      c.options.plugins.bands = opts; c.options.plugins.title.text = title; c.update();
    }
  }
}

// ---------- D3: timeline + decision flow
const LANES = [["soil_recommendation", "soil"], ["ripeness", "ripeness"], ["ganoderma_screening", "drone"], ["review", "review"], ["calibration", "other"]];
let evRows = [], selectedEv = null, flowSummary = null, seenEv = new Set(), firstTimeline = true;
const evStatus = (e) => {
  const o = e.record.output || {};
  if (e.kind === "soil_recommendation") return LED2S[o.led] || "watch";
  if (e.kind === "ripeness") return o.needs_review ? "watch" : "ok";
  if (e.kind === "ganoderma_screening") return o.ganoderma_suspects ? "act" : "ok";
  return "none";
};
const SCOL = { ok: "--ok", watch: "--watch", act: "--act", none: "--none" };
const evColor = (e) => (e.kind === "review" ? css("--sim") : css(SCOL[evStatus(e)]));
const evWhat = (e) => { const o = e.record.output || {}; return pretty(o.action || o.label || (e.kind === "ganoderma_screening" ? `${o.ganoderma_suspects ?? "?"} suspect(s)` : e.record.decision) || e.kind); };

async function renderTimeline(fetchRows = true) {
  if (fetchRows) evRows = (await get("/evidence?limit=200")).reverse();   // oldest → newest
  const box = $("timeline"); const W = Math.max(300, box.clientWidth - 16);
  if (!box.clientWidth && !fetchRows) return;
  const laneH = 18, left = 74, n = Math.max(evRows.length, 2), H = LANES.length * laneH + 10;
  const laneOf = (k) => { const i = LANES.findIndex(([kk]) => kk === k); return i < 0 ? LANES.length - 1 : i; };
  let svg = `<svg viewBox="0 0 ${W} ${H}" height="${H}">`;
  LANES.forEach(([, name], i) => { const y = i * laneH + 14; svg += `<line class="laneline" x1="${left - 6}" x2="${W}" y1="${y}" y2="${y}"/><text class="lane" x="0" y="${y + 4}">${name}</text>`; });
  evRows.forEach((e, i) => {
    const x = left + (i / (n - 1)) * (W - left - 10), y = laneOf(e.kind) * laneH + 14;
    const isNew = !firstTimeline && !seenEv.has(e.evidence_id);
    svg += `<circle class="dot${e.evidence_id === selectedEv ? " sel" : ""}${isNew ? " new" : ""}" data-ev="${e.evidence_id}" cx="${x.toFixed(1)}" cy="${y}" r="6" fill="${evColor(e)}" tabindex="0" role="button" aria-label="${e.evidence_id} ${esc(e.kind)} ${esc(evWhat(e))}"><title>${e.evidence_id} · ${esc(e.kind)} · ${esc(evWhat(e))} · ${hhmmss(e.created_at)}</title></circle>`;
  });
  box.innerHTML = svg + "</svg>";
  if (fetchRows) { evRows.forEach((e) => seenEv.add(e.evidence_id)); firstTimeline = false; }
  box.querySelectorAll(".dot").forEach((d) => {
    d.onclick = () => { $("flow-follow").checked = false; selectEv(d.dataset.ev); };
    d.onkeydown = (k) => { if (k.key === "Enter" || k.key === " ") { k.preventDefault(); d.onclick(); } };
  });
  if (fetchRows && ($("flow-follow").checked || !selectedEv)) {
    const newest = [...evRows].reverse().find((e) => e.kind !== "review" && e.kind !== "calibration");
    if (newest && newest.evidence_id !== selectedEv) selectEv(newest.evidence_id, true);
  }
  if (fetchRows) renderFeed();
}

const step = (title, body, cls = "") => `<div class="step ${cls}"><h4>${title}</h4>${body}</div>`;
const chipFor = (src) => (src || "").startsWith("llm:") ? `<span class="lab AI-PHRASED" title="${esc(src)}">AI-PHRASED</span>` : '<span class="lab TEMPLATE">TEMPLATE</span>';

async function selectEv(id, auto = false) {
  selectedEv = id;
  $("timeline").querySelectorAll(".dot").forEach((d) => d.classList.toggle("sel", d.dataset.ev === id));
  const e = await get(`/evidence/${id}`);
  flowSummary = await get(`/summary/${id}?llm=false`).catch(() => null);   // template at once
  drawFlow(e);
  if (auto) return;   // PASS_D70_P1 m-3: follow-newest shows the template; the LLM is called only on a click
  get(`/summary/${id}`).then((s) => { if (selectedEv === id && s.source !== "template") { flowSummary = s; drawFlow(e); } }).catch(() => {});
}

function drawFlow(e) {
  const r = e.record, o = r.output || {}, steps = [];
  if (e.kind === "soil_recommendation") {
    const inp = r.input || {};
    steps.push(step("Reading", `<b>${esc(e.device_id)}</b> · ${esc(e.block_id)}<br>moisture ${inp.soil_moisture_pct ?? "—"}% · pH ${inp.soil_ph ?? "—"}<br>TDS ${inp.tds_ppm ?? "—"} ppm · ${inp.soil_temp_c ?? "—"} °C<br><span class="muted">captured ${esc(hhmmss(r.captured_at || inp.captured_at))}${inp.buffered ? " · buffered" : ""}${inp.age_s ? ` · age ${inp.age_s}s` : ""}</span>`));
    steps.push(step("Rules fired", `<ul class="path">${(o.actions || []).map((a) => `<li><b>${esc(a.rule_id)}</b> ${esc(a.reason)}</li>`).join("")}</ul>`, o.led));
    const ml = o.ml;
    steps.push(step(`M6 tree ${lab("SIMULATED")}`, ml ? `<ul class="path inline">${(ml.path || []).map((p) => `<li title="${esc(p.feature)} ${p.value} ${p.went} ${p.threshold}">${esc(p.feature.replace("TDS vs baseline", "TDS/base"))} ${p.value ?? "—"} ${p.went} ${p.threshold}</li>`).join("") || "<li class='muted'>path not recorded (older record)</li>"}</ul>${ml.agrees_with_rules ? "✓ agrees with rules" : "<b>▲ DISAGREES</b> → review"}` : '<span class="muted">not run (missing input)</span>'));
    steps.push(step("Recommendation", `<div class="act">${esc(pretty(o.action))}</div>confidence ${Math.round((o.confidence || 0) * 100)}%${o.simulated ? " " + lab("SIMULATED") : ""}<br><span class="muted">${esc(o.counterfactual || "")}</span>`, o.led));
  } else if (e.kind === "ripeness") {
    steps.push(step("Image", r.image ? `<img src="${esc(A.asset(r.image))}" alt="bunch photo">` : "—"));
    steps.push(step(`M1 grade ${M1_STATUS ? lab(M1_STATUS) : ""}`, `<div class="act">${esc(o.label)}</div>${Math.round((o.confidence || 0) * 100)}% · ${esc(o.model_version || "")}${o.needs_review ? '<br><span class="flag">⚑ needs a grader</span>' : ""}${o.heatmap_url ? `<br><a href="${esc(A.asset(o.heatmap_url))}" target="_blank">heat-map ↗</a>` : ""}`, o.needs_review ? "amber" : "green"));
    steps.push(step(`M2 advice ${lab("RULE-BASED")}`, esc(o.harvest_advice || "")));
  } else if (e.kind === "ganoderma_screening") {
    steps.push(step("Drone tile", r.image ? `<img src="${esc(A.asset(r.image))}" alt="drone tile">` : "—"));
    steps.push(step(`M4 count · M3 screen ${lab("ILLUSTRATIVE")}`, `<div class="act">${o.palm_count ?? "—"} palms</div><span class="act-txt">▲ ${o.ganoderma_suspects ?? "—"} Ganoderma suspect${o.ganoderma_suspects === 1 ? "" : "s"}</span><br><span class="muted">${esc(o.model_version || "")} · illustrative tile</span>`, o.ganoderma_suspects ? "red" : "green"));
  } else {
    steps.push(step(esc(e.kind), `<div class="act">${esc(o.action || o.label || "")}</div>${esc(o.reason || "")}`));
  }
  const sm = flowSummary;
  $("sel-brief").textContent = sm ? `${e.evidence_id}: ${sm.text}` : "Summary unavailable.";
  $("sel-brief").classList.toggle("muted", !sm);
  $("sel-chip").innerHTML = sm ? chipFor(sm.source) : "";
  steps.push(step(`Summary ${sm ? chipFor(sm.source) : ""}`, sm ? esc(sm.text) : '<span class="muted">unavailable</span>'));
  const rv = (e.reviews || []).map((x) => x.record);
  const opts = e.kind === "ripeness" ? ["unripe", "underripe", "ripe", "overripe"] : e.kind === "ganoderma_screening" ? ["confirm_suspect", "dismiss"]
    : ["ok", "irrigate", "drain", "lime", "fertilise", "skip_fertiliser", "watch"];
  steps.push(step("Human review", (rv.length ? rv.map((x) => `✓ ${esc(x.decision)} by ${esc(x.by)}${x.override_action ? " → " + esc(x.override_action) : ""}`).join("<br>") : '<span class="muted">not reviewed</span>') +
    `<div class="row live-only" style="margin:.35rem 0 0;gap:.3rem"><button class="btn" data-fr="approve">Approve</button><select id="fr-act" aria-label="Override to">${opts.map((a) => `<option>${a}</option>`).join("")}</select><button class="btn ghost" data-fr="override">Override</button></div>`));
  steps.push(step("Evidence", `<span class="hash">${e.prev_hash.slice(0, 12)}…</span><br><span class="muted">↓ SHA-256</span><br><span class="hash"><b>${e.hash.slice(0, 12)}…</b></span><br><span class="muted">${esc(e.evidence_id)} · ${(e.mspo || []).map((m) => esc(pretty(m))).join(", ")}</span>`));
  $("flow").innerHTML = steps.join("");
  $("flow").querySelectorAll("[data-fr]").forEach((b) => (b.onclick = async () => {
    const body = { decision: b.dataset.fr, by: "agronomist", note: "" };
    if (body.decision === "override") body.override_action = $("fr-act").value;
    if (flowSummary) { body.summary_source = flowSummary.source; body.summary_sha256 = flowSummary.summary_sha256; }
    b.classList.add("busy");
    try { const r = await post(`/evidence/${e.evidence_id}/review`, body); toast(`${body.decision} logged as ${r.evidence_id}`, "ok"); selectEv(e.evidence_id); renderTimeline().catch(() => {}); }
    catch (err) { b.classList.remove("busy"); toast("Review failed: " + err.message, "bad"); }
  }));
}

// D9 companion: latest-decisions feed (click → decision flow)
function renderFeed() {
  const rows = [...evRows].reverse().filter((e) => e.kind !== "review" && e.kind !== "calibration" && (!selBlock || e.block_id === selBlock)).slice(0, 6);
  const shown = new Set([...$("feed").querySelectorAll("[data-ev]")].map((b) => b.dataset.ev));
  $("feed").innerHTML = rows.map((e) => { const s = evStatus(e);
    return `<li class="${shown.size && !shown.has(e.evidence_id) ? "new" : ""}"><button data-ev="${e.evidence_id}"><span class="gl" style="background:var(${SCOL[s]})">${GLYPH[s]}</span><span><b>${esc(e.block_id || "—")}</b> · ${esc(evWhat(e))} <span class="muted">${esc(e.kind.split("_")[0])}</span></span><span class="t">${hhmmss(e.created_at)}</span></button></li>`; }).join("") ||
    '<li class="muted">No decisions yet.</li>';
  $("feed").querySelectorAll("[data-ev]").forEach((b) => (b.onclick = () => { $("flow-follow").checked = false; location.hash = "flow-card"; selectEv(b.dataset.ev); }));
}

// ---------- D0 + D8: model chips and cards (labels only; no metric numbers by default, D51/S-27)
let M1_STATUS = null;
async function renderModels() {
  const m = await get("/models");
  $("models").innerHTML = m.models.map((c) => `<div class="mcard" id="mcard-${esc(c.id)}"><h3>${esc(c.id)} · ${esc(c.name)} ${lab(c.status)}</h3>
    <div>${esc(c.purpose)}</div><div><b>Input:</b> ${esc(c.input)}<br><b>Method:</b> ${esc(c.method)}${c.data ? `<br><b>Data:</b> ${esc(c.data)}` : ""}
    <br><b>Version:</b> ${esc(c.version || "—")} · <b>last used:</b> ${esc((c.last_used || "—").replace("T", " ").slice(0, 19))}</div>
    ${c.metrics ? `<details><summary>Internal test result (n = ${esc(c.metrics.n)})</summary>${esc(JSON.stringify(c.metrics.values))}<br><i>${esc(c.metrics.note)}</i></details>` : ""}
    <div class="cav">${esc(c.caveat)}</div></div>`).join("");
  $("model-chips").innerHTML = '<span class="lead">Models</span>' + m.models.map((c) => `<span class="mchip" data-m="${esc(c.id)}" title="${esc(c.name)}: ${esc(c.status)} (click for the model card)">${esc(c.id)} ${lab(c.status)}</span>`).join("");
  $("model-chips").querySelectorAll(".mchip").forEach((ch) => (ch.onclick = () => {
    location.hash = "mcard-" + ch.dataset.m; const el = $("mcard-" + ch.dataset.m); el.classList.remove("hl"); void el.offsetWidth; el.classList.add("hl");
  }));
  const nl = m.nlp;
  $("nlp-chip").textContent = !nl.enabled ? "summaries: TEMPLATE" : nl.state === "credits" ? "summaries: TEMPLATE (LLM credits)" : "summaries: AI-PHRASED";
  $("nlp-chip").title = nl.enabled ? `Plain-language summaries · model ${nl.model}` : "Plain-language summaries (templates)";
  $("nlp-chip").className = "pill" + (nl.enabled ? " ai" : "");
  M1_STATUS = (m.models.find((c) => c.id === "M1") || {}).status;
  $("cam-lab").innerHTML = M1_STATUS ? lab(M1_STATUS) : "";
}

// ---------- D7: chain chips, coverage, verify
let chainState = null;
async function renderCoverage() {   // S-32: server caches verify by chain head (≤ 30 s)
  const c = await get("/compliance/coverage" + (selBlock ? `?block_id=${encodeURIComponent(selBlock)}` : ""));
  chainState = c.chain; chainCheckedAt = lastServerTime;
  $("chain-chip").textContent = chainState.ok ? `chain: ${chainState.checked} intact` : `chain BROKEN at ${chainState.first_bad}`;
  $("chain-chip").className = "pill " + (chainState.ok ? "ok" : "bad");
  $("nav-chain-dot").classList.toggle("hidden", !!chainState.ok);
  $("mspo-scope").textContent = selBlock ? `block ${selBlock}` : "whole estate";
  const max = Math.max(1, ...c.criteria.map((k) => k.records));
  $("mspo").innerHTML = c.criteria.map((k) => `<div class="c ${k.status === "evidenced" ? "" : "gap"}">
    <b>${esc(k.title)}</b> <span class="${k.status === "evidenced" ? "ok-txt" : "act-txt"}">${k.status === "evidenced" ? `✔ ${k.records} record${k.records === 1 ? "" : "s"}` : "✘ missing evidence"}</span>
    <div class="track"><div class="fill" style="width:${k.status === "evidenced" ? Math.max(4, (k.records / max) * 100) : 0}%"></div></div>
    <span class="note">${esc(k.ref)}</span></div>`).join("");
  renderChain();
  if (mapLayer === "mspo") renderMap();
}
function renderChain() {
  const last = evRows.slice(-12);
  const bad = chainState && !chainState.ok ? chainState.first_bad : null;
  let broken = false;
  $("chain").innerHTML = last.map((e, i) => {
    if (bad && e.evidence_id === bad) broken = true;
    const cls = broken ? "bad" : chainState ? "ok" : "";
    return (i ? '<span class="link-arrow">→</span>' : "") +
      `<div class="link ${cls}" title="prev ${esc(e.prev_hash)}">${esc(e.evidence_id)}<b>${esc(e.hash.slice(0, 8))}</b>${broken ? "✘ " : "✓ "}${esc(e.kind.split("_")[0])}</div>`;
  }).join("") || '<span class="muted">No records yet.</span>';
  $("chain").scrollLeft = $("chain").scrollWidth;
}
$("verify").onclick = async () => {
  const b = $("verify"); b.classList.add("busy");
  try {
    const v = await get("/evidence/verify");
    chainState = { ok: v.ok, checked: v.checked, first_bad: v.first_bad };
    $("verify-msg").innerHTML = `<span class="${v.ok ? "verify-ok" : "verify-bad"}">${v.ok ? "✔" : "✘"} ${esc(v.message)}</span>`;
    renderChain();
  } catch (e) { $("verify-msg").innerHTML = `<span class="err">Verify failed: ${esc(e.message)}</span>`; }
  b.classList.remove("busy");
};
async function renderEvidence() {
  const q = new URLSearchParams({ limit: 40, non_ok: $("ev-nonok").checked });
  if ($("ev-kind").value) q.set("kind", $("ev-kind").value);
  if (selBlock) q.set("block_id", selBlock);
  const rows = await get(`/evidence?${q}`);
  $("ev-tbl").querySelector("tbody").innerHTML = rows.map((e) => {
    const o = e.record.output || {};
    const d = o.action || o.label || e.record.decision || "";
    const why = o.reason || o.explanation || "";
    const s = evStatus(e);
    return `<tr><td class="mono"><a href="${esc(A.link(`${API}/evidence/${e.evidence_id}`))}" target="_blank">${e.evidence_id}</a></td><td>${e.created_at.slice(5, 19).replace("T", " ")}</td>
      <td class="mspo">${esc(e.kind.replace(/_/g, " "))}</td><td>${esc(e.block_id ?? "—")}</td><td class="wrap"><b style="color:var(${SCOL[s]})">${GLYPH[s]}</b> <b>${esc(pretty(d))}</b> ${o.simulated ? lab("SIMULATED") : ""} <span class="muted">${esc(why)}</span></td>
      <td class="mspo">${esc(e.mspo.join(", ").replace(/_/g, " "))}</td><td class="mono">${e.hash.slice(0, 10)}</td></tr>`;
  }).join("") || '<tr><td colspan="7" class="muted">No records for this filter.</td></tr>';
}
$("ev-nonok").onchange = () => renderEvidence().catch(() => {});
$("ev-kind").onchange = () => renderEvidence().catch(() => {});

// ---------- D4: ripeness image + CAM overlay (opacity slider) + capture strip
const camImg = { base: null, over: null };
function drawCam() {
  const cv = $("cam-canvas"), ctx = cv.getContext("2d");
  const op = +$("cam-opacity").value / 100;
  $("cam-op-v").textContent = Math.round(op * 100) + "%";
  if (!camImg.base) return;
  const b = camImg.base;
  if (camImg.over) {   // heat-map PNG = [crop | crop blended with CAM]; crossfade the two halves
    const w = b.naturalWidth / 2, h = b.naturalHeight;
    cv.width = w; cv.height = h;
    ctx.globalAlpha = 1; ctx.drawImage(b, 0, 0, w, h, 0, 0, w, h);
    ctx.globalAlpha = op; ctx.drawImage(b, w, 0, w, h, 0, 0, w, h); ctx.globalAlpha = 1;
  } else { cv.width = b.naturalWidth; cv.height = b.naturalHeight; ctx.drawImage(b, 0, 0); }
}
$("cam-opacity").oninput = drawCam;
function renderRipeness(r) {
  if (!r || r.evidence_id === lastRipenessEv) return;
  if (lastRipenessEv) { $("cam-msg").textContent = "New result received."; toast(`New bunch grade: ${r.label}`, "ok"); }
  lastRipenessEv = r.evidence_id;
  $("cam-empty").classList.add("hidden");
  const im = new Image();
  im.onload = () => { camImg.base = im; camImg.over = !!r.heatmap_url; drawCam(); };
  im.src = A.asset(r.heatmap_url || r.image_url) + "?v=" + r.evidence_id;
  $("cam-res").innerHTML = `${esc(r.label)} <span class="conf">confidence ${(r.confidence * 100).toFixed(0)}%${r.needs_review ? ' · <span class="flag">⚑ needs a grader</span>' : ""}</span>`;
  const ORDER = ["unripe", "underripe", "ripe", "overripe"];
  const rank = (k) => { const i = ORDER.indexOf(k); return i < 0 ? 99 : i; };
  const top = Object.entries(r.probs).sort((a, b) => b[1] - a[1])[0][0];
  $("cam-probs").innerHTML = Object.entries(r.probs).sort(([a], [b]) => rank(a) - rank(b)).map(([k, v]) =>
    `<div class="bar ${k === top ? "best" : ""}"><span>${esc(k)}</span><div class="track"><div class="fill" style="width:0%" data-w="${(v * 100).toFixed(0)}"></div></div><span>${(v * 100).toFixed(0)}%</span></div>`).join("");
  requestAnimationFrame(() => $("cam-probs").querySelectorAll(".fill").forEach((f) => (f.style.width = f.dataset.w + "%")));
  $("cam-exp").textContent = r.explanation;
  $("cam-adv").innerHTML = `${lab("RULE-BASED")} M2 harvest advice: ${esc(r.harvest_advice)}`; $("cam-adv").classList.remove("hidden");
  $("cam-model").textContent = `${r.model_version} · ${r.evidence_id} · ${hhmmss(r.created_at)} UTC`;
  renderStrip().catch(() => {});
}
async function renderStrip() {
  const rows = await get("/evidence?kind=ripeness&limit=8");
  $("cam-strip").innerHTML = rows.map((e) => {
    const o = e.record.output || {};
    return `<figure class="${o.needs_review ? "rev" : ""}"><img src="${esc(A.asset(e.record.image || ""))}" alt="" loading="lazy"><figcaption>${esc(o.label)} ${Math.round((o.confidence || 0) * 100)}%${o.needs_review ? " ⚑" : ""}<br>${esc(e.created_at.slice(11, 16))}</figcaption></figure>`;
  }).join("") || '<span class="muted">No captures yet.</span>';
}
$("capture").onclick = async () => {
  const b = $("capture"); b.classList.add("busy");
  try { await post("/devices/cam-01/commands", { cmd: "capture" }); $("cam-msg").textContent = "Capture requested, waiting for the camera…"; }
  catch (e) { $("cam-msg").textContent = "Failed: " + e.message; }
  setTimeout(() => b.classList.remove("busy"), 1500);
};

// ---------- recommendation reviews
document.querySelectorAll("[data-review]").forEach((b) => (b.onclick = async () => {
  if (!currentEv) return;
  const decision = b.dataset.review;
  const body = { decision, by: "agronomist", note: decision === "override" ? "field judgement" : "checked" };
  if (decision === "override") body.override_action = $("ovr-act").value;
  b.classList.add("busy");
  try { const r = await post(`/evidence/${currentEv}/review`, body); $("rec-review").textContent = `${decision} logged as ${r.evidence_id}`; toast(`${decision} logged as ${r.evidence_id}`, "ok"); }
  catch (e) { $("rec-review").textContent = "Failed: " + e.message; }
  b.classList.remove("busy");
}));

// ---------- calibration (setup)
async function loadCal() {
  const dev = $("cal-dev").value;
  if (!dev) return;
  const c = await get(`/devices/${dev}/calibration`).catch(() => null);
  if (c) {
    $("cal-base").value = c.tds_baseline_ppm ?? "";
    $("cal-margin").value = c.tds_margin;
    $("cal-msg").textContent = c.tds_baseline_ppm ? `Baseline ${c.tds_baseline_ppm} ppm ±${Math.round(c.tds_margin * 100)}% (set ${c.updated_at})` : "Not calibrated: TDS rules skipped.";
  }
}
$("cal-dev").onchange = loadCal;
$("cal-save").onclick = async () => {
  try { await post(`/devices/${$("cal-dev").value}/calibration`, { tds_baseline_ppm: +$("cal-base").value, tds_margin: +$("cal-margin").value }); loadCal(); }
  catch (e) { $("cal-msg").textContent = "Failed: " + e.message; }
};
$("cal-latest").onclick = async () => {
  try { await post(`/devices/${$("cal-dev").value}/calibration`, { use_latest: true, tds_margin: +$("cal-margin").value }); loadCal(); }
  catch (e) { $("cal-msg").textContent = "Failed: " + e.message; }
};

// ---------- D6: crew stacked bars
let crewChart = null;
const riskPlugin = {   // writes "⚠ N" at the end of each bar (bunches at risk, a different unit from the bars)
  id: "risk",
  afterDatasetsDraw(c) {
    const meta = c.getDatasetMeta(1), risk = c.data.risk || [];
    const { ctx } = c; ctx.save(); ctx.font = `800 ${Chart.defaults.font.size}px ${Chart.defaults.font.family}`; ctx.fillStyle = css("--act"); ctx.textBaseline = "middle";
    meta.data.forEach((bar, i) => { if (risk[i]) ctx.fillText(`⚠ ${risk[i]}`, bar.x + 6, bar.y); });
    ctx.restore();
  },
};
async function renderHarvest() {
  plan = await get(`/harvest/plan?crew=${+$("crew").value || 30}`);
  if (!plan.available) return;
  countTo($("hv-risk"), plan.bunches_at_risk_total);
  $("hv-risk").className = plan.bunches_at_risk_total ? "act-txt" : "ok-txt";
  countTo($("hv-spare"), plan.unassigned_harvesters);
  const bl = [...plan.blocks].sort((a, b) => a.block_id.localeCompare(b.block_id));
  const labels = bl.map((b) => b.block_id + (b.block_id === selBlock ? " ◀" : ""));
  const assigned = bl.map((b) => b.assigned_harvesters), need = bl.map((b) => Math.max(0, b.harvester_days_needed - b.assigned_harvesters));
  const risk = bl.map((b) => b.bunches_at_risk);
  const dim = (c, i) => (selBlock && bl[i].block_id !== selBlock ? alpha(c, 0.35) : c);
  const okc = css("--ok"), actc = css("--act");
  if (!crewChart) {
    crewChart = new Chart($("ch-crew"), { type: "bar", plugins: [riskPlugin],
      data: { labels, risk, datasets: [
        { label: "assigned", data: assigned, backgroundColor: assigned.map((_, i) => dim(okc, i)), barPercentage: .72 },
        { label: "still needed", data: need, backgroundColor: need.map((_, i) => dim(actc, i)), barPercentage: .72 }] },
      options: { indexAxis: "y", animation: { duration: reduced ? 0 : 450 }, maintainAspectRatio: false, layout: { padding: { right: 64 } },
        scales: { x: { stacked: true, title: { display: true, text: "harvester-days" }, ticks: { precision: 0 } }, y: { stacked: true, grid: { display: false } } },
        plugins: { legend: { position: "bottom", labels: { usePointStyle: true, pointStyle: "rectRounded" } } },
        onClick: (_e, els) => { if (els.length) selectBlock(bl[els[0].index].block_id === selBlock ? null : bl[els[0].index].block_id); } } });
  } else {
    Object.assign(crewChart.data, { labels, risk });
    crewChart.data.datasets[0].data = assigned; crewChart.data.datasets[0].backgroundColor = assigned.map((_, i) => dim(okc, i));
    crewChart.data.datasets[1].data = need; crewChart.data.datasets[1].backgroundColor = need.map((_, i) => dim(actc, i));
    crewChart.update();
  }
  renderMap();   // every layer uses the plan (tile hints, tooltip)
}
let crewT = null;
$("crew").oninput = () => { $("crew-v").textContent = $("crew").value; clearTimeout(crewT); crewT = setTimeout(() => renderHarvest().catch(() => {}), 250); };

// ---------- D1: estate block map (HTML grid, hover card, keyboard, live pulse)
let mapLayer = "soil", mspoByBlock = null, pulseBlock = null;
const DEFAULT_IDS = ["DEMO-A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3"];
const BLOCK_POS = (id) => { const t = id.slice(-2); return { col: +t[1] - 1, row: t.charCodeAt(0) - 65 }; };
function blockInfo(id) {
  const pb = plan && plan.available ? plan.blocks.find((b) => b.block_id === id) : null;
  const sat = satData && satData.blocks ? satData.blocks.find((b) => b.block_id === id) : null;
  const soil = latestSoil.find((s) => s.block_id === id);
  return { pb, z: sat ? sat.ndvi_z_latest : pb ? pb.ndvi_z : null, soil };
}
function droneFor(id) {
  if (!cascadeData || !cascadeData.available) return null;
  const s2 = cascadeData.stage2_drone, live = s2.latest_live;
  if (live && id === "DEMO-A1") return { n: live.ganoderma_suspects, src: "live" };
  if (s2.source && s2.block === id) return { n: (cascadeData.stage3_ground.ranked || []).length, src: "file" };
  return null;
}
const zThreshold = () => (cascadeData && cascadeData.stage1_satellite ? cascadeData.stage1_satellite.threshold_z : -1.5);
function cellFor(id) {   // → { s: ok|watch|act|none, big, small }
  const info = blockInfo(id);
  if (mapLayer === "soil") {
    if (info.soil) { const a = pretty(info.soil.recommendation.action); return { s: LED2S[info.soil.recommendation.led] || "watch", big: a.charAt(0).toUpperCase() + a.slice(1), small: isLive ? "live sensor" : "sensor · last data", live: isLive }; }
    return { s: "none", big: "—", small: "no sensor", hint: true };
  }
  if (mapLayer === "ndvi") {
    const z = info.z, th = zThreshold();
    if (z == null) return { s: "none", big: "—", small: "no NDVI" };
    return { s: z <= th ? "act" : z <= th / 2 ? "watch" : "ok", big: `z ${z}`, small: z <= th ? "anomaly → drone" : "NDVI" };
  }
  if (mapLayer === "ripe") {
    const pb = info.pb; if (!pb) return { s: "none", big: "—", small: "no plan" };
    return { s: pb.status === "covered" ? "ok" : pb.status === "partial" ? "watch" : "act", big: `${pb.ripe_bunches_est}`, small: `crew ${pb.assigned_harvesters}/${pb.harvester_days_needed} · ${pb.status}` };
  }
  if (mapLayer === "drone") {
    const d = droneFor(id); if (!d) return { s: "none", big: "—", small: "no survey" };
    return { s: d.n ? "act" : "ok", big: `${d.n ?? "—"}`, small: d.src === "live" ? "suspects (live run)" : "to ground-check" };
  }
  const m = mspoByBlock && mspoByBlock[id];
  if (!m) return { s: "none", big: "…", small: "loading" };
  return { s: m.ok === m.total ? "ok" : m.ok ? "watch" : "act", big: `${m.ok}/${m.total}`, small: "criteria evidenced" };
}
const LEGENDS = {
  soil: () => `<span><i style="background:var(--ok)">✓</i>ok</span><span><i style="background:var(--watch)">◆</i>watch</span><span><i style="background:var(--act)">▲</i>act now</span><span><i style="background:transparent;border:1px dashed var(--line-strong);color:var(--muted)">–</i>no sensor</span>`,
  ndvi: () => `<span><i style="background:var(--act)">▲</i>z ≤ ${zThreshold()} anomaly</span><span><i style="background:var(--watch)">◆</i>watch</span><span><i style="background:var(--ok)">✓</i>normal</span>`,
  ripe: () => `<span><i style="background:var(--ok)">✓</i>covered</span><span><i style="background:var(--watch)">◆</i>partial</span><span><i style="background:var(--act)">▲</i>deferred</span><span>big number = ripe bunches</span>`,
  drone: () => `<span><i style="background:var(--act)">▲</i>Ganoderma suspects</span><span><i style="background:var(--ok)">✓</i>none</span><span>D4 tiles are illustrative (shown against DEMO-A1)</span>`,
  mspo: () => `<span><i style="background:var(--ok)">✓</i>all criteria evidenced</span><span><i style="background:var(--watch)">◆</i>some</span><span><i style="background:var(--act)">▲</i>none</span>`,
};
const LAYER_LAB = {   // provenance of the active layer, always next to the map title
  soil: () => isLive ? `${lab("LIVE")} <span class="muted">sensor on DEMO-A1 only</span>`   // P10b-m-1: LIVE only when live
    : `${lab("STALE")} <span class="muted">${lastServerTime ? `last data ${esc(hhmmss(lastServerTime))} UTC` : "no reading received yet"} · sensor on DEMO-A1 only</span>`,
  ndvi: () => (satData && satData.blocks && !satData.simulated ? lab("REAL DATA") + ' <span class="sub">Sentinel-2</span>' : lab("SIMULATED") + ' <span class="sub">until the EE export exists</span>'),
  ripe: () => lab("SIMULATED"),
  drone: () => `${lab("REAL DATA")} ${lab("ILLUSTRATIVE")}`,
  mspo: () => lab("KNOWLEDGE-BASED"),
};
function renderMap() {
  const ids = plan && plan.available ? plan.blocks.map((b) => b.block_id) : DEFAULT_IDS;
  const cells = Array(9).fill(null);
  for (const id of ids) { const { col, row } = BLOCK_POS(id); if (col >= 0 && col < 3 && row >= 0 && row < 3) cells[row * 3 + col] = id; }
  const focused = document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.b : null;
  $("map").innerHTML = cells.map((id, i) => {
    if (!id) return `<div></div>`;
    const c = cellFor(id);
    const word = { ok: "ok", watch: "watch", act: "act now", none: "no data" }[c.s];
    return `<button class="blk s-${c.s}${id === selBlock ? " sel" : ""}${id === pulseBlock ? " pulse" : ""}${c.live ? " live" : ""}" data-b="${esc(id)}" data-i="${i}" role="gridcell"
      aria-pressed="${id === selBlock}" aria-label="Block ${esc(id)}: ${esc(c.big)} ${esc(c.small)} (${word})">
      <span class="id"><span>${esc(id)}</span><span class="gl" aria-hidden="true">${GLYPH[c.s]}</span></span>
      <span class="big${c.big.length > 8 ? " long" : ""}">${esc(c.big)}</span>${c.hint ? hintFor(id) : ""}<span class="small">${esc(c.small)}</span></button>`;
  }).join("");
  $("map-legend").innerHTML = LEGENDS[mapLayer]();
  $("layer-lab").innerHTML = LAYER_LAB[mapLayer]();
  $("map").querySelectorAll(".blk").forEach((r) => {
    r.onclick = () => selectBlock(r.dataset.b === selBlock ? null : r.dataset.b);
    r.onmouseenter = r.onfocus = () => showTip(r);
    r.onmouseleave = r.onblur = hideTip;
    r.onkeydown = (k) => {
      const d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -3, ArrowDown: 3 }[k.key]; if (d == null) return;
      k.preventDefault(); const nx = $("map").querySelector(`[data-i="${+r.dataset.i + d}"]`); if (nx) nx.focus();
    };
  });
  if (focused) { const f = $("map").querySelector(`[data-b="${focused}"]`); if (f) f.focus({ preventScroll: true }); }
  pulseBlock = null;
}
function hintFor(id) {   // soil layer, blocks without a sensor: the other layers at a glance (word + glyph, not colour only)
  const info = blockInfo(id), th = zThreshold(), out = [];
  if (info.z != null && info.z <= th) out.push(`<span style="--hc:var(--act)">▲ NDVI</span>`);
  if (info.pb && info.pb.status !== "covered") out.push(`<span style="--hc:var(${info.pb.status === "partial" ? "--watch" : "--act"})">${info.pb.status === "partial" ? "◆" : "▲"} crew ${esc(info.pb.status)}</span>`);
  const d = droneFor(id); if (d && d.n) out.push(`<span style="--hc:var(--act)">▲ drone</span>`);
  return out.length ? `<span class="hint">${out.join("")}</span>` : "";
}
function showTip(el) {
  const id = el.dataset.b, info = blockInfo(id), pb = info.pb, d = droneFor(id), m = mspoByBlock && mspoByBlock[id];
  const th = zThreshold();
  const rows = [
    ["Soil", info.soil ? `${pretty(info.soil.recommendation.action)} (live)` : "no sensor"],
    ["NDVI z", info.z == null ? "—" : `${info.z}${info.z <= th ? " ▲ flagged" : ""}`],
    ...(pb ? [["Ripe bunches", `${pb.ripe_bunches_est} · ${Math.round(pb.overripe_share * 100)}% over-ripe risk`], ["Crew", `${pb.assigned_harvesters}/${pb.harvester_days_needed} · ${pb.status}`],
      ["At risk", `${pb.bunches_at_risk} bunches`], ["Block", `${pb.area_ha} ha · ${pb.palms} palms · planted ${pb.planted}`]] : []),
    ["Drone", d ? `${d.n} suspect(s) · ${d.src === "live" ? "live run" : "file"}` : "no survey"],
    ...(m ? [["MSPO", `${m.ok}/${m.total} criteria`]] : []),
  ];
  const tip = $("map-tip");
  tip.innerHTML = `<h4><span>Block ${esc(id)}</span>${lab("SIMULATED estate")}</h4><dl>${rows.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join("")}</dl>
    <div class="note">${id === selBlock ? "Click to clear the filter" : "Click to filter panels by this block"}</div>`;
  const card = $("map-card").getBoundingClientRect(), r = el.getBoundingClientRect();
  let x = r.right - card.left + 8, y = r.top - card.top;
  if (x + 300 > card.width) x = Math.max(8, r.left - card.left - tip.offsetWidth - 8);
  tip.style.left = x + "px"; tip.style.top = Math.min(y, card.height - tip.offsetHeight - 8) + "px";
  tip.classList.add("on");
}
function hideTip() { $("map-tip").classList.remove("on"); }
function selectBlock(id) {
  selBlock = id;
  $("map-filter").innerHTML = id ? `Filtering by <span class="tag">${esc(id)} <button aria-label="Clear block filter" id="clear-blk">✕</button></span> evidence, crew, MSPO and ground-check panels follow.`
    : "Click a block to filter evidence, crew and ground-check panels.";
  if (id) $("clear-blk").onclick = () => selectBlock(null);
  renderMap(); renderFeed(); renderEvidence().catch(() => {}); renderCoverage().catch(() => {}); renderHarvest().catch(() => {}); renderGround();
}
async function loadMspoByBlock() {   // user action only (one coverage call per block)
  const ids = plan && plan.available ? plan.blocks.map((b) => b.block_id) : [];
  const out = {};
  for (const id of ids) {
    const c = await get(`/compliance/coverage?block_id=${encodeURIComponent(id)}`).catch(() => null);
    if (c) out[id] = { ok: c.criteria.filter((k) => k.status === "evidenced").length, total: c.criteria.length };
  }
  mspoByBlock = out; if (mapLayer === "mspo") renderMap();
}
document.querySelectorAll("#layers button").forEach((b) => (b.onclick = () => {
  mapLayer = b.dataset.layer;
  document.querySelectorAll("#layers button").forEach((x) => { x.classList.toggle("on", x === b); x.setAttribute("aria-selected", x === b); });
  if (mapLayer === "mspo") loadMspoByBlock();
  renderMap();
}));

// ---------- D5: cascade
let zChart = null, ndviChart = null, droneRes = null, droneImg = null;
const cutPlugin = {   // horizontal dashed line at the z threshold
  id: "cut",
  afterDatasetsDraw(c, _a, opt) {
    if (opt.y == null) return;
    const { ctx, chartArea: ar, scales: { y } } = c, py = y.getPixelForValue(opt.y);
    ctx.save(); ctx.strokeStyle = css("--act"); ctx.lineWidth = 2; ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(ar.left, py); ctx.lineTo(ar.right, py); ctx.stroke();
    ctx.font = `800 ${Chart.defaults.font.size}px ${Chart.defaults.font.family}`; const lbl = `cut z = ${opt.y}`, lw = ctx.measureText(lbl).width;
    ctx.fillStyle = css("--surface-2"); ctx.fillRect(ar.right - lw - 10, py + 3, lw + 8, Chart.defaults.font.size + 6);
    ctx.fillStyle = css("--act"); ctx.textBaseline = "top"; ctx.fillText(lbl, ar.right - lw - 6, py + 5); ctx.restore();
  },
};
async function renderCascade() {
  cascadeData = await get("/screening");
  if (!cascadeData.available) return;
  satData = await get("/satellite").catch(() => null);
  const s1 = cascadeData.stage1_satellite;
  const real = satData && satData.blocks && !satData.simulated;
  $("sat-lab").innerHTML = lab(real ? "REAL DATA" : "SIMULATED");
  $("sat-src").textContent = `${s1.flagged.length} of ${s1.blocks_total} blocks below z ${s1.threshold_z} → drone survey · ${s1.source}${satData && satData.attribution ? " · " + satData.attribution : ""}`;
  if (real && satData.image) { $("sat-img").src = A.asset(satData.image); $("sat-img").classList.remove("hidden"); }
  const blocks = real ? satData.blocks.map((b) => ({ id: b.block_id, z: b.ndvi_z_latest }))
    : (plan && plan.available ? [...plan.blocks].sort((a, b) => a.block_id.localeCompare(b.block_id)).map((b) => ({ id: b.block_id, z: b.ndvi_z })) : []);
  const zcol = blocks.map((b) => (b.z <= s1.threshold_z ? css("--act") : alpha(css("--ink-2"), 0.55)));
  const zd = { labels: blocks.map((b) => b.id), datasets: [{ label: "NDVI z-score", data: blocks.map((b) => b.z), backgroundColor: zcol }] };
  if (!zChart) zChart = new Chart($("ch-z"), { type: "bar", data: zd, plugins: [cutPlugin],
    options: { animation: { duration: reduced ? 0 : 400 }, maintainAspectRatio: false,
      plugins: { legend: { display: false }, title: { display: true, text: "Block NDVI z-score (lower = less green than its own history)" }, cut: { y: s1.threshold_z },
        tooltip: { callbacks: { label: (c) => `z ${c.raw}${c.raw <= s1.threshold_z ? " · flagged for drone survey" : ""}` } } },
      scales: { y: { suggestedMin: -2.5, suggestedMax: 1 }, x: { grid: { display: false }, ticks: { autoSkip: false, maxRotation: 0, font: { size: Chart.defaults.font.size - 2 } } } },
      onClick: (_e, els) => { if (els.length) selectBlock(blocks[els[0].index].id); } } });
  else { zChart.data = zd; zChart.update(); }
  const months = (satData && satData.months) || [];
  if (months.length && !ndviChart) {
    const ctx = $("ndvi-chart").getContext("2d"), g = ctx.createLinearGradient(0, 0, 0, 120);
    g.addColorStop(0, alpha(css("--brand"), 0.35)); g.addColorStop(1, alpha(css("--brand"), 0));
    ndviChart = new Chart($("ndvi-chart"), { type: "line",
      data: { labels: months, datasets: [{ label: "Estate median NDVI", data: satData.estate_ndvi || [], borderColor: css("--brand"), backgroundColor: g, fill: true, borderWidth: 2, pointRadius: 0, pointHoverRadius: 5, tension: 0.3 }] },
      options: { animation: false, maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
        plugins: { legend: { display: false }, title: { display: true, text: "Estate median NDVI (monthly)" } },
        scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 4, maxRotation: 0 } }, y: { ticks: { maxTicksLimit: 3 } } } } });
  }
  $("ndvi-chart").parentElement.classList.toggle("hidden", !months.length);
  $("ndvi-none").classList.toggle("hidden", !!months.length);
  renderGround();
  renderMap();
}
function renderGround() {
  if (!cascadeData || !cascadeData.available) return;
  const s3 = cascadeData.stage3_ground, s2 = cascadeData.stage2_drone;
  let ranked = s3.ranked || [];
  if (selBlock && s2.block && selBlock !== s2.block) ranked = [];
  $("ground-basis").textContent = (s2.source ? `Ranks the ${s3.basis || "pre-computed screening file"} (${s2.source}). ` : "") +
    (s2.latest_live ? `A live detector run (${s2.latest_live.evidence_id}: ${s2.latest_live.palm_count} palms, ${s2.latest_live.ganoderma_suspects} suspect${s2.latest_live.ganoderma_suspects === 1 ? "" : "s"}) is logged as evidence but does not re-rank this list. ` : "") + s3.note;
  const top = Math.max(0.001, ...ranked.map((p) => p.priority));
  $("ground-list").innerHTML = ranked.map((p) => `<li><b>${esc(p.palm_id)}</b> p = ${p.p_ganoderma}${p.dist_to_confirmed_m != null ? ` · ${p.dist_to_confirmed_m} m from a survey-recorded case` : ""}
    <div class="pbar" style="width:${(p.priority / top) * 100}%"></div></li>`).join("") ||
    `<li class="empty" style="list-style:none">${!s2.source ? "Not yet available: needs the M3/M4 screening file from the Colab run."
      : s2.survey_cases ? `No further palms at p ≥ ${s3.threshold_p} to check. The ${s2.survey_cases} detected crown(s) matching a D4 field-survey Ganoderma record are already known cases.`
      : `No palms at p ≥ ${s3.threshold_p} on this tile.`}</li>`;
}
async function loadTiles() {
  const t = await get("/drone/tiles");
  const ok = t.model && t.model.available && t.tiles.length;
  $("drone-lab").innerHTML = ok ? lab(t.model.status_label || "REAL DATA") + " " + lab("ILLUSTRATIVE") : lab("NOT AVAILABLE");
  $("tile-pick").innerHTML = t.tiles.map((x) => `<option value="${esc(x.name)}">${esc(x.caption || x.name)}</option>`).join("");
  $("tile-pick").disabled = $("tile-run").disabled = !ok;
  if (t.model && t.model.thresholds) {
    $("palm-th").value = Math.round(t.model.thresholds.palm_conf * 100);
    $("gano-th").value = Math.round(t.model.thresholds.ganoderma_conf * 100);
  }
  if (t.attribution) $("drone-note").textContent = `${t.note || "D4 survey tiles (Indonesia) shown against demo block DEMO-A1: illustrative only."} ${t.attribution}`;
  $("drone-empty").textContent = ok ? "Pick a tile and click Run detector. Boxes appear here: green = palm crown (M4), red = Ganoderma suspect (M3)."
    : t.model && t.model.available ? "No demo tiles bundled yet." : "Drone screening not available: no M3/M4 model is loaded on this server.";
  drawDrone();
}
$("tile-run").onclick = async () => {
  const b = $("tile-run"); b.classList.add("busy");
  $("drone-msg").textContent = "Running on the server CPU…";
  try {
    droneRes = await post("/infer/drone", { tile: $("tile-pick").value });
    $("drone-msg").textContent = `${droneRes.latency_ms ? droneRes.latency_ms.total + " ms" : ""} · logged ${droneRes.evidence_id}`;
    droneImg = new Image(); droneImg.onload = drawDrone; droneImg.src = A.asset(droneRes.source.url);
    renderCascade().catch(() => {});
  } catch (e) { $("drone-msg").textContent = e.status === 503 ? "Model not yet available." : "Failed: " + e.message; }
  b.classList.remove("busy");
};
function drawDrone() {
  const pt = +$("palm-th").value / 100, gt = +$("gano-th").value / 100;
  $("palm-th-v").textContent = pt.toFixed(2); $("gano-th-v").textContent = gt.toFixed(2);
  const cv = $("drone-canvas"), ctx = cv.getContext("2d");
  if (!droneRes || !droneImg || !droneImg.complete) { $("palm-n").textContent = "—"; $("gano-n").textContent = "—"; return; }
  $("drone-empty").classList.add("hidden");
  cv.width = droneImg.naturalWidth; cv.height = droneImg.naturalHeight;
  ctx.drawImage(droneImg, 0, 0);
  const palms = droneRes.palms.filter((p) => p.palm_score >= pt || p.p_ganoderma >= gt);   // client-side re-filter
  let sus = 0;
  const k = cv.width / (cv.clientWidth || cv.width);   // keep labels readable on a projector
  ctx.lineWidth = Math.max(2, 3 * k); ctx.font = `800 ${Math.round(16 * k)}px system-ui`;
  for (const p of palms) {
    const s = p.p_ganoderma >= gt; sus += s;
    const [x1, y1, x2, y2] = p.box;
    ctx.strokeStyle = s ? "#ff2d2d" : "#39ff6a"; ctx.setLineDash(s ? [] : [8 * k, 4 * k]);   // suspect = solid red, palm = dashed green
    ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    if (s) { const tx = `▲ ${p.p_ganoderma.toFixed(2)}`, w = ctx.measureText(tx).width, ty = y1 > 24 * k ? y1 - 22 * k : y2 + 2 * k;
      ctx.fillStyle = "#ff2d2d"; ctx.fillRect(x1 - ctx.lineWidth / 2, ty, w + 8 * k, 20 * k); ctx.fillStyle = "#fff"; ctx.fillText(tx, x1 + 3 * k, ty + 16 * k); }
  }
  ctx.setLineDash([]);
  countTo($("palm-n"), palms.length); countTo($("gano-n"), sus);
}
$("palm-th").oninput = drawDrone;
$("gano-th").oninput = drawDrone;

// ---------- D9: estate brief (template at once, AI-phrased swap when it returns)
let lastBriefTmpl = null, lastBriefShown = null;
async function renderBrief() {
  const t = await get("/summary/estate?llm=false");
  const show = (x) => { const el = $("brief"); const changed = el.textContent !== x.text; el.textContent = x.text; $("brief-chip").innerHTML = chipFor(x.source);
    if (changed) { el.classList.remove("swap"); void el.offsetWidth; el.classList.add("swap"); } };
  if (t.text === lastBriefTmpl) { show(lastBriefShown || t); return; }   // P3-m-2: LLM only when the facts changed
  lastBriefTmpl = t.text; lastBriefShown = null; show(t);
  get("/summary/estate").then((s) => { if (s.source !== "template") { lastBriefShown = s; show(s); } }).catch(() => {});
}

// ---------- connection state: LIVE / STALE / OFFLINE (+ banner); mode CLOUD / LAPTOP
let lastOk = 0, lastServerTime = null, failSince = 0, isLive = false, chainCheckedAt = null;
// P10b-m-1: while not live, no chip keeps a live/green look. The chain and summaries chips are greyed and say when
// they were last true; the map's soil-layer pill says STALE. Their last live text comes back on the next good tick.
function markChips(live) {
  for (const id of ["chain-chip", "nlp-chip"]) {
    const el = $(id);
    if (live) {
      if (el.dataset.liveText != null) { el.textContent = el.dataset.liveText; el.className = el.dataset.liveClass; }
      delete el.dataset.liveText; delete el.dataset.liveClass;
      continue;
    }
    if (el.dataset.liveText == null) { el.dataset.liveText = el.textContent; el.dataset.liveClass = el.className; }
    const base = el.dataset.liveText;
    el.textContent = id === "chain-chip"
      ? (chainCheckedAt ? `chain: last checked ${hhmmss(chainCheckedAt)}` : "chain: not checked")
      : (/…$/.test(base) ? "summaries: unknown (offline)" : `${base} (offline)`);
    el.className = "pill stale";
  }
}
function setConn(ok, err) {
  const app = $("app"), ban = $("offline-banner");
  const was = isLive;
  isLive = !!ok;
  if (ok) markChips(true); else markChips(false);
  if (was !== isLive && mapLayer === "soil") renderMap();          // soil layer pill + the live-sensor tile
  if (ok) {
    lastOk = Date.now(); failSince = 0;
    $("conn").innerHTML = "LIVE<span class=\"more\">&nbsp;· 2 s poll</span>"; $("conn").className = "pill ok live";
    ban.classList.add("hidden"); app.classList.remove("has-banner", "is-offline");
    return;
  }
  if (!failSince) failSince = Date.now();
  const s = lastOk ? Math.round((Date.now() - lastOk) / 1000) : null;
  $("conn").textContent = "OFFLINE"; $("conn").className = "pill bad";
  ban.className = "banner"; app.classList.add("has-banner", "is-offline");
  const why = err && (err.status === 401 || err.status === 403)   // cloud mode reads need the admin token (S-08)
    ? "Admin token missing or wrong: open the dashboard with <b>?token=</b> (cloud mode protects reads)"
    : "Backend not reachable";
  ban.innerHTML = `<span class="glyph">▲</span> ${why}${s != null ? ` · showing the last data received at ${hhmmss(lastServerTime)} UTC (${s} s ago)` : " · no data received yet"}. Retrying every 2 s; actions are paused.`;
  $("rec-age").className = "lab STALE"; $("rec-age").textContent = "STALE";
}

// ---------- main loop
let lastCount = null;
async function tick() {
  try {
    const l = await get("/latest");
    lastLatest = l; lastServerTime = l.server_time;
    setConn(true);
    const cloud = l.mode === "cloud";
    $("mode").innerHTML = cloud ? "<b>CLOUD</b><span class=\"more\">&nbsp;Azure</span>" : "<b>LAPTOP</b><span class=\"more\">&nbsp;offline backup</span>";
    $("mode").title = cloud ? "Running on Azure App Service" : "Running on the laptop (LOCAL mode): works with no internet";
    $("mode").className = "pill mode " + (cloud ? "ok" : "warn");
    $("clock").textContent = hhmmss(l.server_time) + " UTC · " + l.evidence_count + " records";
    const prev = Object.fromEntries(latestSoil.map((s) => [s.block_id, s.evidence_id]));
    latestSoil = l.soil;
    const moved = l.soil.find((s) => prev[s.block_id] && prev[s.block_id] !== s.evidence_id && s.recommendation.action !== "ok");
    pulseBlock = moved ? moved.block_id : null;
    const devs = l.soil.map((s) => s.device_id);
    if (!soilDevice || !devs.includes(soilDevice)) soilDevice = devs.find((d) => d.startsWith("soilnode")) || devs[0];
    const calDevs = [...new Set([...devs, "soilnode-01"])];
    if ($("cal-dev").options.length !== calDevs.length) { $("cal-dev").innerHTML = calDevs.map((d) => `<option>${d}</option>`).join(""); loadCal(); }
    $("dev-list").textContent = "Devices: " + ((l.devices || []).map((d) => `${d.device_id} (last seen ${d.last_seen || "—"}${d.fw_version ? ", fw " + d.fw_version : ""})`).join(" · ") || "none yet");
    const s = l.soil.find((x) => x.device_id === soilDevice);
    const changed = l.evidence_count !== lastCount;
    lastCount = l.evidence_count;
    if (s) {
      renderSoil(s, l.server_time);
      const d = (l.devices || []).find((x) => x.device_id === soilDevice);
      lastCal = d ? { tds_baseline: d.tds_baseline, tds_margin: d.tds_margin } : null;
      if (changed) renderChart(soilDevice).catch(() => {});
    } else if (!l.soil.length) {
      $("tiles").innerHTML = '<div class="empty" style="grid-column:1/-1">No soil readings yet. Press the node\'s send button or start the simulator.</div>';
      $("rec-main").querySelector(".act").textContent = "no data";
    }
    renderRipeness(l.ripeness);
    if (changed && mapLayer === "soil") renderMap(); else if (pulseBlock) renderMap();
    return changed;
  } catch (e) {
    setConn(false, e);
    return false;
  }
}
$("export").href = A.link($("export").href.replace(location.origin, ""));
$("harvester-link").href = A.link("/harvester");
// Polling budget (B1 = 1 vCPU; S-32), unchanged: /latest every 2 s; timeline/evidence/charts only when evidence_count
// changes; chain + MSPO coverage, crew plan and estate brief at most every 30 s; model cards every 60 s;
// cascade/tiles once (and after a detector run); Verify, layer switch, sliders and block clicks on demand.
let n = 0;
async function loop() {
  const changed = await tick().catch(() => false);
  if (changed) { renderEvidence().catch(() => {}); renderTimeline().then(renderChain).catch(() => {}); }
  if (n % 15 === 0) { renderCoverage().catch(() => {}); renderHarvest().catch(() => {}); renderBrief().catch(() => {}); }
  if (n % 30 === 0) renderModels().catch(() => {});
  if (!cascadeData && n % 5 === 0) { renderCascade().catch(() => {}); loadTiles().catch(() => {}); }   // retry until loaded
  n++;
  setTimeout(loop, 2000);
}

// ---------- prototype-only: fixture state switcher (not shipped; hidden with ?clean=1 or in live mode)
if (!A.live && new URLSearchParams(location.search).get("clean") !== "1") {
  const p = document.createElement("div"); p.className = "proto";
  p.innerHTML = `<b>Prototype</b> fixtures: <select id="proto-state" aria-label="Fixture state">${A.states.map((s) => `<option${s === A.state ? " selected" : ""}>${s}</option>`).join("")}</select>`;
  document.body.appendChild(p);
  $("proto-state").onchange = (e) => A.setState(e.target.value);
}
A.onState(() => { lastCount = null; n = 0; $("proto-state") && ($("proto-state").value = A.state); });

renderMap();
route();
get("/meta").then((m) => { META = m; }).catch(() => {}).finally(loop);
