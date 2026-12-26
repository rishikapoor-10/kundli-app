/**
 * Nirayana Kundli Frontend Controller & Chart Visualizer
 * Implements SVG rendering for North and South Indian chart styles,
 * API requests, dynamic tabs, and export handlers.
 */

let CURRENT_DATA = null;

// Tab management
function switchTab(tabId) {
  document.querySelectorAll('.tab-link').forEach(btn => {
    btn.classList.remove('tab-active');
    btn.classList.add('text-slate-600');
  });
  const activeBtn = document.getElementById(`tab-${tabId}`);
  if (activeBtn) {
    activeBtn.classList.add('tab-active');
    activeBtn.classList.remove('text-slate-600');
  }

  document.querySelectorAll('.tab-content').forEach(sec => sec.classList.add('hidden'));
  const activeSec = document.getElementById(`section-${tabId}`);
  if (activeSec) {
    activeSec.classList.remove('hidden');
  }
}

// Convert decimal degrees to DMS string
function toDMS(deg, isLat = true) {
  const absolute = Math.abs(deg);
  const degrees = Math.floor(absolute);
  const minutesNotTruncated = (absolute - degrees) * 60;
  const minutes = Math.floor(minutesNotTruncated);
  const seconds = Math.floor((minutesNotTruncated - minutes) * 60);
  const dir = isLat ? (deg >= 0 ? "N" : "S") : (deg >= 0 ? "E" : "W");
  return `${degrees}° ${minutes}' ${seconds}" ${dir}`;
}

// Update coordinates DMS on input change
document.addEventListener("DOMContentLoaded", () => {
  const latInput = document.getElementById("input-lat");
  const lonInput = document.getElementById("input-lon");
  if (latInput && lonInput) {
    latInput.addEventListener("input", (e) => {
      document.getElementById("lat-dms").innerText = toDMS(parseFloat(e.target.value) || 0, true);
    });
    lonInput.addEventListener("input", (e) => {
      document.getElementById("lon-dms").innerText = toDMS(parseFloat(e.target.value) || 0, false);
    });
  }
  lucide.createIcons();
  // Allow auto-geocoding on Enter or blur in Place field
  const placeInput = document.getElementById("input-place");
  if (placeInput) {
    placeInput.addEventListener("change", () => autoLookupCity());
  }
  // Auto-calculate default chart on load
  submitBirthDetails();
});

// Auto-lookup city latitude/longitude/timezone
async function autoLookupCity() {
  const q = (document.getElementById("input-place").value || "").trim();
  const statusEl = document.getElementById("geocode-status");
  if (!q) return;
  statusEl.innerText = "Looking up coordinates...";
  try {
    const resp = await fetch(`/api/geocode?q=${encodeURIComponent(q)}`);
    if (!resp.ok) {
      statusEl.innerText = "City not found automatically — enter lat/lon manually.";
      return;
    }
    const res = await resp.json();
    if (res.status === "success" && res.data) {
      const d = res.data;
      document.getElementById("input-lat").value = d.latitude;
      document.getElementById("input-lon").value = d.longitude;
      document.getElementById("lat-dms").innerText = toDMS(d.latitude, true);
      document.getElementById("lon-dms").innerText = toDMS(d.longitude, false);
      const tzSelect = document.getElementById("input-tz");
      if (tzSelect && Array.from(tzSelect.options).some(o => o.value === d.timezone)) {
        tzSelect.value = d.timezone;
      }
      statusEl.innerText = `Matched: ${d.name} (${d.latitude}, ${d.longitude}) [${d.source}]`;
    }
  } catch (e) {
    statusEl.innerText = "Lookup unavailable — enter lat/lon manually.";
  }
}

// Submit form & call API
async function submitBirthDetails() {
  const payload = {
    name: document.getElementById("input-name").value,
    gender: document.getElementById("input-gender").value,
    dob: document.getElementById("input-dob").value,
    tob: document.getElementById("input-tob").value,
    place: document.getElementById("input-place").value,
    latitude: parseFloat(document.getElementById("input-lat").value),
    longitude: parseFloat(document.getElementById("input-lon").value),
    timezone: document.getElementById("input-tz").value,
    node_mode: document.getElementById("input-node-mode").value
  };

  try {
    const response = await fetch("/api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const result = await response.json();
    if (result.status === "success") {
      CURRENT_DATA = result.data;
      renderAllViews(CURRENT_DATA);
      switchTab("overview");
    } else {
      alert("Calculation error: " + (result.detail || "Unknown error"));
    }
  } catch (err) {
    console.error(err);
    alert("Connection error: " + err.message);
  }
}

// Render all tabs with calculated data
function renderAllViews(data) {
  renderOverview(data);
  renderD1Chart();
  renderSelectedVarga();
  renderHouseSystems(data);
  renderChandraKundli(data);
  renderPlanetaryTable(data);
  renderUpagrahasTable(data);
  renderDashaAndPredictions(data);
  renderYogas(data);
  renderHouseAnalysisTable(data);
  renderAuditDetails(data);
  lucide.createIcons();
}

// 7B. Vimshottari Dasha & 5-7 Year Predictive Blocks
function renderDashaAndPredictions(data) {
  const dasha = data.vimshottari_dasha;
  if (!dasha) return;

  const badge = document.getElementById("dasha-current-badge");
  if (badge) {
    badge.innerText = `Active: ${dasha.current_mahadasha} MD / ${dasha.current_antardasha} AD (${dasha.current_period_range})`;
  }
  const meta = document.getElementById("dasha-summary-meta");
  if (meta) {
    meta.innerText = `Birth Nakshatra: ${dasha.birth_nakshatra} (Lord: ${dasha.birth_nakshatra_lord}) • Balance at Birth: ${dasha.balance_at_birth_years} years • Reference Date: ${dasha.reference_date}`;
  }

  const blocksContainer = document.getElementById("dasha-blocks-container");
  if (blocksContainer && data.dasha_predictions) {
    blocksContainer.innerHTML = data.dasha_predictions.map(block => `
      <div class="border border-slate-200 rounded-lg overflow-hidden">
        <div class="bg-slate-900 text-white px-4 py-2 flex flex-wrap items-center justify-between gap-2">
          <span class="font-bold text-sm">Block: ${block.block}</span>
          <span class="text-[11px] text-amber-300 font-mono">${block.dasha_sequence}</span>
        </div>
        <div class="divide-y divide-slate-100">
          ${block.items.map(it => `
            <div class="px-4 py-2.5 grid grid-cols-1 md:grid-cols-4 gap-2 text-xs hover:bg-slate-50">
              <div class="font-bold text-slate-800">${it.area}</div>
              <div class="md:col-span-3 text-slate-700 leading-relaxed">${it.prediction}</div>
            </div>
          `).join("")}
        </div>
      </div>
    `).join("");
  }

  const mTable = document.getElementById("dasha-mahadasha-table");
  if (mTable && dasha.mahadashas) {
    mTable.innerHTML = dasha.mahadashas.map(m => `
      <tr class="${m.is_current ? 'bg-amber-50 font-semibold' : 'hover:bg-slate-50'}">
        <td class="py-2 px-3 text-slate-900">${m.lord}</td>
        <td class="py-2 px-3 font-mono">${m.start_date}</td>
        <td class="py-2 px-3 font-mono">${m.end_date}</td>
        <td class="py-2 px-3">${m.duration_years}</td>
        <td class="py-2 px-3">${m.is_current ? '<span class="bg-amber-200 text-amber-900 px-2 py-0.5 rounded text-[10px] font-bold">Active Now</span>' : '—'}</td>
      </tr>
    `).join("");
  }
}

// 7C. Yogas & Nabhasa Yogas
function renderYogas(data) {
  const grid = document.getElementById("yogas-grid");
  if (!grid || !data.yogas) return;
  if (data.yogas.length === 0) {
    grid.innerHTML = `<p class="text-xs text-slate-500">No major classical yogas flagged.</p>`;
    return;
  }
  grid.innerHTML = data.yogas.map(y => `
    <div class="p-3.5 rounded-lg border ${y.category.includes('Dosha') ? 'border-red-200 bg-red-50/40' : y.category.includes('Nabhasa') ? 'border-teal-200 bg-teal-50/40' : 'border-amber-200 bg-amber-50/40'}">
      <div class="flex items-center justify-between gap-2 mb-1">
        <span class="font-bold text-slate-900 text-sm">${y.name}</span>
        <span class="text-[10px] px-2 py-0.5 rounded-full font-semibold ${y.category.includes('Dosha') ? 'bg-red-100 text-red-800' : y.category.includes('Nabhasa') ? 'bg-teal-100 text-teal-800' : 'bg-amber-100 text-amber-900'}">${y.category}</span>
      </div>
      <div class="text-[11px] font-medium text-slate-600 mb-1">${y.planets}</div>
      <div class="text-xs text-slate-700 leading-snug">${y.effect}</div>
    </div>
  `).join("");
}

// 1. Overview cards
function renderOverview(data) {
  const cardsContainer = document.getElementById("overview-cards");
  const asc = data.ascendant;
  const sun = data.planets["Surya"];
  const moon = data.planets["Chandra"];
  const ayan = data.calculation_metadata.ayanamsha_deg;

  cardsContainer.innerHTML = `
    <div class="bg-white p-4 rounded-lg border border-slate-200 shadow-sm">
      <div class="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Nirayana Ascendant</div>
      <div class="text-base font-bold text-slate-800 mt-1">${asc.rashi_name}</div>
      <div class="text-xs text-amber-600 font-medium">${asc.degree_in_rashi.toFixed(2)}° • ${asc.nakshatra} (${asc.pada})</div>
      <div class="text-[10px] text-slate-400 mt-1">Lord: ${asc.rashi_lord}</div>
    </div>
    <div class="bg-white p-4 rounded-lg border border-slate-200 shadow-sm">
      <div class="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Moon Sign (Rashi)</div>
      <div class="text-base font-bold text-slate-800 mt-1">${moon.rashi_name}</div>
      <div class="text-xs text-teal-600 font-medium">${moon.degree_in_rashi.toFixed(2)}° • ${moon.nakshatra} (${moon.pada})</div>
      <div class="text-[10px] text-slate-400 mt-1">Lord: ${moon.rashi_lord}</div>
    </div>
    <div class="bg-white p-4 rounded-lg border border-slate-200 shadow-sm">
      <div class="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Sun Sign (Surya)</div>
      <div class="text-base font-bold text-slate-800 mt-1">${sun.rashi_name}</div>
      <div class="text-xs text-amber-600 font-medium">${sun.degree_in_rashi.toFixed(2)}° • ${sun.nakshatra} (${sun.pada})</div>
      <div class="text-[10px] text-slate-400 mt-1">Lord: ${sun.rashi_lord}</div>
    </div>
    <div class="bg-white p-4 rounded-lg border border-slate-200 shadow-sm">
      <div class="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">Ayanamsha & House System</div>
      <div class="text-base font-bold text-slate-800 mt-1">Lahiri: ${ayan.toFixed(4)}°</div>
      <div class="text-xs text-slate-600 font-medium">Placidus (Kacha Tables)</div>
      <div class="text-[10px] text-slate-400 mt-1">RAMC: ${data.ramc_details.ramc_deg_corrected.toFixed(2)}°</div>
    </div>
  `;

  // Overview preview chart
  renderNorthIndianSVG("overview-chart-preview", data.planets, data.ascendant.rashi_index, 260);

  // Overview planets summary table
  const tbody = document.getElementById("overview-planets-table");
  tbody.innerHTML = Object.values(data.planets).slice(0, 7).map(p => `
    <tr class="hover:bg-slate-50">
      <td class="py-1.5 px-3 font-semibold text-slate-800">${p.name}</td>
      <td class="py-1.5 px-3 font-mono">${p.nirayana_longitude.toFixed(2)}°</td>
      <td class="py-1.5 px-3">${p.rashi_name}</td>
      <td class="py-1.5 px-3">${p.nakshatra} (${p.pada})</td>
      <td class="py-1.5 px-3 font-medium text-amber-700">H${p.d1_house}</td>
      <td class="py-1.5 px-3 font-medium text-teal-700">B${p.bhava_chalit}</td>
    </tr>
  `).join("");

  // Synthesis summary
  document.getElementById("overview-synthesis-summary").innerText = 
    `Birth chart generated for ${data.birth_details.name} at ${data.birth_details.place}. ` +
    `Nirayana Ascendant rises in ${asc.rashi_name} ruled by ${asc.rashi_lord}. ` +
    `Chandra is situated in ${moon.rashi_name} (${moon.nakshatra} pada ${moon.pada}). ` +
    `Calculated under Lahiri Ayanamsha (${ayan.toFixed(4)}°) with Placidus house derivation according to the Rajesh R. Kacha Tables of Houses. ` +
    `All 9 divisional charts, Sripati Bhava Madhyas, Bhava Chalit, and 10 traditional Upagrahas have been accurately computed.`;
}

// 2. D1 Kundli Chart
function renderD1Chart() {
  if (!CURRENT_DATA) return;
  const style = document.getElementById("chart-style-selector").value;
  const containerId = "d1-chart-container";

  if (style === "north") {
    renderNorthIndianSVG(containerId, CURRENT_DATA.planets, CURRENT_DATA.ascendant.rashi_index, 380);
  } else {
    renderSouthIndianSVG(containerId, CURRENT_DATA.planets, CURRENT_DATA.ascendant.rashi_index, 380);
  }

  // Inspection panel
  const asc = CURRENT_DATA.ascendant;
  document.getElementById("d1-ascendant-detail").innerText = 
    `${asc.rashi_name} (${asc.degree_in_rashi.toFixed(4)}°), Nakshatra: ${asc.nakshatra} Pada ${asc.pada}, Lord: ${asc.rashi_lord}`;

  const inspContainer = document.getElementById("d1-planet-inspection");
  inspContainer.innerHTML = Object.values(CURRENT_DATA.planets).map(p => `
    <div class="p-2.5 bg-slate-50 rounded border border-slate-200/80 hover:border-amber-400 transition flex items-center justify-between">
      <div>
        <span class="font-bold text-slate-800 text-xs">${p.name}</span>
        <span class="text-[10px] ml-1.5 text-teal-700 font-medium">${p.dignity}</span>
        ${p.is_retrograde ? '<span class="text-[9px] bg-red-100 text-red-700 px-1 py-0.2 rounded ml-1 font-bold">R</span>' : ''}
        <div class="text-[10px] text-slate-500 mt-0.5">
          ${p.rashi_name} (${p.degree_in_rashi.toFixed(2)}°) • ${p.nakshatra} (${p.pada})
        </div>
      </div>
      <div class="text-right">
        <span class="text-[11px] font-bold text-amber-700">D1 H${p.d1_house}</span>
        <div class="text-[10px] text-slate-400">Bhava ${p.bhava_chalit}</div>
      </div>
    </div>
  `).join("");
}

// 3. Divisional Charts View
function renderSelectedVarga() {
  if (!CURRENT_DATA) return;
  const vargaCode = document.getElementById("varga-selector").value;
  const vargaData = CURRENT_DATA.divisional_charts[vargaCode];
  if (!vargaData) return;

  document.getElementById("varga-title").innerText = `${vargaCode} — ${vargaData.name} Chart`;
  document.getElementById("varga-details-header").innerText = `${vargaCode} (${vargaData.name}) Placements`;
  document.getElementById("varga-purpose-desc").innerText = `Traditional Focus: ${vargaData.purpose}`;

  // Build planetary positions in divisional chart format
  const divPlanets = {};
  for (const [pName, pInfo] of Object.entries(vargaData.placements)) {
    divPlanets[pName] = {
      name: pName,
      rashi_index: pInfo.sign_index,
      d1_house: pInfo.house,
      is_retrograde: CURRENT_DATA.planets[pName]?.is_retrograde
    };
  }

  renderNorthIndianSVG("varga-chart-container", divPlanets, vargaData.ascendant_sign_index, 360);

  // Table
  const tbody = document.getElementById("varga-table-body");
  tbody.innerHTML = Object.entries(vargaData.placements).map(([pName, pInfo]) => `
    <tr class="hover:bg-slate-50">
      <td class="py-2 px-3 font-semibold text-slate-800">${pName}</td>
      <td class="py-2 px-3 font-medium text-slate-700">${pInfo.sign_name}</td>
      <td class="py-2 px-3 font-bold text-amber-700">House ${pInfo.house}</td>
      <td class="py-2 px-3 font-mono text-slate-500">${pInfo.nirayana_lon.toFixed(2)}°</td>
    </tr>
  `).join("");
}

// 4. House Systems Table
function renderHouseSystems(data) {
  // Placidus table
  const placidusBody = document.getElementById("placidus-table-body");
  const say = data.house_cusps.sayana_cusps;
  const nir = data.house_cusps.nirayana_cusps;
  const rashiNames = [
    "Mesha (Aries)", "Vrishabha (Taurus)", "Mithuna (Gemini)", "Karka (Cancer)",
    "Simha (Leo)", "Kanya (Virgo)", "Tula (Libra)", "Vrishchika (Scorpio)",
    "Dhanu (Sagittarius)", "Makara (Capricorn)", "Kumbha (Aquarius)", "Meena (Pisces)"
  ];

  placidusBody.innerHTML = Array.from({ length: 12 }, (_, i) => i + 1).map(h => {
    const sVal = say[h] || say[String(h)] || 0;
    const nVal = nir[h] || nir[String(h)] || 0;
    const rIdx = Math.floor(nVal / 30);
    return `
      <tr class="hover:bg-slate-50">
        <td class="py-2 px-3 font-bold text-slate-800 whitespace-nowrap">Cusp ${h}</td>
        <td class="py-2 px-3 font-mono text-slate-600 whitespace-nowrap">${sVal.toFixed(2)}°</td>
        <td class="py-2 px-3 font-mono font-semibold text-amber-700 whitespace-nowrap">${nVal.toFixed(2)}°</td>
        <td class="py-2 px-3 text-slate-700 whitespace-nowrap">${rashiNames[rIdx]} ${(nVal % 30).toFixed(1)}°</td>
      </tr>
    `;
  }).join("");

  // Sripati table
  const sripatiBody = document.getElementById("sripati-table-body");
  const madhyas = data.sripati_houses.bhava_madhyas;
  const sandhis = data.sripati_houses.bhava_sandhis;

  sripatiBody.innerHTML = Array.from({ length: 12 }, (_, i) => i + 1).map(h => {
    const mVal = madhyas[h] || madhyas[String(h)] || 0;
    const sVal = sandhis[h] || sandhis[String(h)] || 0;
    const prevSandhi = sandhis[h === 1 ? 12 : h - 1] || 0;
    const span = ((sVal - prevSandhi + 360) % 360).toFixed(1);
    return `
      <tr class="hover:bg-slate-50">
        <td class="py-2 px-3 font-bold text-slate-800 whitespace-nowrap">Bhava ${h}</td>
        <td class="py-2 px-3 font-mono font-semibold text-teal-700 whitespace-nowrap">${mVal.toFixed(2)}°</td>
        <td class="py-2 px-3 font-mono text-slate-600 whitespace-nowrap">${sVal.toFixed(2)}°</td>
        <td class="py-2 px-3 text-slate-500 whitespace-nowrap">${span}°</td>
      </tr>
    `;
  }).join("");
}

// 5. Chandra Kundli
function renderChandraKundli(data) {
  const moon = data.planets["Chandra"];
  const moonRashiIdx = data.chandra_kundli.moon_rashi_index;

  // Build planets for Chandra chart
  const chandraPlanets = {};
  for (const [pName, pInfo] of Object.entries(data.chandra_kundli.placements)) {
    chandraPlanets[pName] = {
      name: pName,
      rashi_index: pInfo.rashi_index,
      d1_house: pInfo.house_from_moon,
      is_retrograde: data.planets[pName]?.is_retrograde
    };
  }

  renderNorthIndianSVG("chandra-chart-container", chandraPlanets, moonRashiIdx, 360);

  const tbody = document.getElementById("chandra-table-body");
  tbody.innerHTML = Object.entries(data.chandra_kundli.placements).map(([pName, pInfo]) => `
    <tr class="hover:bg-slate-50">
      <td class="py-2 px-3 font-semibold text-slate-800">${pName}</td>
      <td class="py-2 px-3 font-bold text-teal-700">House ${pInfo.house_from_moon} (from Moon)</td>
      <td class="py-2 px-3 text-slate-700">${data.planets[pName].rashi_name}</td>
      <td class="py-2 px-3 font-mono text-slate-500">${pInfo.longitude.toFixed(2)}°</td>
    </tr>
  `).join("");
}

// 6. Full Planetary Table
function renderPlanetaryTable(data) {
  const tbody = document.getElementById("full-planets-table-body");
  tbody.innerHTML = Object.values(data.planets).map(p => `
    <tr class="hover:bg-slate-50">
      <td class="py-2.5 px-3 font-bold text-slate-900">${p.name}</td>
      <td class="py-2.5 px-3 font-mono font-semibold text-amber-700">${p.nirayana_longitude.toFixed(4)}°</td>
      <td class="py-2.5 px-3 font-mono text-slate-500">${p.tropical_longitude.toFixed(4)}°</td>
      <td class="py-2.5 px-3 font-medium text-slate-800">${p.rashi_name}</td>
      <td class="py-2.5 px-3">${p.degree_in_rashi.toFixed(2)}°</td>
      <td class="py-2.5 px-3">${p.nakshatra} (Pada ${p.pada})</td>
      <td class="py-2.5 px-3">${p.nakshatra_lord}</td>
      <td class="py-2.5 px-3">${p.rashi_lord}</td>
      <td class="py-2.5 px-3 font-mono text-[11px]">${p.speed.toFixed(3)}°/d</td>
      <td class="py-2.5 px-3">
        ${p.is_retrograde ? '<span class="bg-red-100 text-red-700 px-1.5 py-0.5 rounded text-[10px] font-bold">Retrograde</span>' : '<span class="text-slate-500 text-[10px]">Direct</span>'}
      </td>
      <td class="py-2.5 px-3 font-bold text-amber-800">H${p.d1_house}</td>
      <td class="py-2.5 px-3 font-bold text-teal-800">Bhava ${p.bhava_chalit}</td>
      <td class="py-2.5 px-3 font-medium text-xs ${p.dignity.includes('Exalted') ? 'text-amber-600 font-bold' : p.dignity.includes('Debilitated') ? 'text-red-600 font-bold' : 'text-slate-600'}">${p.dignity}</td>
    </tr>
  `).join("");
}

// 7. Upagrahas Table
function renderUpagrahasTable(data) {
  const tbody = document.getElementById("upagrahas-table-body");
  tbody.innerHTML = Object.values(data.upagrahas).map(u => `
    <tr class="hover:bg-slate-50">
      <td class="py-2.5 px-3 font-bold text-slate-900">${u.name}</td>
      <td class="py-2.5 px-3 text-[11px] text-slate-500">${u.category}</td>
      <td class="py-2.5 px-3 font-mono font-semibold text-amber-700">${u.longitude.toFixed(2)}°</td>
      <td class="py-2.5 px-3 font-medium text-slate-800">${u.rashi_name}</td>
      <td class="py-2.5 px-3">${u.degree_in_rashi.toFixed(2)}°</td>
      <td class="py-2.5 px-3">${u.nakshatra} (${u.pada})</td>
      <td class="py-2.5 px-3 font-bold text-teal-800">House ${u.house}</td>
      <td class="py-2.5 px-3 font-mono text-[11px] text-slate-600">${u.formula}</td>
      <td class="py-2.5 px-3 text-xs text-slate-700 leading-snug">${u.significance}</td>
    </tr>
  `).join("");
}

// 8. House Analysis Table (MANDATORY 8 COLUMNS, REMEDIES IS THE LAST COLUMN)
function renderHouseAnalysisTable(data) {
  const tbody = document.getElementById("house-analysis-table-body");
  tbody.innerHTML = data.interpretation_report.map(row => `
    <tr class="hover:bg-slate-50/80 align-top">
      <td class="py-3 px-2.5 font-bold text-slate-900 border-r border-slate-100">${row.life_area}</td>
      <td class="py-3 px-2.5 text-xs text-slate-700 leading-relaxed border-r border-slate-100">${row.d1_analysis}</td>
      <td class="py-3 px-2.5 text-xs text-slate-700 leading-relaxed border-r border-slate-100">${row.d9_supporting_analysis}</td>
      <td class="py-3 px-2.5 text-xs text-slate-700 leading-relaxed border-r border-slate-100">${row.chandra_analysis}</td>
      <td class="py-3 px-2.5 text-xs text-slate-700 leading-relaxed border-r border-slate-100">${row.relevant_divisional_chart}</td>
      <td class="py-3 px-2.5 text-xs text-slate-700 leading-relaxed border-r border-slate-100">${row.upagraha_impact}</td>
      <td class="py-3 px-2.5 text-xs text-slate-800 font-medium leading-relaxed border-r border-slate-100">${row.overall_interpretation}</td>
      <td class="py-3 px-2.5 text-xs text-amber-900 font-medium leading-relaxed bg-amber-50/70 border-l border-amber-200">${row.recommendations_remedies}</td>
    </tr>
  `).join("");
}

// 9. Audit Details Panel
function renderAuditDetails(data) {
  const grid = document.getElementById("audit-details-grid");
  const meta = data.calculation_metadata;
  const ramc = data.ramc_details;
  const b = data.birth_details;

  grid.innerHTML = `
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Local Birth Date & Time</span>
      <span class="font-bold text-slate-800">${b.dob} ${b.tob} (${b.timezone})</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Universal Time (UT) & Julian Day</span>
      <span class="font-bold text-slate-800">${meta.ut_datetime} • JD: ${meta.jd_ut.toFixed(6)}</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Geographic Coordinates</span>
      <span class="font-bold text-slate-800">${toDMS(b.latitude, true)} • ${toDMS(b.longitude, false)}</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Sidereal Time & RAMC</span>
      <span class="font-bold text-slate-800">GST: ${ramc.gst_hours.toFixed(4)}h • RAMC: ${ramc.ramc_deg_corrected.toFixed(4)}°</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Correction Factor (Solar to Sidereal)</span>
      <span class="font-bold text-amber-700">${ramc.internal_correction_factor} (Preserved exact)</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Place Correction Factor</span>
      <span class="font-bold text-amber-700">${ramc.place_correction_factor} h/deg (Preserved exact)</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">Ayanamsha Mode & Value</span>
      <span class="font-bold text-slate-800">${meta.ayanamsha_mode}: ${meta.ayanamsha_deg.toFixed(6)}°</span>
    </div>
    <div class="p-3 bg-slate-50 rounded border border-slate-200">
      <span class="text-slate-500 font-semibold block mb-0.5">House Table Source & Coverage</span>
      <span class="font-bold text-slate-800">${meta.house_source} (${meta.coverage_status})</span>
    </div>
  `;
}

// --- SVG CHART RENDERERS ---

// 1. North Indian Diamond Chart (House-centric layout)
function renderNorthIndianSVG(containerId, planets, ascRashiIdx, size = 380) {
  const container = document.getElementById(containerId);
  if (!container) return;

  // Group planets by house (1 to 12)
  const houseOccupants = {};
  for (let h = 1; h <= 12; h++) houseOccupants[h] = [];
  for (const [pName, pData] of Object.entries(planets)) {
    const h = pData.d1_house || 1;
    if (houseOccupants[h]) houseOccupants[h].push(pData);
  }

  // Diamond house centers and Rashi numbers
  // House 1 is top central diamond: (size/2, size/4)
  const houseConfig = {
    1:  { cx: size * 0.50, cy: size * 0.25, rashiNumPos: { x: size * 0.50, y: size * 0.35 } },
    2:  { cx: size * 0.25, cy: size * 0.12, rashiNumPos: { x: size * 0.32, y: size * 0.20 } },
    3:  { cx: size * 0.12, cy: size * 0.25, rashiNumPos: { x: size * 0.20, y: size * 0.32 } },
    4:  { cx: size * 0.25, cy: size * 0.50, rashiNumPos: { x: size * 0.35, y: size * 0.50 } },
    5:  { cx: size * 0.12, cy: size * 0.75, rashiNumPos: { x: size * 0.20, y: size * 0.68 } },
    6:  { cx: size * 0.25, cy: size * 0.88, rashiNumPos: { x: size * 0.32, y: size * 0.80 } },
    7:  { cx: size * 0.50, cy: size * 0.75, rashiNumPos: { x: size * 0.50, y: size * 0.65 } },
    8:  { cx: size * 0.75, cy: size * 0.88, rashiNumPos: { x: size * 0.68, y: size * 0.80 } },
    9:  { cx: size * 0.88, cy: size * 0.75, rashiNumPos: { x: size * 0.80, y: size * 0.68 } },
    10: { cx: size * 0.75, cy: size * 0.50, rashiNumPos: { x: size * 0.65, y: size * 0.50 } },
    11: { cx: size * 0.88, cy: size * 0.25, rashiNumPos: { x: size * 0.80, y: size * 0.32 } },
    12: { cx: size * 0.75, cy: size * 0.12, rashiNumPos: { x: size * 0.68, y: size * 0.20 } }
  };

  let occupantsSVG = "";
  for (let h = 1; h <= 12; h++) {
    const cfg = houseConfig[h];
    const rashiNum = ((ascRashiIdx + h - 1) % 12) + 1;

    // Rashi number badge
    occupantsSVG += `<text x="${cfg.rashiNumPos.x}" y="${cfg.rashiNumPos.y}" class="kundli-hnum">${rashiNum}</text>`;

    // Planet labels stacked cleanly so multiple planets never overlap
    const pl = houseOccupants[h];
    if (pl && pl.length > 0) {
      const lineHeight = 13;
      const startY = cfg.cy - ((pl.length - 1) * lineHeight) / 2;
      pl.forEach((p, idx) => {
        const degStr = (p.degree_in_rashi !== undefined) ? ` ${Math.floor(p.degree_in_rashi)}°` : "";
        const label = `${p.name.substring(0, 2)}${p.is_retrograde ? '(R)' : ''}${degStr}`;
        occupantsSVG += `<text x="${cfg.cx}" y="${startY + idx * lineHeight}" class="kundli-planet" text-anchor="middle" dominant-baseline="middle">${label}</text>`;
      });
    }
  }

  container.innerHTML = `
    <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" class="border-2 border-slate-900 bg-white shadow-sm">
      <!-- Outer boundary -->
      <rect x="0" y="0" width="${size}" height="${size}" fill="#FFFDF9" stroke="#0F172A" stroke-width="2"/>
      
      <!-- Diagonals -->
      <line x1="0" y1="0" x2="${size}" y2="${size}" stroke="#0F172A" stroke-width="1.5"/>
      <line x1="${size}" y1="0" x2="0" y2="${size}" stroke="#0F172A" stroke-width="1.5"/>
      
      <!-- Inner Diamond -->
      <polygon points="${size/2},0 ${size},${size/2} ${size/2},${size} 0,${size/2}" fill="none" stroke="#0F172A" stroke-width="1.5"/>
      
      <!-- House contents -->
      ${occupantsSVG}
    </svg>
  `;
}

// 2. South Indian Box Chart (Zodiac-fixed layout)
function renderSouthIndianSVG(containerId, planets, ascRashiIdx, size = 380) {
  const container = document.getElementById(containerId);
  if (!container) return;

  // 4x4 grid outer boxes (12 outer boundary signs, Pisces at top left box (0,0))
  // Signs: 11 (Meena), 0 (Mesha), 1 (Vrishabha), 2 (Mithuna)
  //         10 (Kumbha),               center,          3 (Karka)
  //          9 (Makara),               center,          4 (Simha)
  //          8 (Dhanu),  7 (Vrishchika), 6 (Tula),      5 (Kanya)
  const cell = size / 4;
  const signCoordinates = {
    11: { r: 0, c: 0 }, 0: { r: 0, c: 1 }, 1: { r: 0, c: 2 }, 2: { r: 0, c: 3 },
    10: { r: 1, c: 0 },                                        3: { r: 1, c: 3 },
    9:  { r: 2, c: 0 },                                        4: { r: 2, c: 3 },
    8:  { r: 3, c: 0 }, 7: { r: 3, c: 1 }, 6: { r: 3, c: 2 }, 5: { r: 3, c: 3 }
  };

  // Group planets by sign index
  const signOccupants = {};
  for (let s = 0; s < 12; s++) signOccupants[s] = [];
  for (const [pName, pData] of Object.entries(planets)) {
    const s = pData.rashi_index !== undefined ? pData.rashi_index : 0;
    if (signOccupants[s]) signOccupants[s].push(pData);
  }

  let cellsSVG = "";
  for (let s = 0; s < 12; s++) {
    const pos = signCoordinates[s];
    const x = pos.c * cell;
    const y = pos.r * cell;
    const isLagna = (s === ascRashiIdx);

    // Box border
    cellsSVG += `<rect x="${x}" y="${y}" width="${cell}" height="${cell}" fill="#FFFDF9" stroke="#0F172A" stroke-width="1.2"/>`;

    // Lagna marker
    if (isLagna) {
      cellsSVG += `<text x="${x + 6}" y="${y + 14}" class="kundli-hnum" fill="#D97706" font-weight="bold">ASC (Lagna)</text>`;
    }

    // Sign name small
    const signNamesShort = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagitt", "Capric", "Aquar", "Pisces"];
    cellsSVG += `<text x="${x + cell - 4}" y="${y + 12}" text-anchor="end" class="text-[9px] fill-slate-400 font-sans">${signNamesShort[s]}</text>`;

    // Planets inside
    const occ = signOccupants[s];
    if (occ && occ.length > 0) {
      occ.forEach((p, idx) => {
        const py = y + 28 + (idx * 13);
        cellsSVG += `<text x="${x + 8}" y="${py}" class="kundli-planet text-[10px]">${p.name.substring(0, 3)}${p.is_retrograde ? '(R)' : ''}</text>`;
      });
    }
  }

  // Central blank box
  cellsSVG += `<rect x="${cell}" y="${cell}" width="${cell * 2}" height="${cell * 2}" fill="#F8FAFC" stroke="#0F172A" stroke-width="1.5"/>`;
  cellsSVG += `<text x="${size / 2}" y="${size / 2 - 8}" text-anchor="middle" class="font-bold fill-slate-800 text-xs">NIRAYANA KUNDLI</text>`;
  cellsSVG += `<text x="${size / 2}" y="${size / 2 + 10}" text-anchor="middle" class="fill-slate-500 text-[10px]">South Indian Layout</text>`;

  container.innerHTML = `
    <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}" class="border-2 border-slate-900 bg-white shadow-sm">
      ${cellsSVG}
    </svg>
  `;
}

// --- EXPORT FUNCTIONS ---
function exportPDF() {
  window.open("/api/export-pdf", "_blank");
}

function exportCSV() {
  window.location.href = "/api/export-csv";
}
