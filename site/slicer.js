// Category slicer shared by the map and the Languages page. Papers are recounted in the
// browser from data/papers_index.json: [category bitmask, generative 0/1, number of languages, language indexes].
import { CAT_LABELS, escapeHtml } from "./common.js?v=202612302219";

export async function loadIndex() {
  return fetch("data/papers_index.json", { cache: "no-cache" }).then(r => r.json());
}

// chips: "All categories" plus one per category; several can be on at once.
// onChange gets the set of chosen categories (empty set = all).
export function mountSlicer(el, cats, onChange) {
  const chosen = new Set();
  el.innerHTML = `<span class="muted">Paper categories:</span>` +
    `<button type="button" class="chip" data-c="" aria-pressed="true">All categories</button>` +
    cats.map(c => `<button type="button" class="chip" data-c="${c}" aria-pressed="false">${escapeHtml(CAT_LABELS[c])}</button>`).join("");
  const sync = () => el.querySelectorAll(".chip").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.c ? chosen.has(b.dataset.c) : chosen.size === 0)));
  el.addEventListener("click", e => {
    const b = e.target.closest(".chip");
    if (!b) return;
    const c = b.dataset.c;
    if (!c) chosen.clear();
    else if (chosen.has(c)) chosen.delete(c);
    else chosen.add(c);
    if (chosen.size === cats.length) chosen.clear();   // every category on = all
    sync();
    onChange(new Set(chosen));
  });
  return () => new Set(chosen);
}

// counts per language code for the chosen categories and filters, plus the key figures
export function tally(index, { cats = new Set(), gen = false, few = false } = {}) {
  const mask = [...cats].reduce((m, c) => m | (1 << index.cats.indexOf(c)), 0);
  const byLang = new Map();
  let papers = 0;
  const kept = [];
  for (const [m, g, n, langs] of index.papers) {
    if (mask && !(m & mask)) continue;
    if (gen && !g) continue;
    if (few && n > 5) continue;
    papers++;
    kept.push(langs);
    for (const i of langs) {
      const code = index.langs[i][0];
      let d = byLang.get(code);
      if (!d) byLang.set(code, d = { n: 0, gen: 0, cats: Object.fromEntries(index.cats.map(c => [c, 0])) });
      d.n++;
      if (g) d.gen++;
      index.cats.forEach((c, k) => { if (m & (1 << k)) d.cats[c]++; });
    }
  }
  const top = [...byLang.entries()].sort((a, b) => b[1].n - a[1].n).slice(0, 10).map(([c]) => c);
  const topIdx = new Set(top.map(c => index.langs.findIndex(l => l[0] === c)));
  const outside = kept.filter(ls => ls.some(i => !topIdx.has(i))).length;
  const name = new Map(index.langs);
  return { byLang, papers, languages: byLang.size, outside_top10_share: papers ? outside / papers : 0,
           top10: top.map(c => name.get(c) || c) };
}
