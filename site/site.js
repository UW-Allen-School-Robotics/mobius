// The MÖBIUS site. catalog.js comes from build.py. sketches.js draws the moving sketches.
const $ = (q) => document.querySelector(q);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ---- the tasks -----------------------------------------------------------------------------------
const proofLink = (p) => p.startsWith("catalog/plates/") ? `#plate-${p.split("/")[2]}` : p.replace(/^site\//, "");          // a plate's own check is not on the site, so show the plate
const LEVEL = { sketch: ["Sketch", "We drew it and worked out its sizes."], cad: ["In CAD", "We modelled it and fitted it to the turntable."], simulated: ["Simulated", "A robot did it in simulation."], built: ["Built", "Someone made it and fitted it."], tested: ["Tested", "A real robot ran it."] };
$("#legend").innerHTML = CATALOG.levels.map((l) => `<span><i class="dot ${l}"></i><b>${LEVEL[l][0]}</b> ${LEVEL[l][1]}</span>`).join("");
// ---- the plates ----------------------------------------------------------------------------------
const TASK = Object.fromEntries(CATALOG.tasks.map((t) => [t.id, t])), PLATE = Object.fromEntries(CATALOG.plates.map((x) => [x.id, x]));
const FILE = (f) => ({ "plate.step": "STEP", "plate_print.stl": "STL to print", "print_pieces.zip": "STL pieces to print", "plate.svg": "", "object.step": "STEP", "object_print.stl": "STL to print", "object.svg": "", "tags.webp": "", "insert.step": "STEP", "insert_print.stl": "STL to print", "insert.svg": "", "tool.svg": "" }[f] ?? f);
const licence = (x) => { const [name, url] = CATALOG.licences[x.license]; return `<a href="${url}" rel="noopener">${name}</a>${x.based_on ? `<br>Based on <a href="${esc(x.based_on.link)}" rel="noopener">${esc(x.based_on.name)}</a>` : ""}`; };
const OBJECT = Object.fromEntries(CATALOG.objects.map((o) => [o.id, o]));
const get = (kind, x) => x.files.filter(FILE).map((f) => `<a class="chip" href="files/${kind}/${x.id}/${f}" download="${x.id}-${f}">${esc(FILE(f))}</a>`).join("");
$("#plate-cards").innerHTML = CATALOG.plates.map((p) => {
  const at = `files/plates/${p.id}/`;
  const shown = p.clip ? [p.id] : p.tasks.filter((t) => TASK[t].clip), drawing = `<img src="${at}plate.svg" alt="Line drawing of the ${esc(p.name)}" loading="lazy">`;
  const clip = shown.length ? `<div class="clip"><video muted loop playsinline preload="none" width="640" height="480"></video><p class="caption"></p>${shown.length > 1 ? `<div class="chips" role="group" aria-label="Which task to show">${shown.map((t) => `<button class="chip" type="button" data-clip="${t}">${esc(TASK[t].name)}</button>`).join("")}</div>` : ""}</div>` : drawing;
  return `<article class="card" id="plate-${p.id}" data-clips="${shown.join(" ")}">${clip}<div class="top"><h3>${esc(p.name)}</h3><span class="state"><i class="dot ${p.status.level}"></i>${LEVEL[p.status.level][0]}</span></div>` +
    `<p>${esc(p.summary)}</p><dl>${p.passive ? `<dt>Use</dt><dd>${esc(p.passive)}</dd>` : `<dt>Task</dt><dd>${p.tasks.map((t) => esc(TASK[t].name)).join(", ")}</dd>`}${p.objects.length ? `<dt>Objects</dt><dd>${p.objects.map((o) => `<a href="#object-${o}">${esc(OBJECT[o].name)}</a>`).join(", ")}</dd>` : ""}${p.hardware?.length ? `<dt>Hardware</dt><dd>${p.hardware.map(esc).join("<br>")}</dd>` : ""}<dt>By</dt><dd>${esc(p.by)}</dd><dt>Licence</dt><dd>${licence(p)}</dd></dl>` +
    `<div class="get">${shown.length ? `<span class="line">${drawing}</span>` : ""}${get("plates", p)}<span class="muted">Fits standard ${p.standard}</span></div></article>`;
}).join("");

// ---- the tasks, as cards ------------------------------------------------------------------------------
// Every task is a card: its clip, what the robot does and how far along it is. A click opens it to show its steps, its plates and its parts.
const FAMILY = Object.fromEntries(CATALOG.families.map((f) => [f.id, f])), CHAIN = Object.fromEntries(CATALOG.chains.map((c) => [c.id, c]));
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
    ${plates.length ? `<dt>Plates</dt><dd>${plates.map((p) => `<a href="#plate-${p.id}">${esc(p.name)}</a>`).join(", ")}</dd>` : `<dt>Plates</dt><dd class="muted">Not in the catalog yet</dd>`}
    ${objs.length ? `<dt>Objects</dt><dd>${objs.map((o) => `<a href="#object-${o.id}">${esc(o.name)}</a>`).join(", ")}</dd>` : ""}
    ${hardware.length ? `<dt>Hardware</dt><dd>${hardware.map(esc).join("<br>")}</dd>` : ""}</dl>
    ${chainRow(t)}
    ${plates.length ? `<div class="get">${plates.map((p) => `<a class="chip" href="#plate-${p.id}">Files for ${esc(p.name)}</a>`).join("")}</div>` : ""}</div>`;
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
  const caption = () => { const c = t.clip.findLast((c) => c.at <= v.currentTime + 0.05)?.say ?? t.clip[0].say; if (say.textContent !== c) say.textContent = c; };
  v.ontimeupdate = caption; caption();
}
if (/^#task-/.test(location.hash) && CARDS[location.hash.slice(6)]) { openTask(location.hash.slice(6), true); CARDS[location.hash.slice(6)].scrollIntoView(); }

// ---- the clips -----------------------------------------------------------------------------------
// A clip loads when its card comes near, plays only on screen, and stops for the pause button and for people who ask for less motion.
let paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
const near = new Set(), videos = [...document.querySelectorAll(".tcard video, .clip video, .film video")];
const run = () => { for (const v of videos) if (near.has(v) && !paused) { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}); } else v.pause(); };
function show(card, id) {
  const v = card.querySelector("video"), say = card.querySelector(".caption"), own = TASK[id] ?? PLATE[id], lines = own.clip;
  v.pause(); v.removeAttribute("src"); v.poster = `clips/${id}.webp?v=${own.clip_version}`; v.dataset.src = `clips/${id}.mp4?v=${own.clip_version}`; v.setAttribute("aria-label", `A short animation of the ${TASK[id] ? "task" : "plate"}: ${own.name}`);
  const caption = () => { const t = lines.findLast((c) => c.at <= v.currentTime + 0.05)?.say ?? lines[0].say; if (say.textContent !== t) say.textContent = t; };
  v.ontimeupdate = caption; v.onseeked = caption; say.textContent = lines[0].say;
  card.querySelectorAll("[data-clip]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.clip === id));
  run();
}
const watch = new IntersectionObserver((es) => { for (const e of es) near[e.isIntersecting ? "add" : "delete"](e.target); run(); }, { rootMargin: "80px" });
for (const v of videos) { const card = v.closest(".card"); if (card) show(card, card.dataset.clips.split(" ")[0]); watch.observe(v); }
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-clip]"), a = e.target.closest("[data-show]");
  if (b) show(b.closest(".card"), b.dataset.clip);
  if (a) show(document.querySelector(a.getAttribute("href")), a.dataset.show);
});
addEventListener("mobius-pause", (e) => { paused = e.detail; run(); });
const tags = (t) => [[t.flat, "flat", "flat"], [t.capsule, "glass capsule", "glass capsules"]].filter((x) => x[0]).map(([n, one, many]) => `${n} ${n > 1 ? many : one}`).join(" and ");
$("#object-cards").innerHTML = CATALOG.objects.map((o) => `<article class="card object" id="object-${o.id}"><div class="pair"><img src="files/objects/${o.id}/object.svg" alt="Line drawing of the ${esc(o.name.toLowerCase())}" loading="lazy">${o.files.includes("tags.webp") ? `<img src="files/objects/${o.id}/tags.webp" alt="The same part, see-through, with its tags: ${tags(o.tags)}" loading="lazy">` : ""}</div><div class="top"><h3>${esc(o.name)}</h3></div><p>${esc(o.summary)}</p>` +
  `<dl><dt>Size</dt><dd>${o.size.join(" × ")} mm</dd><dt>Weight</dt><dd>${o.grams} g if solid</dd>${o.tags ? `<dt>NFC tags</dt><dd>${tags(o.tags)}</dd>` : ""}<dt>Used by</dt><dd>${CATALOG.plates.filter((p) => p.objects.includes(o.id)).map((p) => esc(p.name)).join(", ")}</dd><dt>Licence</dt><dd>${licence(o)}</dd></dl><div class="get">${get("objects", o)}</div></article>`).join("");
const INSERT = Object.fromEntries(CATALOG.inserts.map((x) => [x.id, x])), TOOL = Object.fromEntries(CATALOG.tools.map((x) => [x.id, x]));
const links = (kind, ids, all) => ids.map((i) => `<a href="#${kind}-${i}">${esc(all[i].name)}</a>`).join(", ");
$("#insert-cards").innerHTML = CATALOG.inserts.map((x) => `<article class="card" id="insert-${x.id}"><img src="files/inserts/${x.id}/insert.svg" alt="Line drawing of the ${esc(x.name.toLowerCase())}" loading="lazy"><div class="top"><h3>${esc(x.name)}</h3><span class="state"><i class="dot ${x.status.level}"></i>${LEVEL[x.status.level][0]}</span></div><p>${esc(x.summary)}</p>` +
  `<dl>${x.objects.length ? `<dt>Objects</dt><dd>${links("object", x.objects, OBJECT)}</dd>` : ""}${x.tools.length ? `<dt>Tools</dt><dd>${links("tool", x.tools, TOOL)}</dd>` : ""}${x.hardware?.length ? `<dt>Hardware</dt><dd>${x.hardware.map(esc).join("<br>")}</dd>` : ""}<dt>By</dt><dd>${esc(x.by)}</dd><dt>Licence</dt><dd>${licence(x)}</dd></dl><div class="get">${get("inserts", x)}<span class="muted">Fits standard ${x.standard}</span></div></article>`).join("");
$("#tool-cards").innerHTML = CATALOG.tools.map((x) => `<article class="card" id="tool-${x.id}"><img src="files/tools/${x.id}/tool.svg" alt="Line drawing of the ${esc(x.name.toLowerCase())}" loading="lazy"><div class="top"><h3>${esc(x.name)}</h3></div><p>${esc(x.summary)}</p>` +
  `<dl><dt>Size</dt><dd>${x.size.join(" × ")} mm</dd><dt>Kept in</dt><dd>${x.kept_in.map((k) => PLATE[k] ? links("plate", [k], PLATE) : links("insert", [k], INSERT)).join(", ")}</dd><dt>Task</dt><dd>${x.used_in.map((t) => esc(TASK[t].name)).join(", ")}</dd><dt>By</dt><dd>${esc(x.by)}</dd><dt>Licence</dt><dd>${esc(x.licence_note)}</dd></dl><p class="muted">${esc(x.get)}</p><div class="get"><a class="chip" href="${esc(x.link)}" rel="noopener">${esc(x.by)}'s page</a></div></article>`).join("");

// ---- which part of the catalog is open, so that a link to any card opens the right one -----------------------
const KINDS = [["plates", "Plates"], ["inserts", "Inserts"], ["objects", "Objects"], ["tools", "Tools"]];
function openKind(kind) {
  for (const d of document.querySelectorAll(".shelf")) d.hidden = d.dataset.shelf !== kind;
  $("#kinds").innerHTML = KINDS.map(([k, n]) => `<button class="chip big" type="button" data-open="${k}" aria-pressed="${k === kind}">${n} <span>${CATALOG[k].length}</span></button>`).join("");
}
function follow() {
  const card = /^#(plate|insert|object|tool)-/.test(location.hash) && document.getElementById(location.hash.slice(1));
  if (card) { openKind(card.closest(".shelf").dataset.shelf); card.scrollIntoView(); }
}
$("#kinds").addEventListener("click", (e) => { const b = e.target.closest("[data-open]"); if (b) { openKind(b.dataset.open); $(`[data-open="${b.dataset.open}"]`).focus(); } });
openKind("plates");
addEventListener("hashchange", follow);
document.addEventListener("click", (e) => { const a = e.target.closest('a[href^="#plate-"], a[href^="#insert-"], a[href^="#object-"], a[href^="#tool-"]'); if (a && a.getAttribute("href") === location.hash) follow(); });
follow();
const made = new Set(CATALOG.plates.flatMap((p) => p.tasks));
$("#wanted").innerHTML = CATALOG.tasks.filter((t) => !made.has(t.id) && t.status.level === "sketch").map((t) => `<div class="want">${t.status.proof ? `<a href="${esc(proofLink(t.status.proof))}"><img src="${esc(proofLink(t.status.proof))}" width="1600" height="560" alt="Sketch: ${esc(t.name)}" loading="lazy"></a>` : ""}<b>${esc(t.name)}</b><span>${esc(t.summary)}</span></div>`).join("");

$("#wanted-part").hidden = !$("#wanted").children.length;

// ---- the experiment file --------------------------------------------------------------------------
const setup = CATALOG.setups[0], testOf = (code) => CATALOG.boards.find((b) => b.code === code);
$("#setup-map").src = `files/setups/${setup.id}.svg`;
$("#setup-map").alt = `A map from above of ${setup.name}: two arms on one side, the four belts and the turntable.`;
$("#setup-note").textContent = `Our own experiment file produced this map of two YAM arms on the Peg test. It shows the design, and we have not measured it yet. The orange dot is MÖBIUS's camera, and the blue dots are the robot's.`;
$("#setup-files").innerHTML = `<a class="chip" href="files/setups/${setup.id}.toml" download="experiment.toml">experiment.toml</a><span class="muted">Test ${setup.test}</span>`;

// ---- the scoreboard -------------------------------------------------------------------------------
const pct = (x) => `${Math.round(100 * x)}%`;
function drawBoards(kind) {
  $("#score-kind").innerHTML = [["real", "On hardware"], ["sim", "In simulation"]].map(([k, n]) => `<button class="chip" data-k="${k}" aria-pressed="${k === kind}">${n}</button>`).join("");
  $("#boards").innerHTML = CATALOG.boards.map((b) => {
    const rows = CATALOG.scores.filter((r) => r.test === b.code && r.runs_on === kind);
    const body = rows.map((r) => `<tr><td>${r.place}</td><td><b>${esc(r.robot)}</b><small>${esc(r.policy)} ${esc(r.version)} · ${esc(r.by)}</small></td><td>${r.progress === null ? "–" : pct(r.progress)}</td>` +
      `<td>${pct(r.finished)}<small>${pct(r.range95[0])} to ${pct(r.range95[1])}</small></td><td>${r.median_time_s === null ? "–" : `${r.median_time_s.toFixed(1)} s`}</td><td>${esc(r.proof.level)}</td><td><a href="files/setups/${esc(r.id)}.svg">Map</a></td></tr>`).join("") ||
      `<tr class="none"><td colspan="7">Nobody has recorded a ${kind === "real" ? "hardware" : "simulated"} run yet.</td></tr>`;
    return `<article class="board"><div class="top"><h3>${esc(b.name)}</h3><code>${b.code}</code></div><p>${esc(b.summary)}</p>` +
      `<dl class="facts"><dt>Plate</dt><dd>${b.quadrants.map(esc).join(", ")}</dd><dt>Objects</dt><dd>${b.objects.map((o) => `${o.count} × ${esc(o.name.toLowerCase())}`).join(", ")}</dd><dt>Trials</dt><dd>${b.trials}, with a limit of ${b.time_limit_s} s each</dd>` +
      `<dt>Belt</dt><dd>${b.belt.pick_mm_s ? `${b.belt.pick_mm_s} mm/s` : "Stopped"} during each pick</dd>${b.tabletop ? "<dt>Tabletop</dt><dd>Fitted</dd>" : ""}</dl>` +
      `<div class="tablewrap"><table class="scores"><thead><tr><th></th><th>Robot and policy</th><th>Progress</th><th>Success rate</th><th>Median time</th><th>Proof</th><th>Setup</th></tr></thead><tbody>${body}</tbody></table></div></article>`;
  }).join("");
}
$("#score-kind").addEventListener("click", (e) => { const b = e.target.closest("button[data-k]"); if (b) { drawBoards(b.dataset.k); $(`#score-kind button[data-k="${b.dataset.k}"]`).focus(); } });
drawBoards("real");

// ---- the parts -----------------------------------------------------------------------------------
$("#kit").innerHTML = CATALOG.parts.map((g) => `<div><h3>${esc(g.name)}</h3><ul>` + g.parts.map((x) =>
  `<li><i>${x.qty}×</i><span>${x.link ? `<a href="${esc(x.link)}" rel="noopener">${esc(x.name)}</a>` : esc(x.name)}<small>${esc(x.detail || "")}</small></span></li>`).join("") + "</ul></div>").join("");

// ---- the CAD model ----------------------------------------------------------------------------------
// Autodesk's viewer is heavy and sets cookies, so it loads only when someone asks for it.
$("#cad button").addEventListener("click", () => {
  if (matchMedia("(pointer: coarse)").matches) return open($("#cad").dataset.touch, "_blank", "noopener");   // on a phone, the embedded viewer only offers its app
  const f = document.createElement("iframe");
  Object.assign(f, { src: $("#cad").dataset.src, title: "The MÖBIUS CAD model in Autodesk's viewer", allowFullscreen: true });
  $("#cad").replaceChildren(f);
  f.focus();
});
