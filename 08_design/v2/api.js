// SawitSense fetch layer: the ONLY place that talks to the backend.
// Live mode  = the same calls as the old src/static/app.js (/api/v1/..., X-Admin-Token from ?token=).
// Fixture mode (prototype default) = JSON captured from a local app run (fixtures/<state>/*.json, tools/capture_fixtures.py).
// Integration: serve this file from /static/ and set window.SAWIT_CONFIG = { live: true } (or open with ?live=1).
(() => {
  const qs = new URLSearchParams(location.search);
  const CFG = window.SAWIT_CONFIG || {};
  // dev check against a LOCAL app from the static server: ?live=1&api=http://127.0.0.1:8765 (CORS is open; local hosts only)
  // Integrated build (SAWIT_CONFIG.live): ?api= is ignored, so the admin token only ever goes to this page's origin.
  const ORIGIN = !CFG.live && /^https?:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(qs.get("api") || "") ? qs.get("api") : "";
  const LIVE = CFG.live ?? qs.get("live") === "1";
  const BASE = CFG.base || ORIGIN + "/api/v1";
  const TOKEN = qs.get("token") || "";
  const STATES = ["normal", "lime", "camera", "offline"];
  let state = STATES.includes(qs.get("state")) ? qs.get("state") : "normal";
  let offlineAt = state === "offline" ? Date.now() + 2500 : Infinity;   // "offline" = last data loads, then the link drops
  const dataState = () => (state === "offline" ? "lime" : state);
  const listeners = [];
  const localReviews = {};   // fixture mode: reviews made in the prototype, shown on the record

  const fname = (p) => p.replace(/\//g, "~").replace(/\?/g, "@").replace(/^~/, "") + ".json";
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const offline = () => Date.now() >= offlineAt;

  async function fixture(path) {
    await sleep(60 + Math.random() * 120);
    if (offline()) throw new TypeError("Failed to fetch");
    const r = await fetch(`fixtures/${dataState()}/${fname(path)}`, { cache: "no-store" });
    if (!r.ok) { const e = new Error(`404 ${path} (no fixture)`); e.status = 404; throw e; }
    return r.json();
  }

  async function fixtureGet(path) {
    const [p, q = ""] = path.split("?");
    const params = new URLSearchParams(q);
    if (p.startsWith("/summary/")) return fixture(`${p}?llm=false`);   // template only (no LLM key at capture)
    if (p === "/evidence") {   // client-side version of evidence.listing(limit, block_id, kind, non_ok)
      let rows = await fixture("/evidence?limit=200");
      if (params.get("block_id")) rows = rows.filter((e) => e.block_id === params.get("block_id"));
      if (params.get("kind")) rows = rows.filter((e) => e.kind === params.get("kind"));
      if (params.get("non_ok") === "true") rows = rows.filter((e) => !(e.kind === "soil_recommendation" && (e.record.output || {}).action === "ok"));
      return rows.slice(0, +(params.get("limit") || 50));
    }
    if (p === "/harvest/plan") {
      const c = Math.min(60, Math.max(5, Math.round((+params.get("crew") || 30) / 5) * 5));
      return fixture(`/harvest/plan?crew=${c}`);
    }
    const ev = /^\/evidence\/(ev_\d+)$/.exec(p);
    if (ev) { const e = await fixture(p); e.reviews = [...(e.reviews || []), ...(localReviews[ev[1]] || [])]; return e; }
    return fixture(path);
  }

  async function fixturePost(path, body) {
    await sleep(250 + Math.random() * 250);
    if (offline()) throw new TypeError("Failed to fetch");
    const rv = /^\/evidence\/(ev_\d+)\/review$/.exec(path);
    if (rv) {
      const rec = { evidence_id: "ev_9" + String(Date.now()).slice(-5), record: { ...body, target: rv[1] } };
      (localReviews[rv[1]] = localReviews[rv[1]] || []).push(rec);
      return { evidence_id: rec.evidence_id, target: rv[1], ...body };
    }
    if (/\/commands$/.test(path)) {   // camera capture: the recorded "camera" state arrives ~2 s later
      setTimeout(() => { if (state === "normal") setState("camera"); }, 2000);
      return { queued: true, id: 1, cmd: body.cmd };
    }
    if (path === "/infer/drone") {
      if (body.tile !== "d4-test-01") { const e = new Error("Prototype has a recorded detector result for D4 test tile 1 only"); e.status = 404; throw e; }
      const r = await fetch("fixtures/infer~drone.json"); return r.json();
    }
    if (/\/calibration$/.test(path)) return { tds_baseline_ppm: body.tds_baseline_ppm ?? 600, tds_margin: body.tds_margin ?? 0.3, updated_at: new Date().toISOString().slice(0, 19) + "Z", cal_id: "prototype" };
    const e = new Error("not in prototype"); e.status = 501; throw e;
  }

  async function liveGet(path) {
    const r = await fetch(BASE + path, { cache: "no-store", headers: TOKEN ? { "X-Admin-Token": TOKEN } : {} });
    if (!r.ok) { const e = new Error(`${r.status} ${path}`); e.status = r.status; throw e; }
    return r.json();
  }
  async function livePost(path, body) {
    const r = await fetch(BASE + path, { method: "POST", headers: { "Content-Type": "application/json", ...(TOKEN ? { "X-Admin-Token": TOKEN } : {}) }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) { const e = new Error(j.detail || j.reason || r.status); e.status = r.status; e.body = j; throw e; }
    return j;
  }

  function setState(s) {
    state = s; offlineAt = s === "offline" ? Date.now() : Infinity;
    listeners.forEach((f) => f(s));
  }

  const withTok = (u) => (TOKEN ? u + (u.includes("?") ? "&" : "?") + "token=" + encodeURIComponent(TOKEN) : u);
  window.SawitAPI = {
    live: LIVE, token: TOKEN, base: BASE,
    get: LIVE ? liveGet : fixtureGet,
    post: LIVE ? livePost : fixturePost,
    // image/heat-map/tile URLs returned by the API ("/static/...", "/media/...")
    asset: (u) => (!u ? "" : LIVE ? ORIGIN + u : "fixtures/assets" + u.split("?")[0]),
    // links opened in a new tab (audit pack, raw record, harvester view)
    link: (u) => (LIVE ? withTok(u.startsWith("/api/") ? ORIGIN + u : u) : u === "/harvester" ? "harvester.html" + location.search : u.startsWith(BASE + "/evidence/export") ? "#export-not-in-prototype" : u.startsWith(BASE) ? `fixtures/${dataState()}/${fname(u.slice(BASE.length))}` : u),
    states: STATES, get state() { return state; }, setState, onState: (f) => listeners.push(f),
  };
})();
