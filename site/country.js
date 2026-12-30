import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7.9.0/+esm";
import { CAT_LABELS, monthLabel, escapeHtml, header } from "./common.js?v=202612301720";

document.getElementById("hdr").innerHTML = header("");
const params = new URLSearchParams(location.search);
const iso = params.get("c"), lcode = params.get("l");
const summary = await fetch("data/summary.json", { cache: "no-cache" }).then(r => r.json());
// a country page (?c=KZ) or a language page (?l=kk) for any language in the languages table
let c = summary.countries[iso];
if (!c && lcode) {
  const l = (await fetch("data/languages.json", { cache: "no-cache" }).then(r => r.json())).languages.find(x => x.code === lcode);
  if (l) c = { name: null, language: l.name, language_code: l.code, papers: l.papers,
               countries: l.countries.map(i => summary.countries[i]?.name || i) };
}
if (!c) { document.getElementById("title").textContent = "Unknown country or language"; throw new Error("unknown page"); }
document.title = c.name ? `AI Language Map: ${c.language} (${c.name})` : `AI Language Map: ${c.language}`;
document.getElementById("title").textContent = c.name ? `${c.name}: ${c.language}` : c.language;
document.getElementById("draft").textContent = summary.status === "draft" ? `Draft data (${summary.generated}). ${summary.note}` : "";
const data = c.papers ? await fetch(`data/language/${c.language_code}.json`, { cache: "no-cache" }).then(r => r.json()) : { papers: [], year_only: 0 };
const gen = document.getElementById("f-gen"), few = document.getElementById("f-few");
const tip = document.getElementById("tip");
const PAGE = 200;

function draw() {
  const papers = data.papers.filter(p => (!gen.checked || p.generative) && (!few.checked || p.n_languages <= 5));
  document.getElementById("sub").textContent =
    c.name ? `${papers.length.toLocaleString("en")} papers since January 2020 that study ${c.language}, the state language of ${c.name}.`
      : `${papers.length.toLocaleString("en")} papers since January 2020 that study ${c.language}.` +
        (c.countries.length ? ` On the map as the state language of ${c.countries.length > 8
          ? `${c.countries.slice(0, 8).join(", ")} and ${c.countries.length - 8} more` : c.countries.join(", ")}.` : " Not a state language on the map.");
  // monthly counts, empty months as zero, Jan 2020 to the latest month
  const counts = d3.rollup(papers.filter(p => p.date_type !== "year_only"), v => v.length, p => p.date.slice(0, 7));
  const last = d3.max([...counts.keys()]) || "2020-01";
  const months = d3.timeMonths(new Date(2020, 0, 1), d3.timeMonth.offset(new Date(+last.slice(0, 4), +last.slice(5, 7) - 1, 1), 1));
  const series = months.map(m => ({ m, key: d3.timeFormat("%Y-%m")(m), v: counts.get(d3.timeFormat("%Y-%m")(m)) || 0 }));
  const W = 960, H = 220, M = { t: 10, r: 10, b: 24, l: 36 };
  const x = d3.scaleBand().domain(series.map(d => d.key)).range([M.l, W - M.r]).paddingInner(0.15);
  const y = d3.scaleLinear().domain([0, d3.max(series, d => d.v) || 1]).nice().range([H - M.b, M.t]);
  const el = d3.select("#chart").html("").append("svg").attr("viewBox", `0 0 ${W} ${H}`);
  el.append("g").attr("class", "axis").attr("transform", `translate(0,${H - M.b})`)
    .call(d3.axisBottom(x).tickValues(series.filter(d => d.m.getMonth() === 0).map(d => d.key)).tickFormat(k => k.slice(0, 4)));
  el.append("g").attr("class", "axis").attr("transform", `translate(${M.l},0)`).call(d3.axisLeft(y).ticks(4));
  el.append("g").selectAll("rect").data(series).join("rect").attr("class", "bar")
    .attr("x", d => x(d.key)).attr("width", x.bandwidth()).attr("y", d => y(d.v)).attr("height", d => y(0) - y(d.v));
  // hover targets wider than the bars
  el.append("g").selectAll("rect").data(series).join("rect").attr("fill", "transparent")
    .attr("x", d => x(d.key)).attr("width", x.step()).attr("y", M.t).attr("height", H - M.b - M.t)
    .on("mousemove", (ev, d) => {
      tip.innerHTML = `<strong>${monthLabel(d.key)}</strong><br>${d.v} papers`;
      tip.style.display = "block"; tip.style.left = ev.clientX + 12 + "px"; tip.style.top = ev.clientY + 12 + "px";
    })
    .on("mouseleave", () => { tip.style.display = "none"; });
  const est = papers.filter(p => p.date_type === "issue_estimate").length;
  document.getElementById("yearonly").textContent = est ? `For ${est} journal papers the month is estimated from the issue number.` : "";
  // categories
  const tagged = papers.filter(p => p.source === "claude");
  const cc = d3.rollup(tagged.flatMap(p => p.categories), v => v.length, k => k);
  const max = d3.max([...cc.values()]) || 1;
  document.getElementById("cats").innerHTML = Object.keys(CAT_LABELS).map(k =>
    `<div class="catrow" style="grid-template-columns:200px 1fr 40px;font-size:13px;margin:3px 0"><span>${CAT_LABELS[k]}</span><span class="bar" style="width:${((cc.get(k) || 0) / max) * 100}%"></span><span>${cc.get(k) || 0}</span></div>`).join("")
    + `<p class="muted" style="font-size:12px">Counted over the ${tagged.length} papers tagged by Claude so far; a paper can have several categories.</p>`;
  // list
  document.querySelector("#list tbody").innerHTML = papers.slice(0, PAGE).map(p =>
    `<tr><td>${p.date_type === "year_only" ? p.date.slice(0, 4) : monthLabel(p.date.slice(0, 7))}</td>
     <td><a href="${escapeHtml(p.url)}" rel="noopener">${escapeHtml(p.title)}</a></td>
     <td>${escapeHtml(p.venue)}</td>
     <td>${p.categories.map(k => `<span class="tag">${CAT_LABELS[k]}</span>`).join("") || '<span class="muted">not tagged yet</span>'}</td></tr>`).join("");
  document.getElementById("more").textContent = papers.length > PAGE ? `Showing the newest ${PAGE} of ${papers.length.toLocaleString("en")}.` : "";
}
gen.addEventListener("change", draw);
few.addEventListener("change", draw);
draw();
