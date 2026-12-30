export const CAT_LABELS = {
  pretraining_adaptation: "Pre-training / adaptation",
  task_finetuning: "Task fine-tuning",
  evaluation: "Evaluation",
  dataset_benchmark: "Dataset / benchmark",
  analysis: "Analysis",
  survey_other: "Survey / other",
};
export function monthLabel(m) {
  if (!m) return "—";
  const [y, mo] = m.split("-");
  return new Date(+y, +mo - 1, 1).toLocaleString("en", { month: "short", year: "numeric" });
}
export function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
export function header(active) {
  const links = [["index.html", "Map"], ["languages.html", "Languages"], ["method.html", "Method"], ["about.html", "About"]]
    .map(([h, t]) => `<a href="${h}"${t === active ? ' aria-current="page"' : ""}>${t}</a>`).join("");
  return `<h1>AI Language Map</h1><nav>${links}</nav>`;
}
