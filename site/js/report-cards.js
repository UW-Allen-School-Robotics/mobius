// ---- the report cards ------------------------------------------------------------------------------
// build.py works out every level and every count from catalog/published, and nobody types one in.
const PUB = CATALOG.published, LV = Object.fromEntries(PUB.levels.map((l) => [l.id, l])), CH = Object.fromEntries(PUB.changes.map((c) => [c.id, c])), RS = Object.fromEntries(PUB.resets.map((r) => [r.id, r]));
const units = (c, n) => c.unit[n === 1 ? 0 : 1], share = (n, all) => `${Math.round(100 * n / all)}%`, then = (g) => g.reset.map((r) => RS[r].name).join(", then ");
const HOW = { measured: "We measured the models", published: "Graded from published sizes", names: "Graded from task names and typical sizes" };
function headline(c) {
  const n = (l) => c.counts[l].likely, easy = n("as-is") + n("small"), top = n("flat-top"), all = `${c.total} ${units(c, 2)}`;
  if (!easy) return `MÖBIUS can likely run ${top} of ${all} on the flat top.`;
  return `MÖBIUS can likely run ${easy} of ${all} as it is or with a small change${top ? `, and ${top} more on the flat top` : ""}.`;
}
function resultLine(m) {
  return `<p class="result"><b>${esc(m.item)}.</b> ${m.level === "simulated" ? `${esc(m.policy)}, finished ${m.successes} of ${m.trials} trials in simulation.` : `A real robot ran it. <a href="scoreboard.html">See the run</a>.`}${m.note ? ` ${esc(m.note)}` : ""}</p>`;
}
function reportCard(c) {
  const shown = PUB.levels.filter((l) => c.counts[l.id].likely), ways = PUB.resets.filter((r) => c.resets[r.id]), all = PUB.levels;
  const bar = `<div class="lvbar" role="img" aria-label="${esc(shown.map((l) => `${l.name}: ${c.counts[l.id].likely}`).join(", "))}">${shown.map((l) => `<i class="lv-${l.id}" style="flex:${c.counts[l.id].likely}" title="${esc(`${l.name}: ${c.counts[l.id].likely} ${units(c, c.counts[l.id].likely)}, ${share(c.counts[l.id].likely, c.total)}`)}">${c.counts[l.id].likely / c.total > 0.04 ? `<b>${c.counts[l.id].likely}</b>` : ""}</i>`).join("")}</div>`;
  const row = (name, key) => `<tr><th scope="row">${name}</th>${all.map((l) => { const n = c.counts[l.id][key]; return `<td>${key === "likely" ? n : n ? `<b>${n}</b>` : '<span class="none">0</span>'}</td>`; }).join("")}</tr>`;
  const table = `<div class="tablewrap"><table class="lvtable"><thead><tr><th></th>${all.map((l) => `<th scope="col" title="${esc(l.summary)}"><i class="sw lv-${l.id}"></i>${esc(l.name)}</th>`).join("")}</tr></thead><tbody>${row("Estimated", "likely")}${row('<span class="mark"><i class="dot simulated"></i>Simulated</span>', "simulated")}${row('<span class="mark"><i class="dot tested"></i>Real robot</span>', "tested")}</tbody></table></div>`;
  const resets = `<div><div class="rsbar" role="img" aria-label="${esc(ways.map((r) => `${r.name}: ${c.resets[r.id]}`).join(", "))}">${ways.map((r) => `<i class="rs-${r.id}" style="flex:${c.resets[r.id]}" title="${esc(`${r.name}: ${c.resets[r.id]}`)}"></i>`).join("")}</div></div><div class="rskey"><b>Resets by</b>${ways.map((r) => `<span title="${esc(r.summary)}"><i class="sw rs-${r.id}"></i>${esc(r.name)} ${c.resets[r.id]}</span>`).join("")}</div>`;
  const marked = Object.fromEntries(c.mark.map((m) => [m.item, m]));
  const item = (i) => marked[i] ? `${esc(i)} <span class="mark"><i class="dot ${marked[i].level}"></i>${marked[i].level === "simulated" ? "Simulated" : "Real robot"}</span>` : esc(i);
  const groups = `<div class="tablewrap"><table class="rgroups"><thead><tr><th>What</th><th>It needs</th><th>Resets by</th><th>Why</th></tr></thead><tbody>${c.group.map((g) => `<tr><td>${g.items.map(item).join(", ")}</td><td><i class="sw lv-${g.level}"></i>${g.needs.length ? g.needs.map((n) => esc(CH[n].name)).join(", ") : esc(LV[g.level].name)}</td><td>${g.reset.length ? esc(then(g)) : '<span class="muted">Not settled</span>'}</td><td>${esc(g.why)}</td></tr>`).join("")}</tbody></table></div>`;
  const ours = CATALOG.tasks.filter((t) => t.match?.benchmark === c.name);
  const own = ours.length ? `<p class="own"><b>Already a MÖBIUS task like it:</b> ${ours.map((t) => `<a href="tasks.html#task-${t.id}">${esc(t.name)}</a>`).join(", ")}</p>` : "";
  return `<details class="rcard" id="card-${c.id}"><summary><span class="who"><h2>${esc(c.name)}</h2><span class="muted">${esc(c.kind)}</span></span>${bar}<span class="many">${c.total}<small>${esc(units(c, c.total))}</small>${c.mark.length ? `<span class="mark"><i class="dot ${c.mark[0].level}"></i>${c.mark.length} ${c.mark[0].level === "simulated" ? "simulated" : "on a robot"}</span>` : ""}</span></summary>
    <div class="rbody"><p class="lead">${esc(headline(c))}</p><p class="how"><span class="chip">${HOW[c.how]}</span></p>${table}${resets}${c.mark.map(resultLine).join("")}${own}${groups}<p class="fine">${esc(c.counted)}. ${esc(c.basis)} Graded ${esc(c.graded)}. <a href="${esc(c.link)}" rel="noopener">${esc(c.name)}</a> is by ${esc(c.by)}.</p></div></details>`;
}
$("#cards-list").innerHTML = PUB.cards.map(reportCard).join("");
$("#levels").innerHTML = PUB.levels.map((l) => `<span title="${esc(l.summary)}"><i class="sw lv-${l.id}"></i>${esc(l.name)}</span>`).join("");
// Tasks and objects are different things, so each has its own count.
const sides = [["Tasks", PUB.cards.filter((c) => c.unit[0] === "task")], ["Object types", PUB.cards.filter((c) => c.unit[0] !== "task")]], sum = (cs, f) => cs.reduce((n, c) => n + f(c), 0);
$("#changes-table").innerHTML = `<table><thead><tr><th>Change</th>${sides.map(([n]) => `<th>${n}</th>`).join("")}<th>State</th></tr></thead><tbody>${PUB.changes.map((x) => `<tr><td><i class="sw lv-${x.level}"></i><b>${esc(x.name)}</b><small>${esc(x.summary)}</small></td>${sides.map(([, cs]) => `<td class="n">${sum(cs, (c) => c.needs[x.id])} of ${sum(cs, (c) => c.total)}</td>`).join("")}<td>${esc(x.state)}</td></tr>`).join("")}</tbody></table>`;
$("#reset-ways").innerHTML = PUB.resets.map((r) => `<div><dt><i class="sw rs-${r.id}"></i>${esc(r.name)}</dt><dd>${esc(r.summary)}</dd></div>`).join("");
const asked = document.getElementById(location.hash.slice(1));
if (asked?.matches(".rcard")) { asked.open = true; asked.scrollIntoView(); }
