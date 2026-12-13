// SawitSense dashboard — vanilla JS, polls the API (no external network needed).
const API = "/api/v1";
const TOKEN = new URLSearchParams(location.search).get("token") || "";
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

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
  if (!r.ok) throw new Error(j.detail || r.status);
  return j;
}

let soilDevice = null, currentEv = null, lastRipenessEv = null, chart = null, ndviChart = null;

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
    const lab = k === "ec_us_cm" && s.reading.ec_derived ? "EC (≈TDS/0.5)" : l;
    return `<div class="tile ${v == null ? "null" : ""}"><div class="v">${v == null ? "sensor offline" : esc(v) + u}</div><div class="l">${lab}</div></div>`;
  }).join("");
  const r = s.recommendation;
  currentEv = s.evidence_id;
  $("rec-main").querySelector(".led").className = "led " + r.led;
  $("rec-main").querySelector(".act").textContent = r.action.replace("_", " ");
  $("rec-main").querySelector(".conf").textContent = `confidence ${(r.confidence * 100).toFixed(0)}%` + (r.needs_review ? " · needs review" : "");
  $("rec-reason").textContent = r.reason;
  $("rec-actions").innerHTML = r.actions.map((a) =>
    `<li class="sev-${a.severity}"><span class="rid">${esc(a.rule_id)}</span> ${esc(a.action)} — ${esc(a.reason)}</li>`).join("") +
    (r.notes || []).map((n) => `<li class="sev-low">${esc(n)}</li>`).join("");
  $("rec-cf").textContent = r.counterfactual ? "Counterfactual: " + r.counterfactual : "";
  $("rec-sim").classList.toggle("hidden", !r.simulated);
  if (r.ml) {
    const att = r.ml.attributions.map((a) => `${a.feature} ${a.contribution > 0 ? "+" : ""}${a.contribution}`).join(", ");
    $("rec-ml").textContent = `ML check (${r.ml.model_version}, trained on SIMULATED data): ${r.ml.agrees_with_rules ? "agrees" : "DISAGREES"} with rules` +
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
          pointBorderColor: css("--brand"), pointRadius: 2.5, tension: 0.2, spanGaps: false }] },
        options: { animation: false, maintainAspectRatio: false, interaction: { mode: "index", intersect: false },
          plugins: { legend: { display: false }, title: { display: true, text: label }, bands: opts },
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
    if (newest && newest.evidence_id !== selectedEv) selectEv(newest.evidence_id);
  }
}

const step = (title, body, cls = "") => `<div class="step ${cls}"><h4>${title}</h4>${body}</div>`;
const ARROW = '<div class="arrow">→</div>';
const chipFor = (src) => (src || "").startsWith("llm:") ? `<span class="chip ai" title="${esc(src)}">AI-PHRASED</span>` : '<span class="chip tpl">TEMPLATE</span>';

async function selectEv(id) {
  selectedEv = id;
  $("timeline").querySelectorAll(".dot").forEach((d) => d.classList.toggle("sel", d.dataset.ev === id));
  const e = await get(`/evidence/${id}`);
  flowSummary = await get(`/summary/${id}?llm=false`).catch(() => null);   // template at once
  drawFlow(e);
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
  } else {
    steps.push(step(esc(e.kind), `<div class="act">${esc(o.action || o.label || "")}</div>${esc(o.reason || "")}`));
  }
  const sm = flowSummary;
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

// ---------- D8: model cards (labels only; no metric numbers by default, S-27)
async function renderModels() {
  const m = await get("/models");
  $("models").innerHTML = m.models.map((c) => `<div class="mcard"><h3>${esc(c.id)} · ${esc(c.name)} <span class="lab ${esc(c.status.split(" ")[0])}">${esc(c.status)}</span></h3>
    <div>${esc(c.purpose)}</div><div class="small"><b>Input:</b> ${esc(c.input)}<br><b>Method:</b> ${esc(c.method)}${c.data ? `<br><b>Data:</b> ${esc(c.data)}` : ""}
    <br><b>Version:</b> ${esc(c.version || "—")} · <b>last used:</b> ${esc(c.last_used || "—")}</div><div class="small cav">${esc(c.caveat)}</div></div>`).join("");
  const nl = m.nlp;
  $("nlp-chip").textContent = nl.enabled ? "summaries: AI-PHRASED" : "summaries: TEMPLATE";
}

async function renderChainChip() {   // S-32: server caches verify by chain head (≤ 30 s)
  const c = await get("/compliance/coverage");
  const v = c.chain;
  $("chain-chip").textContent = v.ok ? `chain: ${v.checked} intact` : `chain BROKEN at ${v.first_bad}`;
  $("chain-chip").className = "pill " + (v.ok ? "ok" : "bad");
  $("mspo").innerHTML = c.criteria.map((k) =>
    `<div class="c ${k.status === "evidenced" ? "ok" : ""}"><b>${esc(k.title)}</b><br>${k.records} records · ${k.status}<br><span class="muted">${esc(k.ref)}</span></div>`).join("");
}

// ---------- camera
function renderRipeness(r) {
  if (!r) return;
  $("cam-heat").src = r.heatmap_url + "?v=" + r.evidence_id;
  $("cam-heat").classList.toggle("hidden", !r.heatmap_url);
  $("cam-res").textContent = `${r.label} · ${(r.confidence * 100).toFixed(0)}%`;
  const ORDER = ["unripe", "underripe", "ripe", "overripe"];   // ripeness order, not alphabetical
  const rank = (k) => { const i = ORDER.indexOf(k); return i < 0 ? 99 : i; };
  const probs = Object.entries(r.probs).sort(([a], [b]) => rank(a) - rank(b));
  $("cam-probs").innerHTML = probs.map(([k, v]) =>
    `<div class="bar"><span>${esc(k)}</span><div class="track"><div class="fill" style="width:${(v * 100).toFixed(0)}%"></div></div><span>${(v * 100).toFixed(0)}%</span></div>`).join("");
  $("cam-exp").textContent = r.explanation;
  $("cam-adv").textContent = "Harvest advice (rule-based schedule): " + r.harvest_advice;
  $("cam-model").textContent = `${r.model_version} · ${r.evidence_id} · ${r.created_at}`;
  if (lastRipenessEv && r.evidence_id !== lastRipenessEv) $("cam-msg").textContent = "New result received.";
  lastRipenessEv = r.evidence_id;
}

$("capture").onclick = async () => {
  try {
    await post("/devices/cam-01/commands", { cmd: "capture" });
    $("cam-msg").textContent = "Capture requested — waiting for camera…";
  } catch (e) { $("cam-msg").textContent = "Failed: " + e.message; }
};

// ---------- reviews
document.querySelectorAll("[data-review]").forEach((b) => (b.onclick = async () => {
  if (!currentEv) return;
  const decision = b.dataset.review;
  const body = { decision, by: "agronomist", note: decision === "override" ? "field judgement" : "checked" };
  if (decision === "override") body.override_action = $("ovr-act").value;
  try { const r = await post(`/evidence/${currentEv}/review`, body); $("rec-review").textContent = `${decision} logged as ${r.evidence_id}`; }
  catch (e) { $("rec-review").textContent = "Failed: " + e.message; }
}));

// ---------- calibration
async function loadCal() {
  const dev = $("cal-dev").value;
  if (!dev) return;
  const c = await get(`/devices/${dev}/calibration`).catch(() => null);
  if (c) {
    $("cal-base").value = c.tds_baseline_ppm ?? "";
    $("cal-margin").value = c.tds_margin;
    $("cal-msg").textContent = c.tds_baseline_ppm ? `Baseline ${c.tds_baseline_ppm} ppm ±${Math.round(c.tds_margin * 100)}% (set ${c.updated_at})` : "Not calibrated — TDS rules skipped.";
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

// ---------- evidence + MSPO
async function renderEvidence() {
  const rows = await get(`/evidence?limit=25&non_ok=${$("ev-nonok").checked}`);
  $("ev-tbl").querySelector("tbody").innerHTML = rows.map((e) => {
    const o = e.record.output || {};
    const d = o.action || o.label || e.record.decision || "";
    const why = o.reason || o.explanation || "";
    return `<tr><td class="mono"><a href="${API}/evidence/${e.evidence_id}${TOKEN ? "?token=" + encodeURIComponent(TOKEN) : ""}" target="_blank">${e.evidence_id}</a></td><td>${e.created_at.slice(5, 19).replace("T", " ")}</td>
      <td>${esc(e.kind)}</td><td>${esc(e.block_id ?? "—")}</td><td class="wrap"><b>${esc(d)}</b> ${o.simulated ? '<span class="badge sim">SIM</span>' : ""} <span class="muted">${esc(why)}</span></td>
      <td class="small">${e.mspo.join(", ")}</td><td class="mono">${e.hash.slice(0, 10)}</td></tr>`;
  }).join("");
}
$("ev-nonok").onchange = renderEvidence;
$("verify").onclick = async () => {
  const v = await get("/evidence/verify");
  $("verify-msg").innerHTML = `<span class="${v.ok ? "ok-txt" : "bad-txt"}">${v.ok ? "✔" : "✘"} ${esc(v.message)}</span>`;
};
// ---------- harvest
async function renderHarvest() {
  const h = await get(`/harvest/plan?crew=${+$("crew").value || 30}`);
  if (!h.available) return;
  $("hv-sum").textContent = `${h.bunches_at_risk_total} bunches at risk · ${h.unassigned_harvesters} harvesters spare · ${h.method}`;
  $("hv-tbl").querySelector("tbody").innerHTML = h.blocks.map((b) =>
    `<tr><td>${esc(b.block_id)}</td><td>${b.ripe_bunches_est}</td><td>${Math.round(b.overripe_share * 100)}%</td><td>${b.harvester_days_needed}</td>
     <td>${b.assigned_harvesters}</td><td>${b.bunches_at_risk}</td><td class="st-${b.status}">${b.status}</td></tr>`).join("");
}
$("crew").onchange = renderHarvest;

// ---------- cascade
let cascadeLoaded = false;
async function renderCascade() {
  const c = await get("/screening");
  if (!c.available) return;
  cascadeLoaded = true;
  const s1 = c.stage1_satellite, s2 = c.stage2_drone, s3 = c.stage3_ground;
  $("sat-src").textContent = `${s1.source} · ${s1.flagged.length}/${s1.blocks_total} blocks below z ${s1.threshold_z}`;
  $("sat-flag").innerHTML = s1.flagged.map((b) => `<li>Block ${esc(b.block_id)}: NDVI z = ${b.ndvi_z}${b.ndvi != null ? ` (NDVI ${b.ndvi})` : ""} → drone survey</li>`).join("") || "<li>No anomalous blocks</li>";
  $("drone-src").textContent = s2.source ? `${s2.source} · block ${s2.block} · ${s2.palms_scored} palms scored` : "Drone screening not yet available";
  if (s2.image) { $("drone-img").src = s2.image; $("drone-img").classList.remove("hidden"); }
  $("drone-metrics").textContent = s2.metrics ? Object.entries(s2.metrics).map(([k, v]) => `${k}: ${v}`).join(" · ") : "";
  $("ground-note").textContent = s3.note;
  $("ground-list").innerHTML = s3.ranked.map((p) => `<li>${esc(p.palm_id)} — p=${p.p_ganoderma}${p.dist_to_confirmed_m != null ? `, ${p.dist_to_confirmed_m} m from confirmed case` : ""} → priority ${p.priority}</li>`).join("") || "<li class='muted'>No palms above threshold</li>";

  const sat = await get("/satellite");
  if (sat.available !== false && sat.blocks) {
    if (sat.image) { $("sat-img").src = sat.image; $("sat-img").classList.remove("hidden"); }
    const months = sat.months || [];
    const ser = sat.estate_ndvi || [];
    if (!ndviChart && months.length) {
      ndviChart = new Chart($("ndvi-chart"), { type: "line",
        data: { labels: months, datasets: [{ label: "Estate median NDVI", data: ser, borderColor: css("--brand"), pointRadius: 2, tension: 0.2 }] },
        options: { animation: false, maintainAspectRatio: false, plugins: { legend: { display: false } } } });
    }
  }
}

// ---------- main loop
async function tick() {
  try {
    const l = await get("/latest");
    $("conn").textContent = "live"; $("conn").className = "pill ok";
    $("mode").textContent = l.mode === "cloud" ? "CLOUD" : "LOCAL";
    $("clock").textContent = l.server_time.slice(11, 19) + " UTC · " + l.evidence_count + " evidence records";
    const devs = l.soil.map((s) => s.device_id);
    if (!soilDevice || !devs.includes(soilDevice)) soilDevice = devs.find((d) => d.startsWith("soilnode")) || devs[0];
    const calDevs = [...new Set([...devs, "soilnode-01"])];
    if ($("cal-dev").options.length !== calDevs.length) { $("cal-dev").innerHTML = calDevs.map((d) => `<option>${d}</option>`).join(""); loadCal(); }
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
    return changed;
  } catch (e) {
    $("conn").textContent = "offline"; $("conn").className = "pill bad";
    return false;
  }
}
let n = 0, lastCount = null;
if (TOKEN) {  // carry the token on links opened in new tabs (cloud mode protects reads)
  $("export").href += "?token=" + encodeURIComponent(TOKEN);
  document.querySelector('a[href="/harvester"]').href += "?token=" + encodeURIComponent(TOKEN);
}
// Polling budget (B1 = 1 vCPU; S-32): /latest every 2 s; timeline/evidence/charts only when evidence_count
// changes; chain chip + MSPO coverage at most every 30 s; model cards every 60 s; Verify on demand.
async function loop() {
  const changed = await tick().catch(() => false);
  if (changed) { renderEvidence().catch(() => {}); renderTimeline().catch(() => {}); }
  if (n % 15 === 0) { renderChainChip().catch(() => {}); renderHarvest().catch(() => {}); }
  if (n % 30 === 0) renderModels().catch(() => {});
  if (!cascadeLoaded && n % 5 === 0) renderCascade().catch(() => {});   // retry until the backend answers
  n++;
  setTimeout(loop, 2000);
}
get("/meta").then((m) => { META = m; }).catch(() => {}).finally(loop);
