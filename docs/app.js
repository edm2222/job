/* Germany & Switzerland Physician Job Market Tracker — Frontend */

const CORAL = "#B4232A", CLAY = "#B84A39", SAGE = "#19695B",
      SLATE = "#506275", LINE = "#D5DFE9", DEEP = "#8C1D24",
      AMBER = "#9A5B06", TEAL = "#1C7373", PLUM = "#6D4C8A",
      STEEL = "#1B4D7A", MOSS = "#2B6E5C", SAND = "#8A6D2D",
      ROSE = "#9E3B62", INDIGO = "#3D4F8F", OLIVE = "#5C6E2E",
      OCEAN = "#23647E", STONE = "#526477", RUST = "#8C4227";

const CATS = [CORAL, STEEL, SAGE, AMBER, PLUM, TEAL, CLAY, SAND, MOSS, DEEP, ROSE, INDIGO, OLIVE, OCEAN, STONE, RUST];

const ROLE_COLOUR = {
  "internal medicine": STEEL,
  "family medicine": SAGE,
  "psychiatry": TEAL,
  "neurology": INDIGO,
  "pediatrics": MOSS,
  "dermatology": OCEAN,
  "occupational & rehab": OLIVE,
  "anesthesia & icu": CORAL,
  "general & visceral surgery": DEEP,
  "orthopedics & trauma": CLAY,
  "ob / gyn": ROSE,
  "ophthalmology": AMBER,
  "urology & ent": RUST,
  "radiology & nuclear": PLUM,
  "pathology & lab": SAND,
  "general / unspecified": STONE,
};
const rcol = (rf, i = 0) => ROLE_COLOUR[String(rf).toLowerCase()] || CATS[i % CATS.length];

const CLUSTER_LABEL = {
  conservative: "Conservative",
  surgical: "Surgical & Interventional",
  diagnostics: "Diagnostics & Lab",
  general: "General Physician",
};

const LEVEL_LABEL = {
  resident: "Resident (Assistenzarzt)",
  specialist: "Specialist (Facharzt)",
  attending: "Attending (Oberarzt / CdC)",
  chief: "Chief (Chefarzt)",
};
const LEVEL_SHORT = {
  resident: "Resident",
  specialist: "Specialist",
  attending: "Attending",
  chief: "Chief",
};
const LEVEL_ORDER = ["resident", "specialist", "attending", "chief"];

const SOURCE_LABEL = {
  direct_hospital: "Direct Hospital ATS",
  jobroom_ch: "Swiss Job-Room (SECO)",
  ba_de: "Bundesagentur für Arbeit (DE)",
};

const SIGNAL_LABEL = {
  part_time: "Part-time / Flexible %",
  permanent: "Permanent contract (CDI)",
  night_weekend_shifts: "Night / Weekend shifts",
  no_night_shifts: "No night shifts",
  telemedicine_remote: "Telemedicine / Remote",
  tarifvertrag: "Tariff contract (TV-Ärzte)",
  above_tariff: "Above-tariff pay",
  training_budget: "CME / Training budget",
  childcare: "Childcare / Kita / Crèche",
  housing_support: "Housing support",
  company_car: "Company car",
  full_residency_accreditation: "Full residency accreditation",
  research_teaching: "Research & teaching",
  approbation_fmh: "Approbation / FMH",
  german_c1_fsp: "German C1 / FSP",
  french_language: "French language",
  emergency_medicine: "Emergency medicine",
  intensive_care: "Intensive care (ICU)",
  palliative_care: "Palliative care",
  geriatrics: "Geriatrics",
  pain_medicine: "Pain medicine",
  cardiology: "Cardiology",
  oncology: "Oncology",
  gastroenterology: "Gastroenterology",
  diabetology: "Diabetology",
  ultrasound: "Ultrasound / Sonography",
  endoscopy: "Endoscopy",
  imaging_mri_ct: "MRI / CT imaging",
  minimally_invasive_robotics: "Laparoscopy / Robotics",
  outpatient_mvz: "Outpatient / MVZ",
  university_hospital: "University hospital",
};
const slab = k => SIGNAL_LABEL[k] || String(k).replace(/_/g, " ");

const ROMANDIE_CANTONS = new Set(["GE", "VD", "VS", "NE", "FR", "JU"]);
const CORDER = ["de", "ch"];
const CNAME = { de: "Germany", ch: "Switzerland" };
const CCOL = { de: STEEL, ch: CORAL };
const LAND_FILL = { de: "#F7FAFD", ch: "#FDF7F7" };
const CFLAG = {
  de: '<svg class="fl" viewBox="0 0 15 10" aria-hidden="true"><rect width="15" height="10" fill="#262626"/><rect y="3.4" width="15" height="6.6" fill="#CE2029"/><rect y="6.7" width="15" height="3.3" fill="#F0B637"/></svg>',
  ch: '<svg class="fl fl-ch" viewBox="0 0 10 10" aria-hidden="true"><rect width="10" height="10" fill="#D52B1E"/><rect x="4.1" y="2" width="1.8" height="6" fill="#FFFFFF"/><rect x="2" y="4.1" width="6" height="1.8" fill="#FFFFFF"/></svg>',
};

const CITY_DISPLAY = {
  muenchen: "München", koeln: "Köln", duesseldorf: "Düsseldorf", nuernberg: "Nürnberg",
  muenster: "Münster", wuerzburg: "Würzburg", tuebingen: "Tübingen", goettingen: "Göttingen",
  luebeck: "Lübeck", zuerich: "Zürich", geneve: "Genève", neuchatel: "Neuchâtel",
  delemont: "Delémont", saarbruecken: "Saarbrücken", osnabrueck: "Osnabrück",
  giessen: "Gießen", fuerth: "Fürth", guetersloh: "Gütersloh", buelach: "Bülach",
  "st. gallen": "St. Gallen", "st-imier": "St-Imier",
};
function niceCity(c) {
  if (!c) return "Unknown";
  if (CITY_DISPLAY[c]) return CITY_DISPLAY[c];
  return c.replace(/\b\w/g, m => m.toUpperCase());
}
function niceRole(r) {
  if (!r) return "";
  return r.replace(/\b\w/g, m => m.toUpperCase()).replace(/\bIcu\b/g, "ICU").replace(/\bEnt\b/g, "ENT").replace(/\bOb\b/g, "OB");
}
const esc = s => String(s ?? "").replace(/[&<>"']/g, m => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m]));
const fmt = n => Number(n || 0).toLocaleString("en-US");

Chart.defaults.font.family = "'Calibri', 'Carlito', 'Segoe UI', sans-serif";
Chart.defaults.color = "#3B4C5E";
Chart.defaults.borderColor = LINE;

function lambert(lon, lat) {
  const r = Math.PI / 180, l = (lon - 10.5) * r, p = lat * r, p0 = 51.2 * r;
  const k = Math.sqrt(2 / (1 + Math.sin(p0) * Math.sin(p) + Math.cos(p0) * Math.cos(p) * Math.cos(l)));
  const X = k * Math.cos(p) * Math.sin(l);
  const Y = k * (Math.cos(p0) * Math.sin(p) - Math.sin(p0) * Math.cos(p) * Math.cos(l));
  return [+(4382.009 * X + 250.268).toFixed(1), +(-4382.009 * Y + 306.543).toFixed(1)];
}

async function loadJSON(file) {
  const r = await fetch(`data/${file}?t=${Date.now()}`);
  if (!r.ok) throw new Error(`Failed to load ${file}`);
  return r.json();
}

const state = {
  meta: null,
  summary: null,
  countries: [],
  cities: [],
  cityRoles: [],
  cityCoords: {},
  roles: [],
  skills: [],
  skillByRole: [],
  postings: [],
  sources: [],
  hospitals: [],
  newDaily: [],
  // Postings browser state
  pQuery: "",
  pRole: "",
  pCountry: "",
  pCity: "",
  pLevel: "",
  pSource: "",
  pSort: "new",
  pSignals: new Set(),
  pPage: 1,
};

function drillToPostings({ role = "", country = "", city = "", level = "", source = "" } = {}) {
  state.pRole = role;
  state.pCountry = country;
  state.pCity = city;
  state.pLevel = level;
  state.pSource = source;
  state.pPage = 1;
  document.getElementById("pfam").value = role;
  document.getElementById("pctry").value = country;
  rebuildCityDropdown();
  document.getElementById("pcity").value = city;
  document.getElementById("psen").value = level;
  document.getElementById("psrc").value = source;
  renderPostings();
  document.getElementById("postings-section").scrollIntoView({ behavior: "smooth" });
}

/* ---------------- 1. Overview KPIs & Country Cards ---------------- */
function renderOverview() {
  const m = state.meta;
  const s = state.summary[0] || {};
  document.getElementById("kpi-when").textContent = m.updated || "-";
  document.getElementById("kpi").innerHTML = `
    <div class="kpi-cell">
      <b>${fmt(m.live_postings)}</b>
      <span class="lab"><i class="dot" style="background:${STEEL}"></i>Live physician postings</span>
      <span class="sub2">Germany &amp; Switzerland</span>
    </div>
    <div class="kpi-cell">
      <b>${fmt(m.employers)}</b>
      <span class="lab"><i class="dot" style="background:${CORAL}"></i>Hospitals &amp; employers</span>
      <span class="sub2">${fmt(m.romandie_postings)} in Romandie (FR-CH)</span>
    </div>
    <div class="kpi-cell">
      <b>${m.median_age_days} d</b>
      <span class="lab"><i class="dot" style="background:${AMBER}"></i>Median days open</span>
      <span class="sub2">mean ${m.avg_age_days} d &middot; ${m.pct_over_60d}% &gt;60d</span>
    </div>
    <div class="kpi-cell">
      <b>${s.pct_part_time ?? 0}%</b>
      <span class="lab"><i class="dot" style="background:${SAGE}"></i>Part-time / flexible</span>
      <span class="sub2">${s.pct_agency ?? 0}% via recruiting agencies</span>
    </div>`;

  const total = m.live_postings || 1;
  document.getElementById("ctrycards").innerHTML = state.countries.map(c => {
    const share = (100 * c.n_postings / total).toFixed(1);
    const extra = c.country === "ch"
      ? `<dt>French-speaking (Romandie)</dt><dd>${fmt(m.romandie_postings)} (${(100 * m.romandie_postings / Math.max(c.n_postings, 1)).toFixed(1)}%)</dd>`
      : `<dt>Recruiting agencies</dt><dd>${c.pct_agency}%</dd>`;
    return `
      <div class="cc">
        <div class="cc-head">
          <h4>${CFLAG[c.country] || ""}${CNAME[c.country] || c.country.toUpperCase()}</h4>
          <span class="n">${fmt(c.n_postings)}</span>
        </div>
        <p class="sub">${share}% of tracked market &middot; ${fmt(c.employers)} employers</p>
        <dl>
          <dt>Median / Avg days open</dt><dd>${c.median_age_days} d / ${c.avg_age_days} d</dd>
          <dt>Open &gt; 60 days</dt><dd>${c.pct_over_60d}%</dd>
          <dt>Resident (Assistenzarzt) share</dt><dd>${c.pct_resident}%</dd>
          <dt>Part-time / flexible</dt><dd>${c.pct_part_time}%</dd>
          ${extra}
        </dl>
      </div>`;
  }).join("");
}

/* ---------------- 2. Interactive DE + CH Map ---------------- */
function initMap() {
  const svg = document.getElementById("map");
  const pick = document.getElementById("rolepick");
  const tip = document.getElementById("maptip");
  const ns = "http://www.w3.org/2000/svg";
  const el = (tag, attrs, parent) => {
    const e = document.createElementNS(ns, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e);
    return e;
  };

  svg.setAttribute("viewBox", `0 0 ${MAP.w} ${MAP.h}`);
  const base = el("g", { class: "base" });
  MAP.land.filter(l => !l.c).forEach(l => el("path", { d: l.d, class: "nb" }, base));
  MAP.land.filter(l => l.c).forEach(l => el("path", { d: l.d, class: "dach", fill: LAND_FILL[l.c] }, base));
  el("path", { d: MAP.lakes, class: "lake" }, base);
  CORDER.forEach(c => {
    const t = el("text", { class: "clab", x: MAP.lab[c][0], y: MAP.lab[c][1], "text-anchor": "middle" }, base);
    t.textContent = CNAME[c].toUpperCase();
  });

  // Group city_role_breakdown by role
  const byRole = {};
  state.cityRoles.forEach(r => {
    if (!byRole[r.role_family]) byRole[r.role_family] = [];
    byRole[r.role_family].push(r);
  });

  const roleTotals = Object.entries(byRole)
    .map(([rf, rows]) => [rf, rows.reduce((a, x) => a + x.n_postings, 0)])
    .sort((a, b) => b[1] - a[1]);

  let currentRole = "All specialties";
  let mapMode = "bubbles";

  const pills = ["All specialties", ...roleTotals.map(x => x[0])];
  pick.innerHTML = pills.map((r, i) =>
    `<button type="button" data-role="${esc(r)}" aria-pressed="${i === 0 ? "true" : "false"}">${esc(i === 0 ? r : niceRole(r))}</button>`
  ).join("");

  pick.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    currentRole = b.dataset.role;
    pick.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    drawMap();
  });

  document.getElementById("mapmode").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    mapMode = b.dataset.mode;
    document.querySelectorAll("#mapmode button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    document.getElementById("leg-bubbles").hidden = mapMode !== "bubbles";
    document.getElementById("leg-heat").hidden = mapMode !== "heat";
    drawMap();
  });

  function drawMap() {
    svg.querySelectorAll(".bub,.lbl,.heat").forEach(n => n.remove());
    const rows = currentRole === "All specialties" ? state.cities : (byRole[currentRole] || []);
    const valid = rows.filter(r => r.city && r.city !== "unknown");

    // Country totals bar
    const totByC = { de: 0, ch: 0 };
    rows.forEach(r => { if (totByC[r.country] !== undefined) totByC[r.country] += r.n_postings; });
    const grand = totByC.de + totByC.ch;
    document.getElementById("ctrytot").innerHTML = `
      <span class="c tot"><b>${fmt(grand)}</b><u>Total</u></span>
      <span class="c"><i style="background:${STEEL}"></i><b>${fmt(totByC.de)}</b><u>Germany</u><s>${grand ? (100 * totByC.de / grand).toFixed(1) : 0}%</s></span>
      <span class="c"><i style="background:${CORAL}"></i><b>${fmt(totByC.ch)}</b><u>Switzerland</u><s>${grand ? (100 * totByC.ch / grand).toFixed(1) : 0}%</s></span>`;

    // Top 18 cities table
    const topCities = [...valid].sort((a, b) => b.n_postings - a.n_postings).slice(0, 18);
    const maxN = topCities[0] ? topCities[0].n_postings : 1;
    document.getElementById("cityrank").innerHTML = topCities.map(r => `
      <tr class="drill" data-city="${esc(r.city)}" data-ctry="${esc(r.country)}">
        <td>${CFLAG[r.country] || ""}${esc(niceCity(r.city))}</td>
        <td class="barcell"><span class="b" style="width:${Math.max(4, 100 * r.n_postings / maxN)}%;background:${CCOL[r.country]}"></span></td>
        <td class="num">${fmt(r.n_postings)}</td>
        <td class="num">${r.avg_age_days}</td>
      </tr>`).join("");

    document.querySelectorAll("#cityrank tr.drill").forEach(tr => {
      tr.addEventListener("click", () => {
        drillToPostings({
          role: currentRole === "All specialties" ? "" : currentRole,
          country: tr.dataset.ctry,
          city: tr.dataset.city,
        });
      });
    });

    // Plot cities with coordinates
    const plotted = [];
    valid.forEach(r => {
      const ll = state.cityCoords[`${r.country}:${r.city}`];
      if (!ll) return;
      const [x, y] = lambert(ll[1], ll[0]);
      if (x >= 0 && x <= MAP.w && y >= 0 && y <= MAP.h) {
        plotted.push({ ...r, x, y });
      }
    });

    plotted.sort((a, b) => b.n_postings - a.n_postings);
    const maxPlot = plotted[0] ? plotted[0].n_postings : 1;

    if (mapMode === "heat") {
      // Soft radial heat circles
      plotted.forEach(p => {
        const intensity = Math.sqrt(p.n_postings / maxPlot);
        const rad = 10 + intensity * 30;
        const fill = intensity > 0.6 ? "#9E1F25" : intensity > 0.35 ? "#C95B48" : intensity > 0.18 ? "#2C679B" : "#7BA4C7";
        el("circle", {
          cx: p.x, cy: p.y, r: rad.toFixed(1),
          class: "heat", fill, "fill-opacity": (0.18 + intensity * 0.35).toFixed(2),
          style: "pointer-events:none",
        });
      });
    }

    plotted.forEach(p => {
      const r = mapMode === "heat" ? 3.5 : (2.8 + Math.sqrt(p.n_postings / maxPlot) * 18);
      const c = el("circle", {
        cx: p.x, cy: p.y, r: r.toFixed(1),
        class: "bub",
        fill: CCOL[p.country] || CORAL,
        "fill-opacity": mapMode === "heat" ? "0.65" : "0.72",
      });
      c.addEventListener("mousemove", ev => {
        tip.innerHTML = `<b>${esc(niceCity(p.city))} (${p.country.toUpperCase()})</b>
          <em>${fmt(p.n_postings)} postings</em><br>
          Avg age: ${p.avg_age_days} d &middot; Resident: ${p.pct_resident}%`;
        tip.style.left = (ev.clientX + 14) + "px";
        tip.style.top = (ev.clientY - 12) + "px";
        tip.style.opacity = "1";
      });
      c.addEventListener("mouseleave", () => { tip.style.opacity = "0"; });
      c.addEventListener("click", () => {
        drillToPostings({
          role: currentRole === "All specialties" ? "" : currentRole,
          country: p.country,
          city: p.city,
        });
      });
    });

    // Label top cities without overlap
    const labeled = [];
    plotted.slice(0, 14).forEach(p => {
      if (labeled.some(o => Math.hypot(o.x - p.x, o.y - p.y) < 34)) return;
      labeled.push(p);
      const lx = Math.max(36, Math.min(MAP.w - 36, p.x));
      const t = el("text", { x: lx, y: p.y - 6, class: "lbl", "text-anchor": "middle" });
      t.textContent = niceCity(p.city);
    });
  }

  drawMap();
}

/* ---------------- 3. Postings Browser ---------------- */
function rebuildCityDropdown() {
  const sel = document.getElementById("pcity");
  const cur = sel.value;
  const counts = {};
  state.postings.forEach(p => {
    if (state.pCountry === "romandie") {
      if (!(p.country === "ch" && ROMANDIE_CANTONS.has(p.region))) return;
    } else if (state.pCountry && p.country !== state.pCountry) {
      return;
    }
    if (p.city && p.city !== "unknown") counts[p.city] = (counts[p.city] || 0) + 1;
  });
  const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);
  sel.innerHTML = `<option value="">All cities</option>` +
    sorted.map(([c, n]) => `<option value="${esc(c)}">${esc(niceCity(c))} (${n})</option>`).join("");
  if (counts[cur]) sel.value = cur;
}

function initPostingsBrowser() {
  // Specialty dropdown
  const roleCounts = {};
  state.postings.forEach(p => { roleCounts[p.role_family] = (roleCounts[p.role_family] || 0) + 1; });
  const rolesSorted = Object.entries(roleCounts).sort((a, b) => b[1] - a[1]);
  document.getElementById("pfam").innerHTML = `<option value="">All specialties</option>` +
    rolesSorted.map(([r, n]) => `<option value="${esc(r)}">${esc(niceRole(r))} (${n})</option>`).join("");

  // Country / Region dropdown (with dedicated Romandie option!)
  const deN = state.postings.filter(p => p.country === "de").length;
  const chN = state.postings.filter(p => p.country === "ch").length;
  const romN = state.postings.filter(p => p.country === "ch" && ROMANDIE_CANTONS.has(p.region)).length;
  document.getElementById("pctry").innerHTML = `
    <option value="">All (DE + CH)</option>
    <option value="de">Germany (${fmt(deN)})</option>
    <option value="ch">Switzerland (${fmt(chN)})</option>
    <option value="romandie">Switzerland — Romandie (${fmt(romN)})</option>`;

  // Career level dropdown
  document.getElementById("psen").innerHTML = `<option value="">All career levels</option>` +
    LEVEL_ORDER.map(l => `<option value="${l}">${LEVEL_LABEL[l]}</option>`).join("");

  // Source dropdown
  document.getElementById("psrc").innerHTML = `<option value="">All sources</option>` +
    state.sources.map(s => `<option value="${esc(s.source)}">${esc(s.label)} (${fmt(s.n_postings)})</option>`).join("");

  rebuildCityDropdown();

  // Signal chips
  let showAllChips = false;
  function renderChips() {
    const chips = showAllChips ? state.skills : state.skills.slice(0, 12);
    document.getElementById("pskillchips").innerHTML = chips.map(s => `
      <button type="button" data-sk="${esc(s.skill)}" aria-pressed="${state.pSignals.has(s.skill)}">
        ${esc(slab(s.skill))}<span class="n">${fmt(s.n_postings)}</span>
      </button>`).join("");
    document.getElementById("pskillmore").textContent = showAllChips ? "Show fewer signals" : `Show all ${state.skills.length} signals`;
    document.getElementById("pskillclear").hidden = state.pSignals.size === 0;
    const cnt = document.getElementById("pfiltercount");
    cnt.hidden = state.pSignals.size === 0;
    cnt.textContent = state.pSignals.size === 1 ? "1 signal" : `${state.pSignals.size} signals`;
  }

  document.getElementById("pskillchips").addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    const sk = b.dataset.sk;
    if (state.pSignals.has(sk)) state.pSignals.delete(sk); else state.pSignals.add(sk);
    state.pPage = 1;
    renderChips();
    renderPostings();
  });
  document.getElementById("pskillmore").addEventListener("click", () => { showAllChips = !showAllChips; renderChips(); });
  document.getElementById("pskillclear").addEventListener("click", () => { state.pSignals.clear(); state.pPage = 1; renderChips(); renderPostings(); });

  // Collapse signal panel toggle
  const tbtn = document.getElementById("pfiltertoggle");
  const tbody = document.getElementById("pfilterbody");
  tbtn.addEventListener("click", () => {
    const open = tbtn.getAttribute("aria-expanded") === "true";
    tbtn.setAttribute("aria-expanded", open ? "false" : "true");
    tbody.hidden = open;
    tbtn.querySelector(".xlabel").textContent = open ? "Show signal filters" : "Hide signal filters";
  });

  // Input listeners
  document.getElementById("pq").addEventListener("input", e => { state.pQuery = e.target.value.trim().toLowerCase(); state.pPage = 1; renderPostings(); });
  document.getElementById("pfam").addEventListener("change", e => { state.pRole = e.target.value; state.pPage = 1; renderPostings(); });
  document.getElementById("pctry").addEventListener("change", e => { state.pCountry = e.target.value; state.pCity = ""; rebuildCityDropdown(); state.pPage = 1; renderPostings(); });
  document.getElementById("pcity").addEventListener("change", e => { state.pCity = e.target.value; state.pPage = 1; renderPostings(); });
  document.getElementById("psen").addEventListener("change", e => { state.pLevel = e.target.value; state.pPage = 1; renderPostings(); });
  document.getElementById("psrc").addEventListener("change", e => { state.pSource = e.target.value; state.pPage = 1; renderPostings(); });
  document.getElementById("psort").addEventListener("change", e => { state.pSort = e.target.value; state.pPage = 1; renderPostings(); });
  document.getElementById("pclear").addEventListener("click", () => {
    state.pQuery = ""; state.pRole = ""; state.pCountry = ""; state.pCity = ""; state.pLevel = ""; state.pSource = ""; state.pSort = "new";
    state.pSignals.clear(); state.pPage = 1;
    document.getElementById("pq").value = "";
    document.getElementById("pfam").value = "";
    document.getElementById("pctry").value = "";
    rebuildCityDropdown();
    document.getElementById("pcity").value = "";
    document.getElementById("psen").value = "";
    document.getElementById("psrc").value = "";
    document.getElementById("psort").value = "new";
    renderChips();
    renderPostings();
  });

  renderChips();
  renderPostings();
}

function renderPostings() {
  const q = state.pQuery;
  const reqSigs = [...state.pSignals];
  let rows = state.postings.filter(p => {
    if (state.pRole && p.role_family !== state.pRole) return false;
    if (state.pCountry === "romandie") {
      if (!(p.country === "ch" && ROMANDIE_CANTONS.has(p.region))) return false;
    } else if (state.pCountry && p.country !== state.pCountry) return false;
    if (state.pCity && p.city !== state.pCity) return false;
    if (state.pLevel && p.seniority !== state.pLevel) return false;
    if (state.pSource && p.source !== state.pSource) return false;
    if (reqSigs.length && !reqSigs.some(s => p.skills.includes(s))) return false;
    if (q) {
      const hay = `${p.title} ${p.company} ${p.city} ${p.role_family} ${p.region} ${p.skills.join(" ")}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });

  rows.sort((a, b) => {
    if (reqSigs.length) {
      const ma = reqSigs.filter(s => a.skills.includes(s)).length;
      const mb = reqSigs.filter(s => b.skills.includes(s)).length;
      if (mb !== ma) return mb - ma;
    }
    return state.pSort === "old" ? b.age_days - a.age_days : a.age_days - b.age_days;
  });

  const perPage = 25;
  const totalPages = Math.max(1, Math.ceil(rows.length / perPage));
  state.pPage = Math.min(state.pPage, totalPages);
  const start = (state.pPage - 1) * perPage;
  const slice = rows.slice(start, start + perPage);

  document.getElementById("pcount").textContent =
    `Showing ${rows.length ? fmt(start + 1) : 0}–${fmt(start + slice.length)} of ${fmt(rows.length)} matching physician postings`;

  const tbody = document.getElementById("pbody");
  if (!slice.length) {
    tbody.innerHTML = `<tr><td colspan="6" class="empty">No postings match the current filters.</td></tr>`;
  } else {
    tbody.innerHTML = slice.map(p => {
      const srcCls = p.source === "direct_hospital" ? "src-direct" : p.source === "jobroom_ch" ? "src-jr" : "src-ba";
      const srcTxt = p.source === "direct_hospital" ? "Direct Hospital ATS" : p.source === "jobroom_ch" ? "Swiss Job-Room" : "BA Germany";
      const tags = (p.skills || []).slice(0, 6).map(s =>
        `<span class="tag${state.pSignals.has(s) ? " on" : ""}">${esc(slab(s))}</span>`
      ).join("");
      const locExtra = p.country === "ch" && p.region && p.region !== "unknown" ? ` (${esc(p.region)})` : "";
      return `<tr>
        <td>
          <a href="${esc(p.url)}" target="_blank" rel="noopener">${esc(p.title)}</a>
          <div class="tags">${tags}</div>
        </td>
        <td>
          <div>${esc(p.company)}</div>
          <span class="src-badge ${srcCls}">${srcTxt}</span>
        </td>
        <td>${CFLAG[p.country] || ""}${esc(niceCity(p.city))}${locExtra}</td>
        <td class="fam"><span class="dot" style="background:${rcol(p.role_family)}"></span>${esc(niceRole(p.role_family))}</td>
        <td>${esc(LEVEL_SHORT[p.seniority] || p.seniority)}</td>
        <td class="num${p.age_days > 60 ? " stale" : ""}">${p.age_days}</td>
      </tr>`;
    }).join("");
  }

  // Pagination
  const pag = document.getElementById("ppag");
  if (totalPages <= 1) { pag.innerHTML = ""; return; }
  const pages = [1];
  for (let i = Math.max(2, state.pPage - 2); i <= Math.min(totalPages - 1, state.pPage + 2); i++) pages.push(i);
  if (totalPages > 1) pages.push(totalPages);
  let html = `<button type="button" data-pg="${state.pPage - 1}" ${state.pPage === 1 ? "disabled" : ""}>&larr;</button>`;
  pages.forEach((pg, idx) => {
    if (idx > 0 && pg - pages[idx - 1] > 1) html += `<span class="gap">&hellip;</span>`;
    html += `<button type="button" data-pg="${pg}" ${pg === state.pPage ? 'aria-current="page"' : ""}>${pg}</button>`;
  });
  html += `<button type="button" data-pg="${state.pPage + 1}" ${state.pPage === totalPages ? "disabled" : ""}>&rarr;</button>`;
  pag.innerHTML = html;
  pag.querySelectorAll("button[data-pg]").forEach(b => {
    b.addEventListener("click", () => { state.pPage = Number(b.dataset.pg); renderPostings(); });
  });
}

/* ---------------- 4. Specialty Deep-Dive ("Each specialty up close") ---------------- */
function initSpecialtyDeepDive() {
  const counts = {};
  state.postings.forEach(p => { counts[p.role_family] = (counts[p.role_family] || 0) + 1; });
  const specs = Object.entries(counts).sort((a, b) => b[1] - a[1]).map(x => x[0]);
  let active = specs[0];

  const chipsEl = document.getElementById("rp-chips");
  chipsEl.innerHTML = specs.map(s =>
    `<button type="button" data-rf="${esc(s)}" aria-pressed="${s === active}">
      <i style="background:${rcol(s)}"></i>${esc(niceRole(s))} <span class="n">${fmt(counts[s])}</span>
    </button>`
  ).join("");

  chipsEl.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    active = b.dataset.rf;
    chipsEl.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    renderSpec(active);
  });

  function hbars(containerId, items, col, onClickItem) {
    const maxV = Math.max(...items.map(x => x.pct), 1);
    const el = document.getElementById(containerId);
    el.innerHTML = items.map(x => `
      <div class="hb-row${onClickItem ? " drill" : ""}" data-k="${esc(x.key || "")}" data-c="${esc(x.country || "")}" style="${onClickItem ? "cursor:pointer" : ""}">
        <span class="hb-l">${esc(x.label)}</span>
        <span class="hb-t"><span class="hb-f" style="width:${(100 * x.pct / maxV).toFixed(1)}%;background:${col}"></span></span>
        <span class="hb-v">${x.val}</span>
      </div>`).join("") || `<p class="fine">Not enough data.</p>`;
    if (onClickItem) {
      el.querySelectorAll(".hb-row").forEach(row => row.addEventListener("click", () => onClickItem(row.dataset)));
    }
  }

  function renderSpec(rf) {
    const sub = state.postings.filter(p => p.role_family === rf);
    const col = rcol(rf);
    const cluster = sub[0] ? CLUSTER_LABEL[sub[0].role_group] || sub[0].role_group : "";
    const avgAge = (sub.reduce((a, x) => a + x.age_days, 0) / Math.max(sub.length, 1)).toFixed(1);
    const emps = new Set(sub.map(x => x.company.toLowerCase())).size;
    const ptPct = (100 * sub.filter(x => x.skills.includes("part_time")).length / Math.max(sub.length, 1)).toFixed(1);

    document.getElementById("rp-tag").textContent = cluster;
    document.getElementById("rp-tag").style.background = col + "22";
    document.getElementById("rp-tag").style.color = col;
    document.getElementById("rp-name").textContent = niceRole(rf);
    const goBtn = document.getElementById("rp-posts");
    goBtn.textContent = `Browse all ${fmt(sub.length)} postings →`;
    goBtn.onclick = () => drillToPostings({ role: rf });
    document.getElementById("rp-sum").textContent =
      `${fmt(sub.length)} live postings (${(100 * sub.length / state.postings.length).toFixed(1)}% of market) across ${fmt(emps)} hospitals & employers.`;

    document.getElementById("rp-kpis").innerHTML = `
      <div class="rp-kpi"><b>${fmt(sub.length)}</b><span>Live postings</span></div>
      <div class="rp-kpi"><b>${fmt(emps)}</b><span>Employers</span></div>
      <div class="rp-kpi"><b>${avgAge} d</b><span>Avg days open</span></div>
      <div class="rp-kpi"><b>${ptPct}%</b><span>Part-time / flexible</span></div>`;

    // Top cities
    const cMap = {};
    sub.forEach(p => {
      if (p.city === "unknown") return;
      const k = `${p.country}|${p.city}`;
      cMap[k] = (cMap[k] || 0) + 1;
    });
    const topC = Object.entries(cMap).sort((a, b) => b[1] - a[1]).slice(0, 7).map(([k, n]) => {
      const [ctry, city] = k.split("|");
      return { label: `${niceCity(city)} (${ctry.toUpperCase()})`, pct: 100 * n / sub.length, val: fmt(n), key: city, country: ctry };
    });
    document.getElementById("rp-where-sub").textContent = `Top locations for ${niceRole(rf)}`;
    hbars("rp-where", topC, col, d => drillToPostings({ role: rf, country: d.c, city: d.k }));

    // Career levels
    const lItems = LEVEL_ORDER.map(l => {
      const n = sub.filter(p => p.seniority === l).length;
      const pct = 100 * n / Math.max(sub.length, 1);
      return { label: LEVEL_SHORT[l], pct, val: `${pct.toFixed(0)}%` };
    });
    hbars("rp-sen", lItems, col);

    // Country split
    const cItems = CORDER.map(c => {
      const n = sub.filter(p => p.country === c).length;
      const pct = 100 * n / Math.max(sub.length, 1);
      return { label: CNAME[c], pct, val: `${pct.toFixed(0)}% (${n})` };
    });
    hbars("rp-ctry", cItems, col);

    // Top signals
    const sRows = state.skillByRole.filter(x => x.role_family === rf).slice(0, 8).map(x => ({
      label: slab(x.skill), pct: x.pct_role_postings, val: `${x.pct_role_postings}%`,
    }));
    hbars("rp-skills", sRows, STEEL);
  }

  renderSpec(active);
}

/* ---------------- 5. Major Hospitals Directory ---------------- */
function initHospitalsDirectory() {
  const grid = document.getElementById("hgrid");
  const filt = document.getElementById("hfilt");
  let mode = "all";

  function render() {
    const items = state.hospitals.filter(h => {
      if (mode === "romandie") return h.country === "ch" && ROMANDIE_CANTONS.has(h.region);
      if (mode === "ch") return h.country === "ch";
      if (mode === "de") return h.country === "de";
      return true;
    });
    grid.innerHTML = items.map(h => {
      const isDirect = h.connector === "smartrecruiters";
      const badge = isDirect
        ? `<span class="src-badge src-direct">Direct ATS API</span>`
        : `<span class="src-badge ${h.country === "ch" ? "src-jr" : "src-ba"}">${h.country === "ch" ? "Via Swiss Job-Room" : "Via BA Germany"}</span>`;
      return `
        <div class="hcard">
          <div class="hcard-top">
            <h4>${CFLAG[h.country] || ""}${esc(h.name)}</h4>
          </div>
          <div class="hmeta">
            <span>${esc(niceCity(h.city))} (${esc(h.region)})</span>
            ${badge}
          </div>
          <div class="hfoot">
            <span><strong>${fmt(h.live_postings)}</strong> live matched</span>
            <a href="${esc(h.career_url)}" target="_blank" rel="noopener">Career portal &rarr;</a>
          </div>
        </div>`;
    }).join("");
  }

  filt.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    mode = b.dataset.hf;
    filt.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    render();
  });

  render();
}

/* ---------------- 6. Signals Chart ---------------- */
let sigChart = null;
function initSignalsChart() {
  const pick = document.getElementById("srpick");
  const counts = {};
  state.postings.forEach(p => { counts[p.role_family] = (counts[p.role_family] || 0) + 1; });
  const specs = ["All specialties", ...Object.entries(counts).sort((a, b) => b[1] - a[1]).map(x => x[0])];

  pick.innerHTML = specs.map((s, i) =>
    `<button type="button" data-rf="${esc(s)}" aria-pressed="${i === 0}">${esc(i === 0 ? s : niceRole(s))}</button>`
  ).join("");

  function draw(rf) {
    let rows;
    if (rf === "All specialties") {
      rows = state.skills.slice(0, 15).map(s => ({ label: slab(s.skill), pct: s.pct_postings }));
    } else {
      rows = state.skillByRole.filter(x => x.role_family === rf).slice(0, 15)
        .map(s => ({ label: slab(s.skill), pct: s.pct_role_postings }));
    }
    const ctx = document.getElementById("skillrole").getContext("2d");
    if (sigChart) sigChart.destroy();
    sigChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: rows.map(r => r.label),
        datasets: [{
          label: "% of postings",
          data: rows.map(r => r.pct),
          backgroundColor: rf === "All specialties" ? STEEL : rcol(rf),
          borderRadius: 4,
        }],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: { x: { beginAtZero: true, ticks: { callback: v => v + "%" } } },
      },
    });
  }

  pick.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    pick.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    draw(b.dataset.rf);
  });

  draw("All specialties");
}

/* ---------------- 7. City Head-to-Head Comparator ---------------- */
let cmpChart = null;
function initCityComparator() {
  const eligible = state.cities.filter(c => c.city !== "unknown" && c.n_postings >= 3)
    .sort((a, b) => b.n_postings - a.n_postings);
  const selA = document.getElementById("cmpA");
  const selB = document.getElementById("cmpB");
  const selR = document.getElementById("cmpRole");

  const opts = eligible.map(c =>
    `<option value="${c.country}|${esc(c.city)}">${esc(niceCity(c.city))} (${c.country.toUpperCase()}, ${c.n_postings})</option>`
  ).join("");
  selA.innerHTML = opts;
  selB.innerHTML = opts;
  if (eligible.length > 1) {
    const berlin = eligible.find(c => c.city === "berlin");
    const geneve = eligible.find(c => c.city === "geneve") || eligible.find(c => c.country === "ch");
    if (berlin) selA.value = `${berlin.country}|${berlin.city}`;
    if (geneve) selB.value = `${geneve.country}|${geneve.city}`;
    else selB.selectedIndex = 1;
  }

  const specs = [...new Set(state.postings.map(p => p.role_family))].sort();
  selR.innerHTML = `<option value="">All specialties</option>` +
    specs.map(r => `<option value="${esc(r)}">${esc(niceRole(r))}</option>`).join("");

  function statsFor(val, rf) {
    const [ctry, city] = val.split("|");
    const sub = state.postings.filter(p => p.country === ctry && p.city === city && (!rf || p.role_family === rf));
    const n = sub.length;
    const avgAge = n ? +(sub.reduce((a, x) => a + x.age_days, 0) / n).toFixed(1) : 0;
    const pt = n ? +(100 * sub.filter(x => x.skills.includes("part_time")).length / n).toFixed(1) : 0;
    const res = n ? +(100 * sub.filter(x => x.seniority === "resident").length / n).toFixed(1) : 0;
    const perm = n ? +(100 * sub.filter(x => x.skills.includes("permanent")).length / n).toFixed(1) : 0;
    const direct = n ? +(100 * sub.filter(x => !x.is_agency).length / n).toFixed(1) : 0;
    return { label: `${niceCity(city)} (${ctry.toUpperCase()})`, n, avgAge, pt, res, perm, direct };
  }

  function draw() {
    const rf = selR.value;
    const a = statsFor(selA.value, rf);
    const b = statsFor(selB.value, rf);
    const maxN = Math.max(a.n, b.n, 1);

    const ctx = document.getElementById("citycmp").getContext("2d");
    if (cmpChart) cmpChart.destroy();
    cmpChart = new Chart(ctx, {
      type: "radar",
      data: {
        labels: ["Volume (rel.)", "Part-time %", "Resident %", "Permanent %", "Direct hospital %"],
        datasets: [
          {
            label: a.label,
            data: [100 * a.n / maxN, a.pt, a.res, a.perm, a.direct],
            borderColor: CORAL, backgroundColor: CORAL + "33", borderWidth: 2,
          },
          {
            label: b.label,
            data: [100 * b.n / maxN, b.pt, b.res, b.perm, b.direct],
            borderColor: SAGE, backgroundColor: SAGE + "33", borderWidth: 2,
          },
        ],
      },
      options: { responsive: true, scales: { r: { beginAtZero: true, max: 100 } } },
    });

    document.getElementById("cmptable").innerHTML = `
      <tr><th>Metric</th><th class="num">${esc(a.label)}</th><th class="num">${esc(b.label)}</th></tr>
      <tr><td>Live postings</td><td class="num">${fmt(a.n)}</td><td class="num">${fmt(b.n)}</td></tr>
      <tr><td>Avg days open</td><td class="num">${a.avgAge} d</td><td class="num">${b.avgAge} d</td></tr>
      <tr><td>Resident share</td><td class="num">${a.res}%</td><td class="num">${b.res}%</td></tr>
      <tr><td>Part-time / flexible</td><td class="num">${a.pt}%</td><td class="num">${b.pt}%</td></tr>
      <tr><td>Permanent contract</td><td class="num">${a.perm}%</td><td class="num">${b.perm}%</td></tr>
      <tr><td>Direct (non-agency)</td><td class="num">${a.direct}%</td><td class="num">${b.direct}%</td></tr>`;
  }

  selA.addEventListener("change", draw);
  selB.addEventListener("change", draw);
  selR.addEventListener("change", draw);
  draw();
}

/* ---------------- 8. New Postings Per Day ---------------- */
let npChart = null;
function initNewPostingsChart() {
  const pick = document.getElementById("npcountry");
  let activeC = "all";

  function draw() {
    const byDay = {};
    state.newDaily.forEach(r => {
      if (activeC !== "all" && r.country !== activeC) return;
      const d = r.created_date.slice(0, 10);
      byDay[d] = (byDay[d] || 0) + r.n;
    });
    const days = Object.keys(byDay).sort().slice(-60);
    const vals = days.map(d => byDay[d]);
    const roll7 = vals.map((_, i) => {
      const w = vals.slice(Math.max(0, i - 6), i + 1);
      return +(w.reduce((a, x) => a + x, 0) / w.length).toFixed(1);
    });

    const ctx = document.getElementById("npchart").getContext("2d");
    if (npChart) npChart.destroy();
    const col = activeC === "ch" ? CORAL : STEEL;
    npChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: days,
        datasets: [
          { label: "New postings", data: vals, backgroundColor: col + "66", borderColor: col, borderWidth: 1, borderRadius: 2 },
          { type: "line", label: "7-day average", data: roll7, borderColor: "#26241F", borderWidth: 2, pointRadius: 0, tension: 0.3 },
        ],
      },
      options: {
        responsive: true,
        scales: { y: { beginAtZero: true }, x: { ticks: { maxTicksLimit: 12 } } },
      },
    });
  }

  pick.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    activeC = b.dataset.c;
    pick.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
    draw();
  });

  draw();
}

/* ---------------- 9. Sources Summary ---------------- */
function renderSources() {
  document.getElementById("src-summary").innerHTML = `
    <div class="ctot">${state.sources.map(s => `
      <span class="c">
        <b>${fmt(s.n_postings)}</b>
        <u>${esc(s.label)}</u>
        <s>${s.pct}%</s>
      </span>`).join("")}
    </div>`;
}

/* ---------------- Bootstrap ---------------- */
async function boot() {
  try {
    const [
      meta, summary, countries, cities, cityRoles, cityCoords,
      roles, skills, skillByRole, postings, sources, hospitals, newDaily,
    ] = await Promise.all([
      loadJSON("meta.json"),
      loadJSON("market_summary.json"),
      loadJSON("country_breakdown.json"),
      loadJSON("city_breakdown.json"),
      loadJSON("city_role_breakdown.json"),
      loadJSON("city_coords.json"),
      loadJSON("role_breakdown.json"),
      loadJSON("skill_demand.json"),
      loadJSON("skill_by_role.json"),
      loadJSON("postings.json"),
      loadJSON("sources_breakdown.json"),
      loadJSON("hospitals_directory.json"),
      loadJSON("new_postings_daily.json"),
    ]);
    Object.assign(state, {
      meta, summary, countries, cities, cityRoles, cityCoords,
      roles, skills, skillByRole, postings, sources, hospitals, newDaily,
    });
    renderOverview();
    initMap();
    initPostingsBrowser();
    initSpecialtyDeepDive();
    initHospitalsDirectory();
    initSignalsChart();
    initCityComparator();
    initNewPostingsChart();
    renderSources();
  } catch (err) {
    console.error(err);
    document.getElementById("kpi-when").textContent = "Error loading data";
  }
}

boot();
