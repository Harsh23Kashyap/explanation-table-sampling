import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Step { k: number; pattern: number[]; info_gain: number; in_cube?: boolean | null; approx_gain?: number | null; exact_argmax_gain?: number | null }
interface Run { sample_size: number; seed: number; trace: Step[]; ratio_k20: number }
interface Study extends StudyData {
  attributes: string[];
  labels: string[][];
  exact: Step[];
  trees: { leaves: number; info_gain: number }[];
  runs: Run[];
  pattern_stats: Record<string, [number, number]>;
  app_claim_ids: string[];
  rows: number;
}

const PREFS_KEY = "study-134-explorer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const nf = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
const pct = new Intl.NumberFormat("en-US", { style: "percent", maximumFractionDigits: 1 });
const SVG = "http://www.w3.org/2000/svg";

let state = readPrefs(PREFS_KEY, { size: 16, seed: 10 });
let shown = 20;
let playback: Playback | undefined;
let wired = false;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls = "", text = ""): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text) node.textContent = text;
  return node;
}

function patternCells(d: Study, p: number[], row: HTMLElement, cellTag: "td" | "span"): void {
  p.forEach((v, j) => {
    const c = el(cellTag, v < 0 ? "cell star" : "cell", v < 0 ? "*" : d.labels[j][v]);
    if (v < 0) c.setAttribute("aria-label", `${d.attributes[j]}: any`);
    row.append(c);
  });
}

function stats(d: Study, p: number[]): [number, number] {
  return d.pattern_stats[p.join(",")];
}

function renderExample(d: Study): void {
  const run = d.runs.find((r) => r.sample_size === 16 && r.seed === 10)!;
  const step = run.trace[1];
  const [n, pos] = stats(d, step.pattern);
  const box = $("#example");
  const list = el("dl", "example-row");
  step.pattern.forEach((v, j) => {
    const item = el("div", v < 0 ? "ex-cell star" : "ex-cell");
    item.append(el("dt", "", d.attributes[j]), el("dd", "", v < 0 ? "*" : d.labels[j][v]));
    list.append(item);
  });
  const facts = el("p", "ex-facts", `${nf.format(n)} rows in adult.data match it; ${pct.format(pos / n)} of them earn above 50K, against ${pct.format(stats(d, run.trace[0].pattern)[1] / d.rows)} of all rows.`);
  box.replaceChildren(list, facts);
}

function currentRun(d: Study): Run {
  return d.runs.find((r) => r.sample_size === state.size && r.seed === state.seed) ?? d.runs[0];
}

function renderChoices(d: Study): void {
  const sizes = [...new Set(d.runs.map((r) => r.sample_size))];
  const seeds = [...new Set(d.runs.map((r) => r.seed))];
  const mk = (host: HTMLElement, values: number[], key: "size" | "seed", label: (v: number) => string) => {
    host.replaceChildren(...values.map((v) => {
      const b = el("button", "choice", label(v));
      b.type = "button";
      b.dataset[key] = String(v);
      b.setAttribute("aria-pressed", String(state[key] === v));
      b.addEventListener("click", () => { state = { ...state, [key]: v }; writePrefs(PREFS_KEY, state); playback?.reset(); shown = 20; update(d); });
      return b;
    }));
  };
  mk($("#sizes"), sizes, "size", (v) => `${v} rows`);
  mk($("#seeds"), seeds, "seed", (v) => `Seed ${v}`);
}

const compactGainChart = matchMedia("(max-width: 760px)");

function renderChart(d: Study, run: Run): void {
  const compact = compactGainChart.matches;
  const W = compact ? 258 : 640;
  const H = 320, L = compact ? 54 : 64, R = 16, T = 16, B = 50;
  const maxG = 6000;
  const x = (k: number) => L + ((k - 1) / 19) * (W - L - R);
  const y = (g: number) => T + (1 - g / maxG) * (H - T - B);
  const svg = document.createElementNS(SVG, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.classList.toggle("compact-gain", compact);
  svg.setAttribute("role", "img");
  const last = run.trace[Math.min(shown, 20) - 1];
  svg.setAttribute("aria-label", `Exact greedy reaches ${nf.format(d.exact[19].info_gain)} nats at 20 patterns; the selected run reaches ${nf.format(last.info_gain)} nats at ${last.k} patterns.`);
  const add = (tag: string, attrs: Record<string, string | number>, text = "") => {
    const n = document.createElementNS(SVG, tag);
    for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
    if (text) n.textContent = text;
    svg.append(n);
    return n;
  };
  for (let g = 0; g <= maxG; g += 2000) {
    add("line", { x1: L, x2: W - R, y1: y(g), y2: y(g), class: "grid" });
    add("text", { x: L - 8, y: y(g) + 4, class: "tick", "text-anchor": "end" }, nf.format(g));
  }
  for (const k of [1, 5, 10, 15, 20]) add("text", { x: x(k), y: H - B + 18, class: "tick", "text-anchor": "middle" }, String(k));
  add("text", { x: (L + W - R) / 2, y: H - 6, class: "axis", "text-anchor": "middle" }, "Patterns (k)");
  const path = (pts: Step[]) => pts.map((s, i) => `${i ? "L" : "M"}${x(s.k).toFixed(1)},${y(s.info_gain).toFixed(1)}`).join(" ");
  add("path", { d: path(d.exact), class: "line-exact" });
  for (const t of d.trees) add("rect", { x: x(t.leaves) - 3.5, y: y(t.info_gain) - 3.5, width: 7, height: 7, class: "pt-tree" });
  const part = run.trace.slice(0, shown);
  add("path", { d: path(part), class: "line-flash" });
  const end = part[part.length - 1];
  add("circle", { cx: x(end.k), cy: y(end.info_gain), r: 4.5, class: "pt-flash" });
  $("#chart").replaceChildren(svg);
}

function renderTable(d: Study, run: Run): void {
  const head = el("tr");
  head.append(el("th", "", "k"), ...d.attributes.map((a) => el("th", "", a)), el("th", "num", "Rows"), el("th", "num", "Above 50K"), el("th", "", "Same as exact greedy"), el("th", "", "Best pattern in sample"));
  head.querySelectorAll("th").forEach((th) => th.setAttribute("scope", "col"));
  $("#patterns-head").replaceChildren(head);
  const rows = run.trace.slice(0, shown).map((s, i) => {
    const tr = el("tr");
    if (s.in_cube === false) tr.className = "missed";
    tr.append(el("td", "num", String(s.k)));
    patternCells(d, s.pattern, tr, "td");
    const [n, pos] = stats(d, s.pattern);
    tr.append(el("td", "num", nf.format(n)), el("td", "num", pct.format(pos / n)));
    tr.append(el("td", "", d.exact[i].pattern.join(",") === s.pattern.join(",") ? "yes" : "no"));
    tr.append(el("td", "", s.in_cube == null ? "starting pattern" : s.in_cube ? "yes" : "no"));
    return tr;
  });
  $("#patterns-body").replaceChildren(...rows);
}

function renderCompare(d: Study, run: Run): void {
  const t = (leaves: number) => d.trees.find((x) => x.leaves === leaves)!.info_gain;
  const pairs: [string, string][] = [
    ["Run", `${run.sample_size}-row sample, seed ${run.seed}`],
    ["Gain at 20 patterns", `${nf.format(run.trace[19].info_gain)} nats`],
    ["Exact greedy at 20", `${nf.format(d.exact[19].info_gain)} nats`],
    ["Ratio to exact greedy", run.ratio_k20.toFixed(4)],
    ["Tree with 20 leaves", `${nf.format(t(20))} nats`],
    ["Gain at 10 patterns", `${nf.format(run.trace[9].info_gain)} nats (tree ${nf.format(t(10))})`],
    ["Best pattern outside the sample", `${run.trace.filter((s) => s.in_cube === false).length} of ${run.trace.length - 1} steps`],
  ];
  $("#compare").replaceChildren(...pairs.flatMap(([k, v]) => [el("dt", "", k), el("dd", "", v)]));
}

function update(d: Study): void {
  const run = currentRun(d);
  state = { size: run.sample_size, seed: run.seed };
  document.querySelectorAll<HTMLButtonElement>("[data-size]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.size) === run.sample_size)));
  document.querySelectorAll<HTMLButtonElement>("[data-seed]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === run.seed)));
  renderChart(d, run);
  compactGainChart.onchange = () => renderChart(d, run);
  renderTable(d, run);
  renderCompare(d, run);
}

function render(d: Study): void {
  renderExample(d);
  renderChoices(d);
  $("#claims").replaceChildren(...d.claims.map((c) => el("li", "", `${c.id}. ${c.text}`)));
  update(d);
  if (wired) return;
  wired = true;
  const play = $<HTMLButtonElement>("#play");
  const playState = $("#playstate");
  if (reducedMotion.matches) { play.hidden = true; playState.textContent = "all patterns shown"; }
  playback = new Playback(20, 400, (i) => { shown = i + 1; update(d); }, (s) => {
    playState.textContent = s;
    play.textContent = s === "playing" ? "Pause" : s === "done" ? "Replay" : "Play";
  });
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") playback!.pause();
    else { if (play.textContent === "Replay" || shown >= 20) playback!.jump(0); playback!.play(); }
  });
  $("#reset").addEventListener("click", () => { playback!.pause(); shown = 20; update(d); });
  $("#export").addEventListener("click", () => {
    const run = currentRun(d);
    downloadJson(`flashlight-s${run.sample_size}-seed${run.seed}.json`, {
      kind: "flashlight-run-comparison",
      sample_size: run.sample_size,
      seed: run.seed,
      patterns: run.trace.map((s) => ({ k: s.k, pattern: s.pattern, values: s.pattern.map((v, j) => (v < 0 ? "*" : d.labels[j][v])) })),
      info_gain_k20: run.trace[19].info_gain,
      exact_info_gain_k20: d.exact[19].info_gain,
      tree_info_gain_k20: d.trees.find((x) => x.leaves === 20)!.info_gain,
      ratio_k20: run.ratio_k20,
    }, d, d.app_claim_ids);
  });
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
