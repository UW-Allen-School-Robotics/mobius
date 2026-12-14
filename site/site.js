// The MÖBIUS site. catalog.js comes from build.py. sketches.js draws the moving sketches.
const $ = (q) => document.querySelector(q);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ---- the tasks -----------------------------------------------------------------------------------
const LEVEL = { sketch: ["Sketch", "We drew it and worked out its sizes."], cad: ["In CAD", "We modelled it and fitted it to the turntable."], simulated: ["Simulated", "A robot did it in simulation."], built: ["Built", "Someone made it and fitted it."], tested: ["Tested", "A real robot ran it."] };
$("#legend").innerHTML = CATALOG.levels.map((l) => `<span><i class="dot ${l}"></i><b>${LEVEL[l][0]}</b> ${LEVEL[l][1]}</span>`).join("");
$("#task-table").innerHTML = `<thead><tr><th>Task</th><th>Skill</th><th>Arms</th><th>Closest task elsewhere</th><th>Status</th></tr></thead><tbody>` + CATALOG.tasks.map((t) => {
  const m = t.match, name = m && `${esc(m.benchmark)}, ${esc(m.task)}`;
  return `<tr><td><b>${esc(t.name)}</b><small>${esc(t.summary)}</small></td><td>${esc(t.skill)}</td><td class="nowrap">${t.arms} or more</td>` +
    `<td>${m ? `${m.link ? `<a href="${esc(m.link)}" rel="noopener">${name}</a>` : name}<small>${esc(m.differs)}</small>` : t.easier_than ? `<span class="muted">The easy version of “${esc(CATALOG.tasks.find((o) => o.id === t.easier_than).name)}”</span>` : '<span class="muted">We found no close match</span>'}</td>` +
    `<td><span class="state"><i class="dot ${t.status.level}"></i>${t.status.proof && t.status.level !== "simulated" ? `<a href="${esc(t.status.proof.replace(/^site\//, ""))}">${LEVEL[t.status.level][0]}</a>` : LEVEL[t.status.level][0]}</span>${t.simulated ? `<small>A scripted policy finished ${t.simulated.successes} of ${t.simulated.trials} trials. The script knew where the peg was.</small>` : ""}</td></tr>`;
}).join("") + "</tbody>";

// ---- the plates ----------------------------------------------------------------------------------
const TASK = Object.fromEntries(CATALOG.tasks.map((t) => [t.id, t]));
const FILE = (f) => ({ "plate.step": "STEP", "plate_print.stl": "STL to print", "plate.svg": "", "object.step": "STEP", "object_print.stl": "STL to print", "object.svg": "" }[f] ?? f);
const OBJECT = Object.fromEntries(CATALOG.objects.map((o) => [o.id, o]));
const get = (kind, x) => x.files.filter(FILE).map((f) => `<a class="chip" href="files/${kind}/${x.id}/${f}" download="${x.id}-${f}">${esc(FILE(f))}</a>`).join("");
$("#plate-cards").innerHTML = CATALOG.plates.map((p) => {
  const at = `files/plates/${p.id}/`;
  return `<article class="card"><img src="${at}plate.svg" alt="Line drawing of the ${esc(p.name)}" loading="lazy"><div class="top"><h3>${esc(p.name)}</h3><span class="state"><i class="dot ${p.status.level}"></i>${LEVEL[p.status.level][0]}</span></div>` +
    `<p>${esc(p.summary)}</p><dl><dt>Task</dt><dd>${p.tasks.map((t) => esc(TASK[t].name)).join(", ")}</dd><dt>Objects</dt><dd>${p.objects.map((o) => `<a href="#object-${o}">${esc(OBJECT[o].name)}</a>`).join(", ")}</dd>${p.hardware?.length ? `<dt>Hardware</dt><dd>${p.hardware.map(esc).join("<br>")}</dd>` : ""}<dt>By</dt><dd>${esc(p.by)}</dd></dl>` +
    `<div class="get">${get("plates", p)}<span class="muted">Fits standard ${p.standard}</span></div></article>`;
}).join("");
$("#object-cards").innerHTML = CATALOG.objects.map((o) => `<article class="card object" id="object-${o.id}"><img src="files/objects/${o.id}/object.svg" alt="Line drawing of the ${esc(o.name.toLowerCase())}" loading="lazy"><div class="top"><h3>${esc(o.name)}</h3></div><p>${esc(o.summary)}</p>` +
  `<dl><dt>Size</dt><dd>${o.size.join(" × ")} mm</dd><dt>Weight</dt><dd>${o.grams} g if solid</dd><dt>Used by</dt><dd>${CATALOG.plates.filter((p) => p.objects.includes(o.id)).map((p) => esc(p.name)).join(", ")}</dd></dl><div class="get">${get("objects", o)}</div></article>`).join("");
const made = new Set(CATALOG.plates.flatMap((p) => p.tasks));
$("#wanted").innerHTML = CATALOG.tasks.filter((t) => !made.has(t.id) && t.status.level === "sketch").map((t) => `<div class="want"><b>${esc(t.name)}</b><span>${esc(t.summary)}</span></div>`).join("");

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
