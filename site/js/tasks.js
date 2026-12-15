// ---- the tasks, as cards ------------------------------------------------------------------------------
// Every task is a card: its clip, what the robot does and how far along it is. A click opens it to show its steps, its plates and its parts.
$("#legend").innerHTML = CATALOG.levels.map((l) => `<span><i class="dot ${l}"></i><b>${LEVEL[l][0]}</b> ${LEVEL[l][1]}</span>`).join("");
const OBJ = Object.fromEntries(CATALOG.objects.map((o) => [o.id, o]));
const rank = (t) => CATALOG.levels.indexOf(t.status.level);
const chainOf = (id) => CATALOG.tasks.filter((t) => t.chain?.id === id).sort((a, b) => a.chain.step - b.chain.step);
function ladder(t) {
  const n = rank(t);
  return `<span class="ladder" title="${LEVEL[t.status.level][0]}: ${LEVEL[t.status.level][1]}">${CATALOG.levels.map((l, i) => `<i class="${i <= n ? `on ${t.status.level}` : ""}"></i>`).join("")}<b>${LEVEL[t.status.level][0]}</b></span>`;
}
function chainRow(t) {
  if (!t.chain) return "";
  const c = CHAIN[t.chain.id];
  return `<div class="chainrow"><span class="muted">${c.kind === "ladder" ? "Ladder" : "Sequence"}:</span>${chainOf(c.id).map((o) => o.id === t.id ? `<b>${o.chain.step}. ${esc(o.name)}</b>` : `<a href="#task-${o.id}" data-open="${o.id}">${o.chain.step}. ${esc(o.name)}</a>`).join('<i aria-hidden="true">→</i>')}</div>`;
}
function thumb(t) {
  if (t.clip) return `<video muted loop playsinline preload="none" width="640" height="480" aria-hidden="true" poster="clips/${t.id}.webp?v=${t.clip_version}" data-src="clips/${t.id}.mp4?v=${t.clip_version}"></video>`;
  const pic = t.picture || (t.status.proof && /\.(webp|png|jpg)$/.test(t.status.proof) ? proofLink(t.status.proof) : null);
  return pic ? `<img src="${esc(pic)}" alt="" loading="lazy">` : '<span class="noclip">No picture yet</span>';
}
function more(t) {
  const m = t.match, plates = CATALOG.plates.filter((p) => p.tasks.includes(t.id));
  const objs = [...new Set(plates.flatMap((p) => p.objects))].map((o) => OBJ[o]).filter(Boolean);
  const hardware = [...new Set(plates.flatMap((p) => p.hardware || []))];
  const steps = `<ol class="tsteps">${t.steps.map((s) => `<li>${esc(s.do)}<small>Seen by ${esc(s.seen_by)}</small></li>`).join("")}</ol>`;
  const elsewhere = m ? `${m.link ? `<a href="${esc(m.link)}" rel="noopener">${esc(m.benchmark)}, ${esc(m.task)}</a>` : `${esc(m.benchmark)}, ${esc(m.task)}`}<small>${esc(m.differs)}</small>`
    : t.easier_than ? `The easy version of “${esc(CATALOG.tasks.find((o) => o.id === t.easier_than).name)}”` : '<span class="muted">We found no close match</span>';
  const state = `${t.status.proof && t.status.level !== "simulated" ? `<a href="${esc(proofLink(t.status.proof))}">${LEVEL[t.status.level][0]}</a>` : LEVEL[t.status.level][0]}. ${LEVEL[t.status.level][1]}${t.simulated ? ` A scripted policy finished ${t.simulated.successes} of ${t.simulated.trials} trials. The script knew where the peg was.` : ""}`;
  return `<div class="tmore" hidden><div><h4>Steps</h4>${steps}</div><dl class="tfacts">
    <dt>Skill</dt><dd>${esc(t.skill)}</dd><dt>Arms</dt><dd>${t.arms} or more</dd><dt>Status</dt><dd>${state}</dd><dt>Elsewhere</dt><dd>${elsewhere}</dd>
    ${plates.length ? `<dt>Plates</dt><dd>${plates.map((p) => `<a href="catalog.html#plate-${p.id}">${esc(p.name)}</a>`).join(", ")}</dd>` : `<dt>Plates</dt><dd class="muted">Not in the catalog yet</dd>`}
    ${objs.length ? `<dt>Objects</dt><dd>${objs.map((o) => `<a href="catalog.html#object-${o.id}">${esc(o.name)}</a>`).join(", ")}</dd>` : ""}
    ${hardware.length ? `<dt>Hardware</dt><dd>${hardware.map(esc).join("<br>")}</dd>` : ""}</dl>
    ${chainRow(t)}
    ${plates.length ? `<div class="get">${plates.map((p) => `<a class="chip" href="catalog.html#plate-${p.id}">Files for ${esc(p.name)}</a>`).join("")}</div>` : ""}</div>`;
}
$("#task-groups").innerHTML = CATALOG.tasks.map((t) => `<article class="tcard" id="task-${t.id}" data-family="${t.family}" data-arms="${t.arms}" data-chain="${t.chain?.id ?? ""}">
  <button class="tthumb" type="button" aria-expanded="false" aria-label="Open the task: ${esc(t.name)}">${thumb(t)}</button>
  <div class="tbody"><button class="ttitle" type="button" aria-expanded="false"><h3>${esc(t.name)}</h3></button><p class="tsum">${esc(t.summary)}</p>
  <p class="tcap muted"></p>
  <div class="tmeta">${ladder(t)}<span class="chip small">${esc(FAMILY[t.family].name)}</span><span class="chip small">${t.arms === 1 ? "One arm" : `${t.arms} arms`}</span>${t.chain ? `<span class="chip small chainchip" title="${esc(CHAIN[t.chain.id].name)}">${esc(CHAIN[t.chain.id].short)} ${t.chain.step} of ${chainOf(t.chain.id).length}</span>` : ""}</div></div>
  ${more(t)}</article>`).join("");
const CARDS = Object.fromEntries([...document.querySelectorAll(".tcard")].map((c) => [c.id.slice(5), c]));
function openTask(id, on) {
  const c = CARDS[id];
  const open = on ?? c.querySelector(".tmore").hidden;
  c.classList.toggle("open", open); c.querySelector(".tmore").hidden = !open;
  c.querySelectorAll("[aria-expanded]").forEach((b) => b.setAttribute("aria-expanded", open));
}
let groupBy = "family", arms = "any";
function arrange() {
  const tasks = CATALOG.tasks.filter((t) => arms === "any" || (arms === "1" ? t.arms === 1 : t.arms >= 2));
  const byMaturity = (a, b) => rank(b) - rank(a) || a.order - b.order;
  let groups;
  if (groupBy === "family") groups = CATALOG.families.map((f) => [f.name, f.summary, tasks.filter((t) => t.family === f.id).sort(byMaturity)]);
  else if (groupBy === "maturity") groups = [...CATALOG.levels].reverse().map((l) => [LEVEL[l][0], LEVEL[l][1], tasks.filter((t) => t.status.level === l).sort((a, b) => a.order - b.order)]);
  else groups = [...CATALOG.chains.map((c) => [c.name, c.summary, tasks.filter((t) => t.chain?.id === c.id).sort((a, b) => a.chain.step - b.chain.step)]),
    ["Not in a chain yet", "These tasks stand on their own for now.", tasks.filter((t) => !t.chain).sort(byMaturity)]];
  const box = $("#task-groups"), keep = document.createDocumentFragment();
  Object.values(CARDS).forEach((c) => keep.append(c));
  box.innerHTML = "";
  for (const [name, about, ts] of groups.filter((g) => g[2].length)) {
    const g = document.createElement("section"); g.className = "tgroup";
    g.innerHTML = `<header><h3>${esc(name)} <span class="muted">${ts.length}</span></h3><p class="muted">${esc(about)}</p></header><div class="tgrid"></div>`;
    const grid = g.querySelector(".tgrid"); ts.forEach((t) => grid.append(CARDS[t.id])); box.append(g);
  }
  $("#task-bar").querySelectorAll("[data-group]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.group === groupBy));
  $("#task-bar").querySelectorAll("[data-arms]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.arms === arms));
}
$("#task-bar").innerHTML = `<div class="chips" role="group" aria-label="Group the tasks by"><span class="muted">Group by</span>${[["family", "Skill"], ["maturity", "How far along"], ["chain", "Chain"]].map(([k, n]) => `<button class="chip" type="button" data-group="${k}">${n}</button>`).join("")}</div>
  <div class="chips" role="group" aria-label="Show tasks for"><span class="muted">Arms</span>${[["any", "Any"], ["1", "One"], ["2", "Two"]].map(([k, n]) => `<button class="chip" type="button" data-arms="${k}">${n}</button>`).join("")}</div>`;
$("#task-bar").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; if (b.dataset.group) groupBy = b.dataset.group; if (b.dataset.arms) arms = b.dataset.arms; arrange(); });
$("#task-groups").addEventListener("click", (e) => {
  const go = e.target.closest("[data-open]"); if (go) { e.preventDefault(); openTask(go.dataset.open, true); CARDS[go.dataset.open].scrollIntoView({ block: "start" }); return; }
  const b = e.target.closest(".tthumb, .ttitle"); if (b) openTask(b.closest(".tcard").id.slice(5));
});
arrange();
for (const t of CATALOG.tasks) if (t.clip) {                     // each card's caption follows its clip
  const v = CARDS[t.id].querySelector("video"), say = CARDS[t.id].querySelector(".tcap");
  const line = caption(say, t.clip.map((c) => esc(c.say))), follow = () => line(lineAt(t.clip, v.currentTime));
  v.ontimeupdate = follow; follow();
}
if (/^#task-/.test(location.hash) && CARDS[location.hash.slice(6)]) { openTask(location.hash.slice(6), true); CARDS[location.hash.slice(6)].scrollIntoView(); }
