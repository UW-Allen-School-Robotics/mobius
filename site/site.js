// The MÖBIUS site. catalog.js comes from build.py. sketches.js draws the moving sketches.
const $ = (q) => document.querySelector(q);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ---- the tasks -----------------------------------------------------------------------------------
const proofLink = (p) => p.startsWith("catalog/plates/") ? `#plate-${p.split("/")[2]}` : p.replace(/^site\//, "");          // a plate's own check is not on the site, so show the plate
const LEVEL = { sketch: ["Sketch", "We drew it and worked out its sizes."], cad: ["In CAD", "We modelled it and fitted it to the turntable."], simulated: ["Simulated", "A robot did it in simulation."], built: ["Built", "Someone made it and fitted it."], tested: ["Tested", "A real robot ran it."] };
$("#legend").innerHTML = CATALOG.levels.map((l) => `<span><i class="dot ${l}"></i><b>${LEVEL[l][0]}</b> ${LEVEL[l][1]}</span>`).join("");
$("#task-table").innerHTML = `<thead><tr><th>Task</th><th>Skill</th><th>Arms</th><th>Closest task elsewhere</th><th>Status</th></tr></thead><tbody>` + CATALOG.tasks.map((t) => {
  const m = t.match, name = m && `${esc(m.benchmark)}, ${esc(m.task)}`;
  const plate = CATALOG.plates.find((p) => p.tasks.includes(t.id) && !p.clip);          // a plate with its own clip does not show the task's
  return `<tr><td class="withclip">${t.clip ? `<a${plate ? ` href="#plate-${plate.id}" data-show="${t.id}" aria-label="See the plate for: ${esc(t.name)}"` : ""}><video muted loop playsinline preload="none" width="640" height="480" tabindex="-1" aria-hidden="true" poster="clips/${t.id}.webp?v=${t.clip_version}" data-src="clips/${t.id}.mp4?v=${t.clip_version}"></video></a>` : t.picture ? `<a${t.status.proof ? ` href="${esc(proofLink(t.status.proof))}"` : ""}><img src="${esc(t.picture)}" width="640" height="480" alt="Picture: ${esc(t.name)}" loading="lazy"></a>` : ""}<span><b>${esc(t.name)}</b><small>${esc(t.summary)}</small></span></td><td>${esc(t.skill)}</td><td class="nowrap">${t.arms} or more</td>` +
    `<td>${m ? `${m.link ? `<a href="${esc(m.link)}" rel="noopener">${name}</a>` : name}<small>${esc(m.differs)}</small>` : t.easier_than ? `<span class="muted">The easy version of “${esc(CATALOG.tasks.find((o) => o.id === t.easier_than).name)}”</span>` : '<span class="muted">We found no close match</span>'}</td>` +
    `<td><span class="state"><i class="dot ${t.status.level}"></i>${t.status.proof && t.status.level !== "simulated" ? `<a href="${esc(proofLink(t.status.proof))}">${LEVEL[t.status.level][0]}</a>` : LEVEL[t.status.level][0]}</span>${t.simulated ? `<small>A scripted policy finished ${t.simulated.successes} of ${t.simulated.trials} trials. The script knew where the peg was.</small>` : ""}</td></tr>`;
}).join("") + "</tbody>";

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

// ---- the clips -----------------------------------------------------------------------------------
// A clip loads when its card comes near, plays only on screen, and stops for the pause button and for people who ask for less motion.
let paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
const near = new Set(), videos = [...document.querySelectorAll(".withclip video, .clip video, .film video")];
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
