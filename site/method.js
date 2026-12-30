import { header } from "./common.js?v=202612301654";
document.getElementById("hdr").innerHTML = header("Method");

const LABELS = { arxiv_submission: "arXiv submission", proceedings_month: "proceedings month",
  paper_text: "date in the paper", anthology_publication: "Anthology publication", event: "conference dates",
  journal_publication: "journal publication", issue_estimate: "estimated from issue",
  conference_publication: "conference publication (OpenAlex)" };
const s = await fetch("data/pipeline.json", { cache: "no-cache" }).then(r => r.json());
s.second_pass.done = s.second_pass.narrow + s.second_pass.wide_done;
const fmt = (v, k = "") => typeof v === "number" ? (k.startsWith("eval.") && !k.includes("owner") ? v.toFixed(2) : v.toLocaleString("en")) : String(v ?? "–");
for (const el of document.querySelectorAll("[data-k]")) {
  const k = el.dataset.k;
  if (k === "dates") {
    el.textContent = Object.entries(s.dates).map(([t, n]) => `${LABELS[t] || t} ${fmt(n)}`).join(", ");
    continue;
  }
  if (k === "generated") {
    el.textContent = new Date(s.generated).toLocaleDateString("en", { month: "long", day: "numeric", year: "numeric" });
    continue;
  }
  const v = k.split(".").reduce((o, p) => o?.[p], s);
  el.textContent = k === "eval.second_pass.lang_f1" && el.tagName === "EM" ? `language F1 ${fmt(v, k)}` : fmt(v, k);
}
