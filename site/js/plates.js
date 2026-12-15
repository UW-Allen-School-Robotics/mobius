// ---- the plates ----------------------------------------------------------------------------------
$("#plate-cards").innerHTML = CATALOG.plates.map((p) => {
  const at = `files/plates/${p.id}/`;
  const shown = p.clip ? [p.id] : p.tasks.filter((t) => TASK[t].clip), drawing = `<img src="${at}plate.svg" alt="Line drawing of the ${esc(p.name)}" loading="lazy">`;
  const clip = shown.length ? `<div class="clip"><video muted loop playsinline preload="none" width="640" height="480"></video><p class="caption"></p>${shown.length > 1 ? `<div class="chips" role="group" aria-label="Which task to show">${shown.map((t) => `<button class="chip" type="button" data-clip="${t}">${esc(TASK[t].name)}</button>`).join("")}</div>` : ""}</div>` : drawing;
  return `<article class="card" id="plate-${p.id}" data-clips="${shown.join(" ")}">${clip}<div class="top"><h3>${esc(p.name)}</h3><span class="state"><i class="dot ${p.status.level}"></i>${LEVEL[p.status.level][0]}</span></div>` +
    `<p>${esc(p.summary)}</p><dl>${p.passive ? `<dt>Use</dt><dd>${esc(p.passive)}</dd>` : `<dt>Task</dt><dd>${p.tasks.map((t) => esc(TASK[t].name)).join(", ")}</dd>`}${p.objects.length ? `<dt>Objects</dt><dd>${p.objects.map((o) => `<a href="#object-${o}">${esc(OBJECT[o].name)}</a>`).join(", ")}</dd>` : ""}${p.hardware?.length ? `<dt>Hardware</dt><dd>${p.hardware.map(esc).join("<br>")}</dd>` : ""}<dt>By</dt><dd>${esc(p.by)}</dd><dt>Licence</dt><dd>${licence(p)}</dd></dl>` +
    `<div class="get">${shown.length ? `<span class="line">${drawing}</span>` : ""}${get("plates", p)}<span class="muted">Fits standard ${p.standard}</span></div></article>`;
}).join("");
const tags = (t) => [[t.flat, "flat", "flat"], [t.capsule, "glass capsule", "glass capsules"]].filter((x) => x[0]).map(([n, one, many]) => `${n} ${n > 1 ? many : one}`).join(" and ");
$("#object-cards").innerHTML = CATALOG.objects.map((o) => `<article class="card object" id="object-${o.id}"><div class="pair"><img src="files/objects/${o.id}/object.svg" alt="Line drawing of the ${esc(o.name.toLowerCase())}" loading="lazy">${o.files.includes("tags.webp") ? `<img src="files/objects/${o.id}/tags.webp" alt="The same part, see-through, with its tags: ${tags(o.tags)}" loading="lazy">` : ""}</div><div class="top"><h3>${esc(o.name)}</h3></div><p>${esc(o.summary)}</p>` +
  `<dl><dt>Size</dt><dd>${o.size.join(" × ")} mm</dd><dt>Weight</dt><dd>${o.grams} g if solid</dd>${o.tags ? `<dt>NFC tags</dt><dd>${tags(o.tags)}</dd>` : ""}<dt>Used by</dt><dd>${CATALOG.plates.filter((p) => p.objects.includes(o.id)).map((p) => esc(p.name)).join(", ")}</dd><dt>Licence</dt><dd>${licence(o)}</dd></dl><div class="get">${get("objects", o)}</div></article>`).join("");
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
  if (KINDS.some(([k]) => `#${k}` === location.hash)) return openKind(location.hash.slice(1));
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
