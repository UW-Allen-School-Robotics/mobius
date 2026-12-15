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
