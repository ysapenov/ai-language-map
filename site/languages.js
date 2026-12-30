import { CAT_LABELS, monthLabel, escapeHtml, header } from "./common.js?v=202612301959";
import { loadIndex, mountSlicer, tally } from "./slicer.js?v=202612301959";

document.getElementById("hdr").innerHTML = header("Languages");
const [data, summary, index] = await Promise.all([
  fetch("data/languages.json", { cache: "no-cache" }).then(r => r.json()),
  fetch("data/summary.json", { cache: "no-cache" }).then(r => r.json()),
  loadIndex(),
]);
document.getElementById("draft").textContent = summary.status === "draft" ? `Draft data (${summary.generated}). ${summary.note}` : "";
const cname = iso => summary.countries[iso]?.name || iso;
const fmtSpk = s => s == null ? "–" : s >= 1e6 ? (s / 1e6).toLocaleString("en", { maximumFractionDigits: 1 }) + " M"
  : s >= 1e3 ? Math.round(s / 1e3).toLocaleString("en") + " K" : s.toLocaleString("en");
const fmtPerM = v => v == null ? "–" : v >= 100 ? Math.round(v).toLocaleString("en") : v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toPrecision(2);
// paper counts follow the category slicer; with all categories they equal languages.json
let chosenCats = new Set(), rows = [];
function build() {
  const T = tally(index, { cats: chosenCats });
  rows = data.languages.map(l => {
    const t = T.byLang.get(l.code);
    const papers = t ? t.n : 0, catCounts = t ? t.cats : l.categories;
    const cats = Object.entries(catCounts).filter(([k, n]) => n > 0 && (!chosenCats.size || chosenCats.has(k))).sort((a, b) => b[1] - a[1]);
    return { ...l, papers, per_m: l.speakers && papers >= 10 ? papers / (l.speakers / 1e6) : null,
      top_cat: cats.length ? CAT_LABELS[cats[0][0]] : null, n_countries: l.countries.length };
  }).filter(r => r.papers > 0);
}
build();

let sortKey = "papers", sortDir = -1;
const q = document.getElementById("q"), onlyMap = document.getElementById("f-map");
function draw() {
  const term = q.value.trim().toLowerCase();
  const shown = rows.filter(r => (!onlyMap.checked || r.n_countries > 0) &&
    (!term || [r.name, r.iso639_3, r.code, r.family].some(v => v && v.toLowerCase().includes(term))));
  shown.sort((a, b) => {
    const x = a[sortKey] ?? "", y = b[sortKey] ?? "";
    if (x === "" && y !== "") return 1;   // missing values last, whichever direction
    if (y === "" && x !== "") return -1;
    const d = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y));
    return d * sortDir || a.name.localeCompare(b.name);
  });
  document.querySelectorAll("#tbl th").forEach(th => {
    const on = th.dataset.key === sortKey;
    th.setAttribute("aria-sort", on ? (sortDir > 0 ? "ascending" : "descending") : "none");
    th.querySelector("button").dataset.arrow = on ? (sortDir > 0 ? " ▲" : " ▼") : "";
  });
  document.querySelector("#tbl tbody").innerHTML = shown.map(r => {
    const where = r.countries.length > 3 ? `${r.countries.slice(0, 3).map(cname).join(", ")} and ${r.countries.length - 3} more`
      : r.countries.map(cname).join(", ");
    return `<tr><td><a href="country.html?l=${encodeURIComponent(r.code)}">${escapeHtml(r.name)}</a></td>
      <td>${escapeHtml(r.iso639_3 || "–")}</td><td>${escapeHtml(r.family || "–")}</td>
      <td>${fmtSpk(r.speakers)}</td><td>${r.papers.toLocaleString("en")}</td><td>${fmtPerM(r.per_m)}</td>
      <td>${escapeHtml(r.top_cat || "–")}</td><td title="${escapeHtml(r.countries.map(cname).join(", "))}">${escapeHtml(where || "–")}</td></tr>`;
  }).join("");
  document.getElementById("count").textContent = `${shown.length.toLocaleString("en")} of ${rows.length.toLocaleString("en")} languages${chosenCats.size ? " with papers in the chosen categories" : ""}. Speakers: LinguaMeta estimate. Per million speakers is shown only for languages with at least 10 papers. Main category counts only papers tagged by Claude.`;
}
document.querySelectorAll("#tbl th").forEach(th => th.querySelector("button").addEventListener("click", () => {
  const k = th.dataset.key;
  if (k === sortKey) sortDir = -sortDir;
  else { sortKey = k; sortDir = ["papers", "per_m", "speakers", "n_countries"].includes(k) ? -1 : 1; }
  draw();
}));
q.addEventListener("input", draw);
onlyMap.addEventListener("change", draw);
mountSlicer(document.getElementById("slicer"), index.cats, cats => { chosenCats = cats; build(); draw(); });
draw();
