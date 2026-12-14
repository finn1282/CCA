// SawitSense dashboard: vanilla JS + vendored Chart.js, polls the API (no external network needed).
// Panels D0–D9 (PLAN §7.1). Honest labels: SIMULATED / PROVISIONAL / NOT AVAILABLE / illustrative (SW-P10).
const API = "/api/v1";
const TOKEN = new URLSearchParams(location.search).get("token") || "";
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const withTok = (u) => (TOKEN ? u + (u.includes("?") ? "&" : "?") + "token=" + encodeURIComponent(TOKEN) : u);
const lab = (s) => `<span class="lab ${esc(String(s).split(" ")[0])}">${esc(s)}</span>`;

async function get(path) {
  const r = await fetch(API + path, { cache: "no-store", headers: TOKEN ? { "X-Admin-Token": TOKEN } : {} });
  if (!r.ok) throw new Error(`${r.status} ${path}`);
  return r.json();
}
async function post(path, body) {
  const r = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...(TOKEN ? { "X-Admin-Token": TOKEN } : {}) },
    body: JSON.stringify(body),
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) { const e = new Error(j.detail || j.reason || r.status); e.status = r.status; e.body = j; throw e; }
  return j;
}
Chart.defaults.font.size = 14;
Chart.defaults.color = "#26302a";

let soilDevice = null, currentEv = null, lastRipenessEv = null, selBlock = null;
let latestSoil = [], plan = null, cascadeData = null, satData = null;

// ---------- live soil + recommendation
const TILES = [
  ["soil_moisture_pct", "Soil moisture", "%"], ["soil_ph", "Soil pH", ""], ["tds_ppm", "TDS", " ppm"],
  ["ec_us_cm", "EC", " µS/cm"], ["soil_temp_c", "Soil temp", " °C"], ["air_temp_c", "Air temp", " °C"],
  ["air_rh_pct", "Air RH", " %"],
];

function renderSoil(s) {
  $("soil-dev").textContent = `${s.device_id} · block ${s.block_id} · seq ${s.seq ?? "—"} · ${s.received_at}`;
  $("tiles").innerHTML = TILES.map(([k, l, u]) => {
    const v = s.reading[k];
    const lb = k === "ec_us_cm" && s.reading.ec_derived ? "EC (≈TDS/0.5)" : l;
    return `<div class="tile ${v == null ? "null" : ""}"><div class="v">${v == null ? "sensor offline" : esc(v) + u}</div><div class="l">${lb}</div></div>`;
  }).join("");
  const r = s.recommendation;
  currentEv = s.evidence_id;
  $("rec-main").querySelector(".led").className = "led " + r.led;
  $("rec-main").querySelector(".act").textContent = r.action.replace("_", " ");
  $("rec-conf").textContent = `confidence ${(r.confidence * 100).toFixed(0)}%` + (r.needs_review ? " · needs review" : "");
  $("rec-reason").textContent = r.reason;
  $("rec-actions").innerHTML = r.actions.map((a) =>
    `<li class="sev-${a.severity}"><span class="rid">${esc(a.rule_id)}</span> ${esc(a.action)}: ${esc(a.reason)}</li>`).join("") +
    (r.notes || []).map((n) => `<li class="sev-low">${esc(n)}</li>`).join("");
  $("rec-cf").textContent = r.counterfactual ? "Counterfactual: " + r.counterfactual : "";
  $("rec-sim").classList.toggle("hidden", !r.simulated);
  if (r.ml) {
    const att = r.ml.attributions.map((a) => `${a.feature} ${a.contribution > 0 ? "+" : ""}${a.contribution}`).join(", ");
    $("rec-ml").textContent = `M6 tree (${r.ml.model_version}, SIMULATED training data): ${r.ml.agrees_with_rules ? "agrees" : "DISAGREES"} with rules` +
      (att ? ` · drivers: ${att}` : "");
  } else $("rec-ml").textContent = "";
  $("rec-ev").textContent = s.evidence_id;
  const rv = s.reviews || [];
  $("rec-review").textContent = rv.length ? rv.map((x) => `${x.decision} by ${x.by}${x.override_action ? " → " + x.override_action : ""}`).join("; ") : "";
}

// ---------- D2: four sensor charts with threshold bands (S-31: bands follow INTERFACES §4 via /meta)
let META = null, lastCal = null;
const charts = {};
const ACTION_COLOR = (a) => (a === "irrigate" || a === "lime" ? css("--red") : a === "ok" ? css("--green") : css("--amber"));
const alpha = (hex, a) => { const h = hex.replace("#", ""); const n = parseInt(h.length === 3 ? h.replace(/./g, "$&$&") : h, 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };

// Custom plugin (~30 lines, no annotation library): filled bands drawn before the datasets + action-change markers.
const bandsPlugin = {
  id: "bands",
  beforeDatasetsDraw(c, _a, opt) {
    const { ctx, chartArea: ar, scales: { x, y } } = c;
    if (!ar) return;
    ctx.save();
    for (const b of opt.bands || []) {
      const top = y.getPixelForValue(Math.min(b.to, y.max)), bot = y.getPixelForValue(Math.max(b.from, y.min));
      if (bot <= top) continue;
      ctx.fillStyle = alpha(css(b.color), 0.13);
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
  if (key === "soil_moisture_pct") return [{ from: 0, to: t.moisture_low, color: "--red" },
    { from: t.moisture_low, to: t.moisture_high, color: "--green" }, { from: t.moisture_high, to: 100, color: "--amber" }];
  if (key === "soil_ph") return [{ from: 0, to: t.ph_lime, color: "--red" }, { from: t.ph_lime, to: t.ph_watch_top, color: "--amber" },
    { from: t.ph_watch_top, to: t.ph_typical_top, color: "--green" }, { from: t.ph_typical_top, to: t.ph_high, color: "--green", hatch: true },
    { from: t.ph_high, to: 14, color: "--amber" }];
  if (key === "tds_ppm" && lastCal && lastCal.tds_baseline) {
    const b = lastCal.tds_baseline, m = lastCal.tds_margin ?? t.tds_default_margin;
    return [{ from: 0, to: b * (1 - m), color: "--amber" }, { from: b * (1 - m), to: b * (1 + m), color: "--green" },
      { from: b * (1 + m), to: 1e6, color: "--amber" }];
  }
  return [];
}

const SERIES = [["ch-moist", "soil_moisture_pct", "Soil moisture %", 0, 100], ["ch-ph", "soil_ph", "Soil pH", 3, 8],
  ["ch-tds", "tds_ppm", "TDS ppm", 0, null], ["ch-temp", "soil_temp_c", "Soil temp °C", null, null]];

async function renderChart(device) {
  const rows = await get(`/readings?device_id=${encodeURIComponent(device)}&limit=60`);
  const labels = rows.map((r) => (r.captured_at || r.received_at).slice(11, 19));
  const markers = [];
  rows.forEach((r, i) => { if (i > 0 && r.action !== rows[i - 1].action) markers.push({ i, color: ACTION_COLOR(r.action) }); });
  for (const [id, key, label, min, max] of SERIES) {
    const data = rows.map((r) => r[key]);
    const hollow = rows.map((r) => (r.buffered ? css("--card") : css("--brand")));
    const opts = { bands: bandsFor(key), markers };
    if (!charts[id]) {
      charts[id] = new Chart($(id), {
        type: "line", plugins: [bandsPlugin],
        data: { labels, datasets: [{ label, data, borderColor: css("--brand"), pointBackgroundColor: hollow,
          pointBorderColor: css("--brand"), pointRadius: 3, tension: 0.2, spanGaps: false }] },
        options: { animation: false, maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
          plugins: { legend: { display: false }, title: { display: true, text: label, font: { size: 15 } }, bands: opts },
          scales: { x: { ticks: { maxTicksLimit: 5 } }, y: { ...(min != null ? { suggestedMin: min } : {}), ...(max != null ? { suggestedMax: max } : {}) } } },
      });
    } else {
      const c = charts[id];
      c.data.labels = labels; c.data.datasets[0].data = data; c.data.datasets[0].pointBackgroundColor = hollow;
      c.options.plugins.bands = opts; c.update();
    }
  }
}

// ---------- D3: timeline + decision flow
const LANES = [["soil_recommendation", "soil"], ["ripeness", "ripeness"], ["ganoderma_screening", "drone"], ["review", "review"], ["calibration", "other"]];
let evRows = [], selectedEv = null, flowSummary = null;
const evColor = (e) => {
  const o = e.record.output || {};
  if (e.kind === "soil_recommendation") return css("--" + (o.led || "amber"));
  if (e.kind === "ripeness") return o.needs_review ? css("--amber") : css("--brand");
  if (e.kind === "review") return css("--sim");
  return css("--muted");
};

async function renderTimeline() {
  evRows = (await get("/evidence?limit=200")).reverse();   // oldest → newest
  const W = 1000, laneH = 20, left = 70, n = Math.max(evRows.length, 2);
  const laneOf = (k) => { const i = LANES.findIndex(([kk]) => kk === k); return i < 0 ? LANES.length - 1 : i; };
  let svg = `<svg viewBox="0 0 ${W} ${LANES.length * laneH + 16}" preserveAspectRatio="none">`;
  LANES.forEach(([, name], i) => { svg += `<text x="4" y="${i * laneH + 16}">${name}</text>`; });
  evRows.forEach((e, i) => {
    const x = left + (i / (n - 1)) * (W - left - 10), y = laneOf(e.kind) * laneH + 12;
    svg += `<circle class="dot${e.evidence_id === selectedEv ? " sel" : ""}" data-ev="${e.evidence_id}" cx="${x.toFixed(1)}" cy="${y}" r="5" fill="${evColor(e)}"><title>${e.evidence_id} · ${esc(e.kind)} · ${esc((e.record.output || {}).action || (e.record.output || {}).label || "")}</title></circle>`;
  });
  $("timeline").innerHTML = svg + "</svg>";
  $("timeline").querySelectorAll(".dot").forEach((d) => (d.onclick = () => { $("flow-follow").checked = false; selectEv(d.dataset.ev); }));
  if ($("flow-follow").checked || !selectedEv) {
    const newest = [...evRows].reverse().find((e) => e.kind !== "review" && e.kind !== "calibration");
    if (newest && newest.evidence_id !== selectedEv) selectEv(newest.evidence_id, true);
  }
}

const step = (title, body, cls = "") => `<div class="step ${cls}"><h4>${title}</h4>${body}</div>`;
const ARROW = '<div class="arrow">→</div>';
const chipFor = (src) => (src || "").startsWith("llm:") ? `<span class="chip ai" title="${esc(src)}">AI-PHRASED</span>` : '<span class="chip tpl">TEMPLATE</span>';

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
    steps.push(step("Reading", `${esc(e.device_id)} · ${esc(e.block_id)}<br>moisture ${inp.soil_moisture_pct ?? "—"}% · pH ${inp.soil_ph ?? "—"}<br>TDS ${inp.tds_ppm ?? "—"} ppm · ${inp.soil_temp_c ?? "—"} °C<br><span class="muted">captured ${esc((r.captured_at || "").slice(11, 19))}${inp.buffered ? " · buffered" : ""}${inp.age_s ? ` · age ${inp.age_s}s` : ""}</span>`));
    steps.push(step("Rules fired", `<ul class="path">${(o.actions || []).map((a) => `<li><b>${esc(a.rule_id)}</b> ${esc(a.reason)}</li>`).join("")}</ul>`, o.led));
    const ml = o.ml;
    steps.push(step("M6 tree <span class='lab SIMULATED'>SIMULATED</span>", ml ? `<ul class="path">${(ml.path || []).map((p) => `<li>${esc(p.feature)} ${p.value ?? "—"} ${p.went} ${p.threshold}</li>`).join("") || "<li class='muted'>path not recorded (older record)</li>"}</ul>${ml.agrees_with_rules ? "agrees with rules" : "<b>DISAGREES</b> → review"}` : '<span class="muted">not run (missing input)</span>'));
    steps.push(step("Recommendation", `<div class="act">${esc((o.action || "").replace("_", " "))}</div>confidence ${Math.round((o.confidence || 0) * 100)}%${o.simulated ? ' <span class="badge sim">SIM</span>' : ""}<br><span class="muted">${esc(o.counterfactual || "")}</span>`, o.led));
  } else if (e.kind === "ripeness") {
    steps.push(step("Image", r.image ? `<img src="${esc(r.image)}" alt="bunch" style="width:100%;border-radius:4px">` : "—"));
    steps.push(step("M1 grade", `<div class="act">${esc(o.label)}</div>${Math.round((o.confidence || 0) * 100)}% · ${esc(o.model_version || "")}${o.heatmap_url ? `<br><a href="${esc(o.heatmap_url)}" target="_blank">heat-map ↗</a>` : ""}`, o.needs_review ? "amber" : "green"));
    steps.push(step("M2 advice <span class='lab RULE-BASED'>RULE-BASED</span>", esc(o.harvest_advice || "")));
  } else if (e.kind === "ganoderma_screening") {
    steps.push(step("Drone tile", r.image ? `<img src="${esc(r.image)}" alt="drone tile" style="width:100%;border-radius:4px">` : "—"));
    steps.push(step("M4 count · M3 screen", `<div class="act">${o.palm_count ?? "—"} palms</div><span class="act-txt"><b>${o.ganoderma_suspects ?? "—"}</b> Ganoderma suspect${o.ganoderma_suspects === 1 ? "" : "s"}</span><br><span class="muted">${esc(o.model_version || "")} · illustrative tile</span>`, o.ganoderma_suspects ? "red" : "green"));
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
  steps.push(step("Human review", (rv.length ? rv.map((x) => `${esc(x.decision)} by ${esc(x.by)}${x.override_action ? " → " + esc(x.override_action) : ""}`).join("<br>") : '<span class="muted">not reviewed</span>') +
    `<br><button data-fr="approve">Approve</button> <select id="fr-act">${opts.map((a) => `<option>${a}</option>`).join("")}</select> <button data-fr="override" class="secondary">Override</button>`));
  steps.push(step("Evidence", `<span class="mono">${e.prev_hash.slice(0, 10)}…</span><br>↓ SHA-256<br><span class="mono"><b>${e.hash.slice(0, 10)}…</b></span><br><span class="small muted">${esc(e.evidence_id)} · ${(e.mspo || []).map(esc).join(", ")}</span>`));
  $("flow").innerHTML = steps.join(ARROW);
  $("flow").querySelectorAll("[data-fr]").forEach((b) => (b.onclick = async () => {
    const body = { decision: b.dataset.fr, by: "agronomist", note: "" };
    if (body.decision === "override") body.override_action = $("fr-act").value;
    if (flowSummary) { body.summary_source = flowSummary.source; body.summary_sha256 = flowSummary.summary_sha256; }
    try { await post(`/evidence/${e.evidence_id}/review`, body); selectEv(e.evidence_id); renderTimeline().catch(() => {}); }
    catch (err) { b.textContent = "Failed: " + err.message; }
  }));
}

// ---------- D0 + D8: model chips and cards (labels only; no metric numbers by default, S-27)
let M1_STATUS = null;
async function renderModels() {
  const m = await get("/models");
  $("models").innerHTML = m.models.map((c) => `<div class="mcard"><h3>${esc(c.id)} · ${esc(c.name)} ${lab(c.status)}</h3>
    <div>${esc(c.purpose)}</div><div><b>Input:</b> ${esc(c.input)}<br><b>Method:</b> ${esc(c.method)}${c.data ? `<br><b>Data:</b> ${esc(c.data)}` : ""}
    <br><b>Version:</b> ${esc(c.version || "—")} · <b>last used:</b> ${esc((c.last_used || "—").replace("T", " ").slice(0, 19))}</div>
    ${c.metrics ? `<details><summary>Internal test result (n = ${esc(c.metrics.n)})</summary>${esc(JSON.stringify(c.metrics.values))}<br><i>${esc(c.metrics.note)}</i></details>` : ""}
    <div class="cav">${esc(c.caveat)}</div></div>`).join("");
  $("model-chips").innerHTML = m.models.map((c) => `<span class="mchip">${esc(c.id)} ${lab(c.status)}</span>`).join("");
  const nl = m.nlp;
  $("nlp-chip").textContent = !nl.enabled ? "summaries: TEMPLATE"
    : nl.state === "credits" ? "summaries: TEMPLATE (LLM credits)" : "summaries: AI-PHRASED";
  $("nlp-chip").title = nl.enabled ? `Plain-language summaries · model ${nl.model}` : "Plain-language summaries (templates)";
  $("nlp-chip").className = "pill" + (nl.enabled ? " ai" : "");
  M1_STATUS = (m.models.find((c) => c.id === "M1") || {}).status;
  $("cam-lab").innerHTML = M1_STATUS ? lab(M1_STATUS) : "";
}

// ---------- D7: chain chips, coverage, verify
let chainState = null;
async function renderCoverage() {   // S-32: server caches verify by chain head (≤ 30 s)
  const c = await get("/compliance/coverage" + (selBlock ? `?block_id=${encodeURIComponent(selBlock)}` : ""));
  chainState = c.chain;
  $("chain-chip").textContent = chainState.ok ? `chain: ${chainState.checked} intact` : `chain BROKEN at ${chainState.first_bad}`;
  $("chain-chip").className = "pill " + (chainState.ok ? "ok" : "bad");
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
      `<div class="link ${cls}" title="prev ${esc(e.prev_hash)}">${esc(e.evidence_id)}<b>${esc(e.hash.slice(0, 8))}</b>${esc(e.kind.split("_")[0])}</div>`;
  }).join("") || '<span class="muted">No records yet.</span>';
}

$("verify").onclick = async () => {
  const v = await get("/evidence/verify");
  chainState = { ok: v.ok, checked: v.checked, first_bad: v.first_bad };
  $("verify-msg").innerHTML = `<span class="${v.ok ? "ok-txt" : "act-txt"}">${v.ok ? "✔" : "✘"} ${esc(v.message)}</span>`;
  renderChain();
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
    return `<tr><td class="mono"><a href="${withTok(`${API}/evidence/${e.evidence_id}`)}" target="_blank">${e.evidence_id}</a></td><td>${e.created_at.slice(5, 19).replace("T", " ")}</td>
      <td class="mspo">${esc(e.kind.replace(/_/g, " "))}</td><td>${esc(e.block_id ?? "—")}</td><td class="wrap"><b>${esc(d)}</b> ${o.simulated ? lab("SIMULATED") : ""} <span class="muted">${esc(why)}</span></td>
      <td class="mspo">${esc(e.mspo.join(", ").replace(/_/g, " "))}</td><td class="mono">${e.hash.slice(0, 10)}</td></tr>`;
  }).join("") || '<tr><td colspan="7" class="muted">No records for this filter.</td></tr>';
}
$("ev-nonok").onchange = renderEvidence;
$("ev-kind").onchange = renderEvidence;

// ---------- D4: ripeness image + CAM overlay (opacity slider) + capture strip
const camImg = { base: null, over: null };
function drawCam() {
  const cv = $("cam-canvas"), ctx = cv.getContext("2d");
  const op = +$("cam-opacity").value / 100;
  $("cam-op-v").textContent = Math.round(op * 100) + "%";
  ctx.clearRect(0, 0, cv.width, cv.height);
  if (!camImg.base) return;
  const b = camImg.base;
  if (camImg.over) {   // heat-map PNG = [crop | crop blended with CAM]; crossfade the two halves
    const w = b.naturalWidth / 2, h = b.naturalHeight;
    cv.width = w; cv.height = h;
    ctx.globalAlpha = 1; ctx.drawImage(b, 0, 0, w, h, 0, 0, w, h);
    ctx.globalAlpha = op; ctx.drawImage(b, w, 0, w, h, 0, 0, w, h); ctx.globalAlpha = 1;
  } else {
    cv.width = b.naturalWidth; cv.height = b.naturalHeight; ctx.drawImage(b, 0, 0);
  }
}
$("cam-opacity").oninput = drawCam;

function renderRipeness(r) {
  if (!r || r.evidence_id === lastRipenessEv) return;
  if (lastRipenessEv) $("cam-msg").textContent = "New result received.";
  lastRipenessEv = r.evidence_id;
  $("cam-empty").classList.add("hidden");
  const im = new Image();
  im.onload = () => { camImg.base = im; camImg.over = !!r.heatmap_url; drawCam(); };
  im.src = (r.heatmap_url || r.image_url) + "?v=" + r.evidence_id;
  $("cam-res").innerHTML = `${esc(r.label)} <span class="conf">${(r.confidence * 100).toFixed(0)}%${r.needs_review ? ' · <span class="warn-txt">needs a grader</span>' : ""}</span>`;
  const ORDER = ["unripe", "underripe", "ripe", "overripe"];
  const rank = (k) => { const i = ORDER.indexOf(k); return i < 0 ? 99 : i; };
  $("cam-probs").innerHTML = Object.entries(r.probs).sort(([a], [b]) => rank(a) - rank(b)).map(([k, v]) =>
    `<div class="bar"><span>${esc(k)}</span><div class="track"><div class="fill" style="width:${(v * 100).toFixed(0)}%"></div></div><span>${(v * 100).toFixed(0)}%</span></div>`).join("");
  $("cam-exp").textContent = r.explanation;
  $("cam-adv").innerHTML = `${lab("RULE-BASED")} M2 harvest advice: ${esc(r.harvest_advice)}`;
  $("cam-model").textContent = `${r.model_version} · ${r.evidence_id} · ${r.created_at}`;
  renderStrip().catch(() => {});
}

async function renderStrip() {
  const rows = await get("/evidence?kind=ripeness&limit=8");
  $("cam-strip").innerHTML = rows.map((e) => {
    const o = e.record.output || {};
    return `<figure class="${o.needs_review ? "rev" : ""}"><img src="${esc(e.record.image || "")}" alt="" loading="lazy"><figcaption>${esc(o.label)} ${Math.round((o.confidence || 0) * 100)}%${o.needs_review ? " ⚑" : ""}<br>${esc(e.created_at.slice(11, 16))}</figcaption></figure>`;
  }).join("") || '<span class="muted">No captures yet.</span>';
}

$("capture").onclick = async () => {
  try { await post("/devices/cam-01/commands", { cmd: "capture" }); $("cam-msg").textContent = "Capture requested, waiting for the camera…"; }
  catch (e) { $("cam-msg").textContent = "Failed: " + e.message; }
};

// ---------- recommendation reviews
document.querySelectorAll("[data-review]").forEach((b) => (b.onclick = async () => {
  if (!currentEv) return;
  const decision = b.dataset.review;
  const body = { decision, by: "agronomist", note: decision === "override" ? "field judgement" : "checked" };
  if (decision === "override") body.override_action = $("ovr-act").value;
  try { const r = await post(`/evidence/${currentEv}/review`, body); $("rec-review").textContent = `${decision} logged as ${r.evidence_id}`; }
  catch (e) { $("rec-review").textContent = "Failed: " + e.message; }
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
    const { ctx } = c; ctx.save(); ctx.font = "bold 14px system-ui"; ctx.fillStyle = css("--red"); ctx.textBaseline = "middle";
    meta.data.forEach((bar, i) => { if (risk[i]) ctx.fillText(`⚠ ${risk[i]}`, bar.x + 6, bar.y); });
    ctx.restore();
  },
};
async function renderHarvest() {
  plan = await get(`/harvest/plan?crew=${+$("crew").value || 30}`);
  if (!plan.available) return;
  $("hv-risk").textContent = plan.bunches_at_risk_total;
  $("hv-risk").className = plan.bunches_at_risk_total ? "act-txt" : "ok-txt";
  $("hv-spare").textContent = plan.unassigned_harvesters;
  const bl = [...plan.blocks].sort((a, b) => a.block_id.localeCompare(b.block_id));
  const labels = bl.map((b) => b.block_id + (b.block_id === selBlock ? " ◀" : ""));
  const assigned = bl.map((b) => b.assigned_harvesters), need = bl.map((b) => Math.max(0, b.harvester_days_needed - b.assigned_harvesters));
  const risk = bl.map((b) => b.bunches_at_risk);
  if (!crewChart) {
    crewChart = new Chart($("ch-crew"), { type: "bar", plugins: [riskPlugin],
      data: { labels, risk, datasets: [
        { label: "assigned", data: assigned, backgroundColor: css("--green") },
        { label: "still needed", data: need, backgroundColor: css("--red") }] },
      options: { indexAxis: "y", animation: { duration: 400 }, maintainAspectRatio: false,
        layout: { padding: { right: 60 } },
        scales: { x: { stacked: true, title: { display: true, text: "harvester-days" } }, y: { stacked: true } },
        plugins: { legend: { position: "bottom" } } } });
  } else {
    Object.assign(crewChart.data, { labels, risk });
    crewChart.data.datasets[0].data = assigned; crewChart.data.datasets[1].data = need; crewChart.update();
  }
  if (mapLayer === "ripe" || mapLayer === "ndvi") renderMap();
}
let crewT = null;
$("crew").oninput = () => { $("crew-v").textContent = $("crew").value; clearTimeout(crewT); crewT = setTimeout(renderHarvest, 250); };

// ---------- D1: estate block map with layer switch
let mapLayer = "soil", mspoByBlock = null, pulseBlock = null;
const BLOCK_POS = (id) => { const t = id.slice(-2); return { col: +t[1] - 1, row: t.charCodeAt(0) - 65 }; };
const SOIL_COL = { green: "--green", amber: "--amber", red: "--red" };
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
function renderMap() {
  const ids = plan && plan.available ? plan.blocks.map((b) => b.block_id) : ["DEMO-A1", "A2", "A3", "B1", "B2", "B3", "C1", "C2", "C3"];
  const S = 120, G = 8;
  let svg = `<svg viewBox="0 0 ${3 * S + 4 * G} ${3 * S + 4 * G}">`;
  let legend = "";
  for (const id of ids) {
    const { col, row } = BLOCK_POS(id);
    if (!(col >= 0 && col < 3 && row >= 0 && row < 3)) continue;
    const info = blockInfo(id);
    let fill = css("--line"), big = "", small = "";
    if (mapLayer === "soil") {
      if (info.soil) { fill = css(SOIL_COL[info.soil.recommendation.led] || "--amber"); big = info.soil.recommendation.action.replace("_", " "); small = "live sensor"; }
      else { small = "no sensor"; }
      legend = '<i style="background:var(--green)"></i>ok <i style="background:var(--amber)"></i>watch <i style="background:var(--red)"></i>act now <i style="background:var(--line)"></i>no sensor';
    } else if (mapLayer === "ndvi") {
      const z = info.z, th = cascadeData && cascadeData.stage1_satellite ? cascadeData.stage1_satellite.threshold_z : -1.5;
      fill = z == null ? css("--line") : z <= th ? css("--red") : z <= th / 2 ? css("--amber") : css("--green");
      big = z == null ? "—" : `z ${z}`; small = "NDVI";
      legend = `<i style="background:var(--red)"></i>z ≤ ${th} (anomaly) <i style="background:var(--amber)"></i>watch <i style="background:var(--green)"></i>normal · ${satData && satData.blocks && !satData.simulated ? "Sentinel-2" : "<b>SIMULATED</b> until the Earth Engine export exists"}`;
    } else if (mapLayer === "ripe") {
      const pb = info.pb;
      if (pb) { fill = css(pb.status === "covered" ? "--green" : pb.status === "partial" ? "--amber" : "--red"); big = `${pb.ripe_bunches_est}`; small = `crew ${pb.assigned_harvesters}/${pb.harvester_days_needed}`; }
      legend = '<i style="background:var(--green)"></i>covered <i style="background:var(--amber)"></i>partial <i style="background:var(--red)"></i>deferred · big number = ripe bunches (SIMULATED)';
    } else if (mapLayer === "drone") {
      const d = droneFor(id);
      if (d) { fill = css(d.n ? "--red" : "--green"); big = `${d.n ?? "—"}`; small = d.src === "live" ? "suspects (live)" : "to ground-check"; }
      else small = "no survey";
      legend = '<i style="background:var(--red)"></i>Ganoderma suspects <i style="background:var(--green)"></i>none · D4 tiles are illustrative (shown against DEMO-A1)';
    } else if (mapLayer === "mspo") {
      const m = mspoByBlock && mspoByBlock[id];
      if (m) { fill = css(m.ok === m.total ? "--green" : m.ok ? "--amber" : "--red"); big = `${m.ok}/${m.total}`; small = "criteria"; }
      else small = "loading…";
      legend = '<i style="background:var(--green)"></i>all criteria evidenced <i style="background:var(--amber)"></i>some <i style="background:var(--red)"></i>none';
    }
    const x = G + col * (S + G), y = G + row * (S + G);
    const dark = fill !== css("--line");
    svg += `<rect class="blk${id === selBlock ? " sel" : ""}${id === pulseBlock ? " pulse" : ""}" data-b="${esc(id)}" x="${x}" y="${y}" width="${S}" height="${S}" rx="10" fill="${fill}"><title>${esc(id)}</title></rect>
      <text x="${x + 10}" y="${y + 24}" font-size="17" fill="${dark ? "#fff" : css("--ink")}">${esc(id)}</text>
      <text x="${x + 10}" y="${y + 70}" font-size="${big.length > 8 ? 17 : 26}" fill="${dark ? "#fff" : css("--ink")}">${esc(big)}</text>
      <text x="${x + 10}" y="${y + 100}" font-size="14" fill="${dark ? "#fff" : css("--muted")}" font-weight="500">${esc(small)}</text>`;
  }
  $("map").innerHTML = svg + "</svg>";
  $("map-legend").innerHTML = legend;
  $("map").querySelectorAll(".blk").forEach((r) => (r.onclick = () => selectBlock(r.dataset.b === selBlock ? null : r.dataset.b)));
}
function selectBlock(id) {
  selBlock = id;
  $("map-filter").textContent = id ? `Filtering by block ${id} (click it again to clear).` : "Click a block to filter the evidence, crew and ground-check panels.";
  renderMap(); renderEvidence().catch(() => {}); renderCoverage().catch(() => {}); renderHarvest().catch(() => {}); renderGround();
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
  document.querySelectorAll("#layers button").forEach((x) => x.classList.toggle("on", x === b));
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
    ctx.save(); ctx.strokeStyle = css("--red"); ctx.lineWidth = 2; ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(ar.left, py); ctx.lineTo(ar.right, py); ctx.stroke();
    ctx.font = "bold 13px system-ui"; const lbl = `cut z = ${opt.y}`, lw = ctx.measureText(lbl).width;
    ctx.fillStyle = "rgba(255,255,255,.9)"; ctx.fillRect(ar.left + 2, py - 20, lw + 6, 16);
    ctx.fillStyle = css("--red"); ctx.fillText(lbl, ar.left + 5, py - 7); ctx.restore();
  },
};
async function renderCascade() {
  cascadeData = await get("/screening");
  if (!cascadeData.available) return;
  satData = await get("/satellite").catch(() => null);
  const s1 = cascadeData.stage1_satellite;
  const real = satData && satData.blocks && !satData.simulated;
  $("sat-lab").innerHTML = lab(real ? "REAL DATA" : "SIMULATED");
  $("sat-src").textContent = `${s1.source} · ${s1.flagged.length} of ${s1.blocks_total} blocks below z ${s1.threshold_z} → drone survey`;
  if (real && satData.image) { $("sat-img").src = satData.image; $("sat-img").classList.remove("hidden"); }
  const blocks = real ? satData.blocks.map((b) => ({ id: b.block_id, z: b.ndvi_z_latest }))
    : (plan && plan.available ? [...plan.blocks].sort((a, b) => a.block_id.localeCompare(b.block_id)).map((b) => ({ id: b.block_id, z: b.ndvi_z })) : []);
  const zcol = blocks.map((b) => (b.z <= s1.threshold_z ? css("--red") : css("--green")));
  const zd = { labels: blocks.map((b) => b.id), datasets: [{ label: "NDVI z-score", data: blocks.map((b) => b.z), backgroundColor: zcol }] };
  if (!zChart) zChart = new Chart($("ch-z"), { type: "bar", data: zd, plugins: [cutPlugin],
    options: { animation: false, maintainAspectRatio: false, plugins: { legend: { display: false }, title: { display: true, text: "Block NDVI z-score (lower = less green than this block's own history)" }, cut: { y: s1.threshold_z } },
      scales: { y: { suggestedMin: -2.5, suggestedMax: 1 } } } });
  else { zChart.data = zd; zChart.update(); }
  const months = (satData && satData.months) || [];
  if (months.length && !ndviChart) {
    ndviChart = new Chart($("ndvi-chart"), { type: "line",
      data: { labels: months, datasets: [{ label: "Estate median NDVI", data: satData.estate_ndvi || [], borderColor: css("--brand"), pointRadius: 2, tension: 0.2 }] },
      options: { animation: false, maintainAspectRatio: false, plugins: { legend: { display: false }, title: { display: true, text: "Estate median NDVI" } } } });
  }
  $("ndvi-chart").parentElement.classList.toggle("hidden", !months.length);
  $("ndvi-none").classList.toggle("hidden", !!months.length);
  renderGround();
  if (mapLayer === "ndvi" || mapLayer === "drone") renderMap();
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
    `<li class="muted" style="list-style:none">${!s2.source ? "Not yet available: needs the M3/M4 screening file from the Colab run."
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
  $("drone-msg").textContent = "Running on the server CPU…";
  try {
    droneRes = await post("/infer/drone", { tile: $("tile-pick").value });
    $("drone-msg").textContent = `${droneRes.latency_ms ? droneRes.latency_ms.total + " ms" : ""} · logged ${droneRes.evidence_id}`;
    droneImg = new Image(); droneImg.onload = drawDrone; droneImg.src = droneRes.source.url;
    renderCascade().catch(() => {});
  } catch (e) { $("drone-msg").textContent = e.status === 503 ? "Model not yet available." : "Failed: " + e.message; }
};
function drawDrone() {
  const pt = +$("palm-th").value / 100, gt = +$("gano-th").value / 100;
  $("palm-th-v").textContent = pt.toFixed(2); $("gano-th-v").textContent = gt.toFixed(2);
  const cv = $("drone-canvas"), ctx = cv.getContext("2d");
  if (!droneRes || !droneImg || !droneImg.complete) { $("palm-n").textContent = "—"; $("gano-n").textContent = "—"; return; }
  $("drone-empty").classList.add("hidden");
  cv.width = droneImg.naturalWidth; cv.height = droneImg.naturalHeight;
  ctx.drawImage(droneImg, 0, 0);
  // client-side re-filter (the server returned every crown above its own palm threshold)
  const palms = droneRes.palms.filter((p) => p.palm_score >= pt || p.p_ganoderma >= gt);
  let sus = 0;
  const k = cv.width / (cv.clientWidth || cv.width);   // canvas px per screen px: keep labels readable on a projector
  ctx.lineWidth = Math.max(2, 3 * k); ctx.font = `bold ${Math.round(16 * k)}px system-ui`;
  for (const p of palms) {
    const s = p.p_ganoderma >= gt; sus += s;
    const [x1, y1, x2, y2] = p.box;
    ctx.strokeStyle = s ? "#ff2d2d" : "#39ff6a";
    ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    if (s) { ctx.fillStyle = "#ff2d2d"; ctx.fillText(p.p_ganoderma.toFixed(2), x1 + 2, y1 > 20 * k ? y1 - 4 * k : y1 + 18 * k); }
  }
  $("palm-n").textContent = palms.length; $("gano-n").textContent = sus;
}
$("palm-th").oninput = drawDrone;
$("gano-th").oninput = drawDrone;

// ---------- D9: estate brief (template at once, AI-phrased swap when it returns)
let lastBriefTmpl = null, lastBriefShown = null;
async function renderBrief() {
  const t = await get("/summary/estate?llm=false");
  const show = (x) => { $("brief").textContent = x.text; $("brief-chip").innerHTML = chipFor(x.source); };
  if (t.text === lastBriefTmpl) { show(lastBriefShown || t); return; }   // P3-m-2: LLM only when the facts changed
  lastBriefTmpl = t.text; lastBriefShown = null; show(t);
  get("/summary/estate").then((s) => { if (s.source !== "template") { lastBriefShown = s; show(s); } }).catch(() => {});
}

// ---------- main loop
let lastCount = null;
async function tick() {
  try {
    const l = await get("/latest");
    $("conn").textContent = "live"; $("conn").className = "pill ok";
    $("mode").textContent = l.mode === "cloud" ? "CLOUD" : "LOCAL";
    $("clock").textContent = l.server_time.slice(11, 19) + " UTC · " + l.evidence_count + " records";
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
      renderSoil(s);
      const d = (l.devices || []).find((x) => x.device_id === soilDevice);
      lastCal = d ? { tds_baseline: d.tds_baseline, tds_margin: d.tds_margin } : null;
      if (changed) renderChart(soilDevice).catch(() => {});
    }
    renderRipeness(l.ripeness);
    if (changed && mapLayer === "soil") renderMap();
    return changed;
  } catch (e) {
    $("conn").textContent = "offline"; $("conn").className = "pill bad";
    return false;
  }
}
if (TOKEN) {  // carry the token on links opened in new tabs (cloud mode protects reads)
  $("export").href = withTok($("export").href);
  document.querySelectorAll('a[href="/harvester"]').forEach((a) => (a.href = withTok(a.href)));
}
// Polling budget (B1 = 1 vCPU; S-32): /latest every 2 s; timeline/evidence/charts only when evidence_count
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
renderMap();
get("/meta").then((m) => { META = m; }).catch(() => {}).finally(loop);
