// ---- the front page --------------------------------------------------------------------------------
// The site was one long page until December 2026. Links to its old sections go to the page that has them now.
const OLD = { tasks: "tasks", novel: "new-tasks", published: "report-cards", how: "how", experiment: "experiment", scores: "scoreboard", plates: "catalog", design: "add", build: "build" };
const was = location.hash.slice(1), kind = was.split("-")[0], moved = OLD[was] ? `${OLD[was]}.html` : kind === "task" ? `tasks.html#${was}` : kind === "card" ? `report-cards.html#${was}` : ["plate", "insert", "object", "tool"].includes(kind) ? `catalog.html#${was}` : "";
if (moved) location.replace(moved);

$("#task-count").textContent = CATALOG.tasks.length;
$("#mosaic").innerHTML = ["sprung-lid", "gears", "cabinet-pack", "maze-3d", "knob-hold", "set-a-dial", "fmb-insertion", "squeeze", "take-apart"].map((id) => TASK[id]).map((t) =>
  `<a href="tasks.html#task-${t.id}"><span class="film"><video muted loop playsinline preload="none" width="640" height="480" poster="clips/${t.id}.webp?v=${t.clip_version}" data-src="clips/${t.id}.mp4?v=${t.clip_version}" aria-hidden="true"></video></span><b>${esc(t.name)}</b></a>`).join("");
$("#drawings").innerHTML = ["fmb-quadrant", "knob-quadrant", "maze-quadrant", "drawer-quadrant"].map((id) => `<a href="catalog.html#plate-${id}"><img src="files/plates/${id}/plate.svg" alt="${esc(PLATE[id].name)}" loading="lazy"></a>`).join("");
$("#catalog-say").textContent = `${CATALOG.plates.length} plates, ${CATALOG.inserts.length} inserts and ${CATALOG.objects.length} objects`;
$("#home-map").src = `files/setups/${CATALOG.setups[0].id}.svg`;
$("#card-count").textContent = CATALOG.published.cards.length;
$("#minicards").innerHTML = CATALOG.published.cards.map((c) => `<a href="report-cards.html#card-${c.id}">${badge(c.grade, "small")}${esc(c.name)}</a>`).join("");
$("#gline").innerHTML = CATALOG.published.grades.map((g) => `<span><b>${g.id}</b> ${esc(g.name)}</span>`).join("");
