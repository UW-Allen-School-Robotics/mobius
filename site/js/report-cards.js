// ---- the report cards ------------------------------------------------------------------------------
// build.py works out every letter and every count from the facts in catalog/published, and nobody types one in.
const PUB = CATALOG.published, LV = Object.fromEntries(PUB.levels.map((l) => [l.id, l])), RS = Object.fromEntries(PUB.resets.map((r) => [r.id, r])), LETTERS = PUB.grades.map((g) => g.id);
const units = (c, n) => c.unit[n === 1 ? 0 : 1], cap = (s) => s[0].toUpperCase() + s.slice(1);
const HOW = { measured: "We measured the models", published: "Graded from published sizes", names: "Graded from task names and typical sizes" };
function gradeIf(c) {
  if (c.after !== c.grade) return `<b>${c.after} if</b> ${c.by.map((k) => esc(PUB.lifts[k])).join(", and ")}.`;
  const u = c.ups[0];
  return u ? `<b>${u.count} ${units(c, u.count)} go${u.count === 1 ? "es" : ""} from ${u.start} to ${u.end} if</b> ${esc(PUB.lifts[u.change])}.` : "";
}
function resultLine(m) {
  return `<p class="result"><b>${esc(m.item)}.</b> ${m.level === "simulated" ? `${esc(m.policy)}, finished ${m.successes} of ${m.trials} trials in simulation.` : `A real robot ran it. <a href="scoreboard.html">See the run</a>.`}${m.note ? ` ${esc(m.note)}` : ""}</p>`;
}
// The same policy in both scenes, side by side.
function sideBySide(c, marks) {
  const code = [...new Set(marks.map((m) => m.see).filter(Boolean))].map((s, i) => `<a href="https://github.com/UW-Allen-School-Robotics/mobius/tree/main/${s}" rel="noopener">${i ? "and here" : "Every trial is here"}</a>`).join(" ");
  return `<section class="ran"><h3>The same policy in both scenes, in simulation</h3><p>${esc(marks[0].policy)}, finished these trials. The scores show no clear difference between the scenes.</p>
    <div class="tablewrap"><table class="spec"><thead><tr><th>Task</th><th>MÖBIUS's flat top</th><th>${esc(c.name)}'s own scene</th></tr></thead><tbody>${marks.map((m) => `<tr><td>${esc(m.item)}${m.note ? `<small>${esc(m.note)}</small>` : ""}</td><td>${m.successes} of ${m.trials}</td><td>${m.home_successes} of ${m.home_trials}</td></tr>`).join("")}</tbody></table></div>
    <p class="fine">${esc(c.name)}'s own rules scored every trial above.${c.also ? ` ${esc(c.also)}` : ""} ${code}.</p></section>`;
}
function reportCard(c) {
  const marked = Object.fromEntries(c.mark.map((m) => [m.item, m])), lift = gradeIf(c), both = c.mark.filter((m) => m.home_trials);
  const item = (i) => marked[i] ? `${esc(i)} <span class="mark"><i class="dot ${marked[i].level}"></i>${marked[i].level === "simulated" ? "Simulated" : "Real robot"}</span>` : esc(i);
  const row = (g) => `<tr><td>${g.grade ? badge(g.grade, "small") : "–"}</td><td>${g.items.map(item).join(", ")}</td><td>${g.grade === "B" ? "The turntable can bring its fixture. " : ""}${esc(g.unsuited ?? g.start ?? g.why)}${g.better ? `<span class="if"><b>${g.better.grade} if</b> ${esc(PUB.lifts[g.better.change])}.</span>` : ""}</td><td>${g.reset.length ? esc(g.reset.map((r) => RS[r].name).join(", then ")) : "Not settled"}<small>${esc(LV[g.level].name)}</small></td></tr>`;
  const groups = `<div class="tablewrap"><table class="rgroups"><thead><tr><th>Grade</th><th>What</th><th>Why</th><th>Reset, and what holds it</th></tr></thead><tbody>${c.group.map(row).join("")}</tbody></table></div>`;
  const ours = c.more ?? CATALOG.tasks.filter((t) => t.match?.benchmark === c.name).map((t) => t.id);
  const own = ours.length ? `<p class="own"><b>${c.more ? "MÖBIUS tasks that go further" : "Already a MÖBIUS task like it"}:</b> ${ours.map((t) => `<a href="tasks.html#task-${t}">${esc(TASK[t].name)}</a>`).join(", ")}</p>` : "";
  return `<details class="rcard" id="card-${c.id}"><summary>${badge(c.grade)}<span class="who"><h2>${esc(c.name)}</h2><span class="muted">${esc(c.kind)}</span></span>
    <span class="say"><span>${esc(c.says)}${c.grade === "A+" ? ` ${esc(c.adds)}` : ""}${c.ran ? ` ${esc(c.ran)}` : ""}</span>${lift ? `<span class="if">${lift}</span>` : ""}</span><span class="many">${gradeStrip(c)}<small>${c.total} ${esc(units(c, c.total))}${c.mark.length ? `, ${c.mark.length} ${c.mark[0].level === "simulated" ? "simulated" : "on a real robot"}` : ""}</small></span></summary>
    <div class="rbody"><p class="how"><span class="chip">${HOW[c.how]}</span></p>${both.length ? sideBySide(c, both) : ""}${c.mark.filter((m) => !both.includes(m)).map(resultLine).join("")}${own}${groups}<p class="fine">${esc(c.counted)}. ${esc(c.basis)} Graded ${esc(c.graded)}. <a href="${esc(c.link)}" rel="noopener">${esc(c.name)}</a> is by ${esc(c.by)}.</p></div></details>`;
}
$("#grade-key").innerHTML = PUB.grades.map((g) => `<div>${badge(g.id)}<dt>${esc(g.name)}</dt><dd>${esc(g.summary)}</dd></div>`).join("");
$("#cards-list").innerHTML = PUB.cards.map(reportCard).join("");
const raised = {};
for (const c of PUB.cards) if (c.unit[0] === "task") for (const u of c.ups) (raised[u.change] ||= []).push([c, u]);
$("#lifts").innerHTML = `<table class="spec"><thead><tr><th>The change</th><th>Tasks it raises</th><th>Where</th></tr></thead><tbody>${Object.entries(raised).map(([k, xs]) => [k, xs, xs.reduce((n, x) => n + x[1].count, 0)]).sort((a, b) => b[2] - a[2]).map(([k, xs, n]) => `<tr><td>${esc(cap(PUB.lifts[k]))}</td><td>${n}</td><td>${[...new Set(xs.map((x) => x[0].name))].map(esc).join(", ")}</td></tr>`).join("")}</tbody></table>`;
$("#limits").innerHTML = `<table class="spec"><thead><tr><th>Where</th><th>What fits</th><th>How we know</th></tr></thead><tbody>${PUB.limits.map((l) => `<tr><td>${esc(l.what)}</td><td>${esc(l.size)}</td><td>${esc(l.source)}</td></tr>`).join("")}</tbody></table>`;
$("#reset-ways").innerHTML = PUB.resets.map((r) => `<div><dt>${esc(r.name)}</dt><dd>${esc(r.summary)}</dd></div>`).join("");
const asked = document.getElementById(location.hash.slice(1));
if (asked?.matches(".rcard")) { asked.open = true; asked.scrollIntoView(); }
