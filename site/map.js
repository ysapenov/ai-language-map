import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7.9.0/+esm";
import { CAT_LABELS, monthLabel, escapeHtml, header } from "./common.js";

document.getElementById("hdr").innerHTML = header("Map");
const [summary, world] = await Promise.all([
  fetch("data/summary.json").then(r => r.json()),
  fetch("data/countries.geojson").then(r => r.json()),
]);
document.getElementById("draft").textContent = summary.status === "draft"
  ? `Draft data (${summary.generated}). ${summary.note}` : `Data as of ${summary.generated}.`;

const gen = document.getElementById("f-gen"), few = document.getElementById("f-few");
const count = c => !c ? 0 : gen.checked && few.checked ? c.filtered.gen_few
  : gen.checked ? c.filtered.gen : few.checked ? c.filtered.few : c.papers;

// sequential blue ramp, light -> dark (validated default palette, steps 100-700)
const RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"];
const width = 960, height = 500;
const proj = d3.geoNaturalEarth1().fitSize([width, height], world);
const path = d3.geoPath(proj);
const svg = d3.select("#map").append("svg").attr("viewBox", `0 0 ${width} ${height}`);
const tip = document.getElementById("tip");

function tooltipHtml(iso, name) {
  const c = summary.countries[iso];
  if (!c) return `<h3>${escapeHtml(name)}</h3><div class="muted">No state language on record</div>`;
  const n = count(c);
  const max = Math.max(1, ...Object.values(c.categories));
  const cats = Object.entries(c.categories).map(([k, v]) =>
    `<div class="catrow"><span>${CAT_LABELS[k]}</span><span class="bar" style="width:${(v / max) * 100}%"></span><span>${v}</span></div>`).join("");
  return `<h3>${escapeHtml(c.name)}</h3>
    <div class="muted">State language: ${escapeHtml(c.language)}</div>
    <div class="big">${n.toLocaleString("en")} papers</div>
    <div class="muted" style="margin-bottom:6px">Latest month: ${monthLabel(c.latest_month)}</div>
    ${cats}
    <div class="muted" style="margin-top:4px;font-size:11px">Categories for ${c.categorised} tagged papers so far</div>`;
}

function draw() {
  const vals = Object.values(summary.countries).map(count).filter(v => v > 0);
  const color = d3.scaleQuantize().domain([0, Math.log10(d3.max(vals) || 10)]).range(RAMP);
  const fill = iso => { const v = count(summary.countries[iso]); return v > 0 ? color(Math.log10(v)) : "var(--nodata)"; };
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
  // legend: ramp with log ticks
  const max = d3.max(vals) || 10;
  document.getElementById("legend").innerHTML =
    `<span>1</span><span class="ramp" style="background:linear-gradient(to right, ${RAMP.join(",")})"></span><span>${max.toLocaleString("en")} papers (log scale)</span>
     <span style="display:inline-block;width:14px;height:10px;background:var(--nodata);margin-left:12px"></span><span>none</span>`;
  const rows = Object.entries(summary.countries).map(([iso, c]) => ({ iso, ...c, n: count(c) }))
    .filter(r => r.n > 0).sort((a, b) => b.n - a.n || a.name.localeCompare(b.name));
  document.querySelector("#tbl tbody").innerHTML = rows.map(r =>
    `<tr><td><a href="country.html?c=${r.iso}">${escapeHtml(r.name)}</a></td><td>${escapeHtml(r.language)}</td><td>${r.n.toLocaleString("en")}</td><td>${monthLabel(r.latest_month)}</td></tr>`).join("");
}
gen.addEventListener("change", draw);
few.addEventListener("change", draw);
draw();
