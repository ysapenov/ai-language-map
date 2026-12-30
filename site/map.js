import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7.9.0/+esm";
import { CAT_LABELS, monthLabel, escapeHtml, header } from "./common.js?v=202612302219";
import { loadIndex, mountSlicer, tally } from "./slicer.js?v=202612302219";

document.getElementById("hdr").innerHTML = header("Map");
const [summary, world, index] = await Promise.all([
  fetch("data/summary.json", { cache: "no-cache" }).then(r => r.json()),
  fetch("data/countries.geojson", { cache: "no-cache" }).then(r => r.json()),
  loadIndex(),
]);
document.getElementById("draft").textContent = summary.status === "draft"
  ? `Draft data (${summary.generated}). ${summary.note}` : `Data as of ${summary.generated}.`;

document.getElementById("period").textContent = `${summary.corpus.from.slice(0, 4)}–${summary.corpus.to.slice(0, 4)}`;
const gen = document.getElementById("f-gen"), few = document.getElementById("f-few");
// counts come from the per-paper index, so the category slicer and the filters combine freely
let chosenCats = new Set(), T = null;
const retally = () => { T = tally(index, { cats: chosenCats, gen: gen.checked, few: few.checked }); };
const langStats = c => (c && c.language_code && T.byLang.get(c.language_code)) || null;
const count = c => langStats(c)?.n ?? 0;

const mRaw = document.getElementById("m-raw"), mNorm = document.getElementById("m-norm");
const norm = () => mNorm.checked;
// papers per million speakers of the state language; null when LinguaMeta has no speaker estimate
// or when there are fewer than MIN_PAPERS papers (owner's rule: too few for a stable rate)
const MIN_PAPERS = 10;
const perM = c => c && c.speakers && count(c) >= MIN_PAPERS ? count(c) / (c.speakers / 1e6) : null;
const value = c => norm() ? (perM(c) ?? 0) : count(c);
const fmtPerM = v => v == null ? "–" : v >= 100 ? Math.round(v).toLocaleString("en") : v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toPrecision(2);
const fmtSpk = s => s >= 1e6 ? (s / 1e6).toLocaleString("en", { maximumFractionDigits: 1 }) + " million" : Math.round(s / 1e3).toLocaleString("en") + " thousand";

// red -> yellow -> green (owner's choice): red = fewest papers, green = most.
// 12 quantile steps, 4 shades of each colour; about the same number of countries per step.
const RYG = [
  "#7f0000", "#b30000", "#e34a33", "#fc8d59",   // reds, darkest = fewest
  "#f9a825", "#fbc02d", "#fdd835", "#fff176",   // yellows
  "#c5e1a5", "#8bc34a", "#43a047", "#1b5e20",   // greens, darkest = most
];
// colour-blind-safe option: viridis, one perceptual ramp from dark purple (fewest) to yellow (most),
// readable with red-green colour blindness and in greyscale
const VIRIDIS = d3.range(12).map(i => d3.interpolateViridis(i / 11));
const cb = document.getElementById("f-cb");
const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } },
                set: (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } } };
cb.checked = store.get("palette") === "viridis";
let RAMP = cb.checked ? VIRIDIS : RYG;
const width = 960, height = 500;
const proj = d3.geoNaturalEarth1().fitSize([width, height], world);
const path = d3.geoPath(proj);
const svg = d3.select("#map").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const tip = document.getElementById("tip");

function tooltipHtml(iso, name) {
  const c = summary.countries[iso];
  if (!c) return `<h3>${escapeHtml(name)}</h3><div class="muted">No state language on record</div>`;
  if (!c.language_code) return `<h3>${escapeHtml(c.name)}</h3><div class="muted">Not enough reliable data on the most spoken language, so no language is shown. See its languages on the Languages page.</div>`;
  const n = count(c);
  const catCounts = langStats(c)?.cats ?? Object.fromEntries(summary.categories.map(k => [k, 0]));
  const max = Math.max(1, ...Object.values(catCounts));
  const cats = Object.entries(catCounts).filter(([k]) => !chosenCats.size || chosenCats.has(k)).map(([k, v]) =>
    `<div class="catrow"><span>${CAT_LABELS[k]}</span><span class="bar" style="width:${(v / max) * 100}%"></span><span>${v}</span></div>`).join("");
  return `<h3>${escapeHtml(c.name)}</h3>
    <div class="muted">State language: ${escapeHtml(c.language)}</div>
    <div class="big">${n.toLocaleString("en")} papers</div>
    <div class="muted">${!c.speakers ? "No speaker estimate" : n < MIN_PAPERS ? `Too few papers for a per-million value (fewer than ${MIN_PAPERS}); ${fmtSpk(c.speakers)} speakers` : `${fmtPerM(perM(c))} per million speakers (${fmtSpk(c.speakers)} speakers)`}</div>
    <div class="muted" style="margin-bottom:6px">Latest month: ${monthLabel(c.latest_month)}</div>
    ${cats}
    ${chosenCats.size ? "" : `<div class="muted" style="margin-top:4px;font-size:11px">Categories for ${c.categorised} tagged papers so far</div>`}`;
}

function draw() {
  const vals = Object.values(summary.countries).map(value).filter(v => v > 0);
  // quantile bins over countries with papers: about the same number of countries per colour.
  // Recomputed from the data on every load and filter change.
  // Split countries into RAMP.length groups of about equal size. Countries with the same count
  // (all English-speaking countries, for example) stay in one group, and the remaining
  // countries are re-split over the remaining colours, so every colour is used.
  const groups = (() => {
    const tally = d3.rollups(vals, v => v.length, v => v).sort((a, b) => a[0] - b[0]);
    const out = []; let left = vals.length, cur = [], size = 0;
    tally.forEach(([v, n], i) => {
      cur.push(v); size += n;
      const colorsLeft = RAMP.length - out.length;
      const distinctLeft = tally.length - i - 1;
      if (colorsLeft > 1 && (size >= left / colorsLeft || distinctLeft < colorsLeft)) {
        out.push([cur[0], cur[cur.length - 1]]); left -= size; cur = []; size = 0;
      }
    });
    if (cur.length) out.push([cur[0], cur[cur.length - 1]]);
    return out;
  })();
  const color = v => RAMP[Math.max(0, groups.findIndex(([lo, hi]) => v >= lo && v <= hi))];
  const fill = iso => { const v = value(summary.countries[iso]); return v > 0 ? color(v) : "var(--nodata)"; };
  svg.selectAll("path.country").data(world.features, d => d.properties.iso).join(
    enter => enter.append("path").attr("class", "country").attr("d", path).attr("tabindex", 0)
      .on("mousemove", (ev, d) => {
        tip.innerHTML = tooltipHtml(d.properties.iso, d.properties.name);
        tip.style.display = "block";
        const x = Math.min(ev.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
        const y = Math.min(ev.clientY + 14, window.innerHeight - tip.offsetHeight - 8);
        tip.style.left = x + "px"; tip.style.top = y + "px";
      })
      .on("mouseleave", () => { tip.style.display = "none"; })
      .on("click", (ev, d) => { if (summary.countries[d.properties.iso]) location.href = `country.html?c=${d.properties.iso}`; })
      .on("keydown", (ev, d) => { if (ev.key === "Enter") location.href = `country.html?c=${d.properties.iso}`; })
      .call(p => p.append("title").text(d => d.properties.name))
  ).attr("fill", d => fill(d.properties.iso));
  // legend: one swatch per group with its range of paper counts
  const fmt = norm() ? fmtPerM : v => Math.round(v).toLocaleString("en");
  const bins = groups.map(([lo, hi], k) => {
    // ranges meet, no gaps: whole numbers end one below the next group, rates end where it starts
    const top = k < groups.length - 1 ? (norm() ? groups[k + 1][0] : groups[k + 1][0] - 1) : hi;
    return `<span class="sw" style="background:${RAMP[k]}"></span><span>${fmt(lo) === fmt(top) ? fmt(lo) : fmt(lo) + "–" + fmt(top)}</span>`;
  }).join("");
  document.getElementById("legend").innerHTML = `<span>${norm() ? "Papers per million speakers" : "Number of papers"}:</span>${bins}<span class="sw" style="background:var(--nodata)"></span><span>${norm() ? `too few papers (under ${MIN_PAPERS}) or no speaker estimate` : "none"}</span>`;
  document.getElementById("norm-note").hidden = !norm();
  drawTable();
  drawKpis();
}

function drawKpis() {
  const k = T;
  const cs = Object.values(summary.countries);
  const withP = cs.filter(c => count(c) > 0).length;
  const fmtN = v => v.toLocaleString("en");
  const items = [
    [fmtN(summary.corpus.papers), "papers collected"],
    [fmtN(k.papers), chosenCats.size ? "papers on the map in the chosen categories" : "papers on the map"],
    [fmtN(k.languages), "languages in papers"],
    [fmtN(new Set(cs.filter(c => count(c) > 0).map(c => c.language_code)).size), "languages on the map"],
    [fmtN(withP), "countries with papers"],
    [fmtN(cs.length - withP), "countries with none"],
    [Math.round(k.outside_top10_share * 100) + "%", `papers on languages outside the top 10`],
    [`${monthLabel(summary.corpus.from)} – ${monthLabel(summary.corpus.to)}`, `period · updated ${new Date(summary.generated).toLocaleDateString("en", { month: "short", day: "numeric", year: "numeric" })}`],
  ];
  document.getElementById("kpis").innerHTML = items.map(([v, l]) =>
    `<div class="kpi"><div class="v">${escapeHtml(v)}</div><div class="l">${escapeHtml(l)}</div></div>`).join("");
  document.querySelector("#kpis .kpi:nth-child(7)").title = "Top 10: " + k.top10.join(", ");
}

// country table: alphabetical by default, every column sortable (click again to reverse)
let sortKey = "name", sortDir = 1;
function drawTable() {
  const rows = Object.entries(summary.countries).map(([iso, c]) => ({ iso, ...c, n: count(c), per_m: perM(c) }))
    .filter(r => r.n > 0);
  const cmp = (a, b) => {
    const x = a[sortKey] ?? "", y = b[sortKey] ?? "";
    if (x === "" && y !== "") return 1;   // missing values last, whichever direction
    if (y === "" && x !== "") return -1;
    const d = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y));
    return d * sortDir || a.name.localeCompare(b.name);
  };
  rows.sort(cmp);
  document.querySelectorAll("#tbl th").forEach(th => {
    const on = th.dataset.key === sortKey;
    th.setAttribute("aria-sort", on ? (sortDir > 0 ? "ascending" : "descending") : "none");
    th.querySelector("button").dataset.arrow = on ? (sortDir > 0 ? " ▲" : " ▼") : "";
  });
  document.querySelector("#tbl tbody").innerHTML = rows.map(r =>
    `<tr><td><a href="country.html?c=${r.iso}">${escapeHtml(r.name)}</a></td><td>${escapeHtml(r.language)}</td><td>${r.n.toLocaleString("en")}</td><td>${fmtPerM(r.per_m)}</td><td>${monthLabel(r.latest_month)}</td></tr>`).join("");
}
document.querySelectorAll("#tbl th").forEach(th => th.querySelector("button").addEventListener("click", () => {
  const k = th.dataset.key;
  if (k === sortKey) sortDir = -sortDir; else { sortKey = k; sortDir = k === "n" || k === "per_m" || k === "latest_month" ? -1 : 1; }
  drawTable();
}));
const redraw = () => { retally(); draw(); };
gen.addEventListener("change", redraw);
few.addEventListener("change", redraw);
mountSlicer(document.getElementById("slicer"), index.cats, cats => {
  chosenCats = cats;
  document.getElementById("slicer-note").hidden = !cats.size;
  redraw();
});
mRaw.addEventListener("change", draw);
cb.addEventListener("change", () => {
  RAMP = cb.checked ? VIRIDIS : RYG;
  store.set("palette", cb.checked ? "viridis" : "default");
  draw();
});
mNorm.addEventListener("change", draw);
retally();
draw();
