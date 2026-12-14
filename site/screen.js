// The MÖBIUS touchscreen, as a working design. Every number here is made up, and the words and codes follow docs/api.md.
const ui = document.getElementById("ui"), fit = document.getElementById("fit");
new ResizeObserver(() => { ui.style.transform = `scale(${fit.clientWidth / 1280})`; }).observe(fit);

const ICON = {
  ready: '<circle cx="22" cy="22" r="18" fill="none" stroke="currentColor" stroke-width="5"/><path d="m13 22 7 7 12-13" fill="none" stroke="currentColor" stroke-width="5"/>',
  moving: '<path d="M38 22a16 16 0 1 1-6-12.500" fill="none" stroke="currentColor" stroke-width="5"/><path d="m34 1 1 12-12-2z" fill="currentColor"/>',
  fault: '<path d="M22 4 42 39H2z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M22 17v10M22 31v4" stroke="currentColor" stroke-width="5"/>',
  rest: '<path d="M14 8v28M30 8v28" stroke="currentColor" stroke-width="8"/>',
};
const icon = (k) => `<svg viewBox="0 0 44 44" aria-hidden="true">${ICON[k]}</svg>`;
const MARK = {
  success: ["a success", '<circle cx="20" cy="20" r="17" fill="#1e7a44"/><path d="m12 20 6 6 11-12" fill="none" stroke="#fff" stroke-width="4"/>'],
  fail: ["a failure", '<rect x="4" y="4" width="32" height="32" rx="4" fill="#fff" stroke="#b3261e" stroke-width="4"/><path d="m13 13 14 14M27 13 13 27" stroke="#b3261e" stroke-width="4"/>'],
  void: ["not counted", '<circle cx="20" cy="20" r="16" fill="none" stroke="#7a848d" stroke-width="4" stroke-dasharray="6 5"/>'],
};
const mark = (k) => `<svg viewBox="0 0 40 40" role="img" aria-label="${MARK[k][0]}">${MARK[k][1]}</svg>`;
const tick = (ok) => `<svg viewBox="0 0 34 34" role="img" aria-label="${ok ? "found" : "missing"}">${ok ? '<circle cx="17" cy="17" r="15" fill="#1e7a44"/><path d="m10 17 5 5 9-10" fill="none" stroke="#fff" stroke-width="4"/>' : '<circle cx="17" cy="17" r="14" fill="none" stroke="#a85a00" stroke-width="4"/><path d="M17 9v10M17 22v4" stroke="#a85a00" stroke-width="4"/>'}</svg>`;

const FILES = [
  { name: "Peg insertion, policy A", what: "The FMB quadrant and 400 trials", code: "MB-43SK0" },
  { name: "Drop test, policy A", what: "The shapes quadrant and 400 trials", code: "MB-BFTXB" },
  { name: "Screw test, policy B", what: "The screw quadrant and 400 trials", code: "MB-CCHFF" },
];
const PEGS = ["round", "hexagon", "rectangle"], PAINT = { round: "#f08c00", hexagon: "#1c62c4", rectangle: "#e03131" };
const PLACE = { corner_A: [254, 254], corner_2: [254, -254], corner_3: [-254, -254], corner_4: [-254, 254], hole: [0, 132], button: null };
const FAULT = {
  jam: { where: "corner_2", say: "A part stopped at the end of belt 2.", todo: ["Reach in at the marked corner.", "Take the part out, and lay it flat on the belt."], wait: "The light beam is still blocked.", clear: "The light beam is clear.", count: "Trial # doesn't count, and it runs again." },
  hole: { where: "hole", say: "A part is stuck in the front hole.", todo: ["Wait until both arms are away.", "Push the part through, or lift it out."], wait: "The light beam is still blocked.", clear: "The light beam is clear.", count: "Trial # counts as a failure." },
  red: { where: "button", say: "Someone pressed the red button.", todo: ["Check that nobody is near the belts or the arms.", "Twist the red button until it springs out."], wait: "The red button is still pressed.", clear: "The red button is out.", count: "Trial # doesn't count, and it runs again." },
};

let s = { page: "choose" }, clock = 0, rnd = 7;
const random = () => (rnd = (rnd * 16807) % 2147483647) / 2147483647;
const go = (page, more = {}) => { s = { ...s, page, since: clock, ...more }; draw(); };
const start = () => ({ trial: 43, won: 29, last: ["success", "success", "fail", "success", "success", "success", "fail", "success", "void", "success"], left: 60, object: "hexagon", turning: 0, warn: false, pausing: false });

function wilson(k, n) { const z = 1.96, p = k / n, d = 1 + z * z / n, c = (p + z * z / 2 / n) / d, h = z * Math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d; return [c - h, c + h].map((v) => Math.round(100 * v)); }

function map(spot) {
  const at = PLACE[spot], dots = s.page === "run" || s.page === "fault" ? [0, 1, 2, 3, 4, 5].map((i) => {
    const u = ((s.page === "run" ? clock : s.since) * 0.035 + i / 6) % 1 * 4, k = Math.floor(u), f = -254 + 508 * (u - k), [x, y] = [[f, 254], [254, -f], [-f, -254], [-254, f]][k];
    return `<circle cx="${x}" cy="${y}" r="20" fill="${PAINT[PEGS[i % 3]]}"/>`; }).join("") : "";
  const belt = (x, y, w, h, n, a, b) => `<rect class="belt" x="${x}" y="${y}" width="${w}" height="${h}"/><text x="${a}" y="${b}">${n}</text>`;
  return `<svg class="map" viewBox="-330 -330 660 660" role="img" aria-label="A map of the belts and the turntable${at ? ", with the fault marked" : ""}. The robot stands at the bottom.">` +
    belt(-315, 198, 513, 112, "A", -60, 254) + belt(198, -198, 112, 513, "2", 254, 60) + belt(-198, -310, 513, 112, "3", 60, -254) + belt(-310, -315, 112, 513, "4", -254, -60) +
    `<circle class="deck" r="192"/><path class="front" d="M0 0-134 134A190 190 0 0 0 134 134z"/><path class="seam" d="M-136-136 136 136M136-136-136 136"/><text x="0" y="126">FMB</text>${dots}${at ? `<circle class="spot" cx="${at[0]}" cy="${at[1]}" r="52"/>` : ""}</svg>`;
}

const frame = (signal, word, what, body, foot) => { ui.dataset.signal = signal; return `<div class="bar">${icon(signal)}<b>${word}</b><span class="what">${what}</span></div>${body}<div class="foot2">${foot}</div>`; };
const button = (to, text, css = "", off = false) => `<button type="button" data-go="${to}" class="${css}"${off ? " disabled" : ""}>${text}</button>`;

const PAGE = {
  choose: () => frame("ready", "Ready", "Choose an experiment", `<div class="body"><div class="list">${FILES.map((f, i) => `<button type="button" data-file="${i}"><span>${f.name}</span><small>${f.what}</small><code>${f.code}</code></button>`).join("")}</div></div>`, button("tools", "Tools")),
  check: () => {
    const all = clock - s.since > 6, rows = [["The FMB quadrant is in front", true, "Seen"], ["Three quadrants are empty", true, "Seen"], ["Round pegs", true, "2 of 2"], ["Hexagon pegs", all, all ? "2 of 2" : "1 of 2"], ["Rectangle pegs", true, "2 of 2"], ["Your robot is connected", true, "Yes"]];
    return frame("ready", "Ready", FILES[s.file].name, `<div class="body two"><div class="col"><h2>${all ? "Everything is in place" : "One thing is missing"}</h2><ul class="checks">${rows.map(([a, ok, b]) => `<li>${tick(ok)}${a}<span>${b}</span></li>`).join("")}</ul></div><div>${map()}</div></div>`,
      button("choose", "Back") + (all ? "" : '<p class="seen" style="align-self:center">Put one hexagon peg on a belt.</p>') + button("begin", "Start", "main", !all));
  },
  run: () => {
    const n = s.trial - 1 - s.last.filter((x) => x === "void").length, [a, b] = wilson(s.won, n);
    return frame(s.turning > 0 ? "moving" : "ready", s.turning > 0 ? "Table is turning" : "Robot is working", `Trial ${s.trial} of 400`, `<div class="body two"><div class="col"><div class="task"><h2>Put the ${s.object} peg through its hole.</h2><div class="meter"><i style="width:${100 * s.left / 60}%"></i></div><span class="seen">${Math.ceil(s.left)} seconds left</span></div>` +
      `<div class="big"><b>${Math.round(100 * s.won / n)}%</b><span>${s.won} of ${n} trials succeeded.<br>The 95% interval is ${a} to ${b}%.</span></div><div class="last" aria-label="The last trials">${s.last.slice(-11).map(mark).join("")}</div>${s.warn ? '<p class="note">The tag reader under the chute missed two tags. Look at it when you can.</p>' : ""}</div><div>${map()}</div></div>`,
      button("pause", s.pausing ? "Pausing after this trial" : "Pause", "", s.pausing) + button("stop", "End run", "warn"));
  },
  fault: () => {
    const f = FAULT[s.fault], ok = clock - s.since > 6;
    return frame("fault", "Needs a person", `Trial ${s.trial} of 400`, `<div class="body two"><div class="col"><h2>${f.say}</h2><ol class="todo">${f.todo.map((t) => `<li>${t}</li>`).join("")}<li>Press resume.</li></ol><p class="seen">${f.count.replace("#", s.trial)}</p></div><div>${f.where === "button" ? '<svg class="map" viewBox="-150 -150 300 300" role="img" aria-label="The red button, with an arrow that shows how to twist it."><circle r="104" fill="#f2c200" stroke="#1b2129" stroke-width="4"/><circle r="70" fill="#d92b2b" stroke="#1b2129" stroke-width="4"/><path d="M-84-84A119 119 0 0 1 84-84" fill="none" stroke="#1b2129" stroke-width="10"/><path d="m100-64-34-4 26-26z" fill="#1b2129"/></svg>' : map(f.where)}</div></div>`,
      button("stop", "End run", "warn") + `<p class="seen" style="align-self:center">${ok ? f.clear : f.wait}</p>` + button("resume", "Resume", "main", !ok));
  },
  paused: () => frame("rest", "Paused", `${s.trial - 1} of 400 trials are done`, `<div class="body two"><div class="col"><h2>The belts and the table are still.</h2><p>You can reach in, change a part or leave the run here overnight. The score so far is in the log.</p></div><div>${map()}</div></div>`, button("stop", "End run", "warn") + button("resume", "Resume", "main")),
  stop: () => frame("rest", "Paused", `${s.trial - 1} of 400 trials are done`, `<div class="body"><div class="col"><h2>Do you want to end this run?</h2><p>The ${s.trial - 1} trials stay in the log. A run that ends early can't go on the scoreboard, because the test needs 400.</p></div></div>`, button("finish", "End run", "warn") + button("resume", "Keep going", "main")),
  done: () => {
    const full = s.trial > 400, n = full ? 400 : s.trial - 1, won = full ? 268 : s.won, [a, b] = wilson(won, n);
    return frame("ready", full ? "Run is finished" : "Run ended early", FILES[s.file ?? 0].name, `<div class="body two"><div class="col"><div class="big"><b>${Math.round(100 * won / n)}%</b><span>${won} of ${n} trials succeeded.<br>The 95% interval is ${a} to ${b}%.</span></div><h3>Success rate for each object</h3><div class="rates">${[["Round peg", 78], ["Hexagon peg", 54], ["Rectangle peg", 69]].map(([k, v]) => `<div><span>${k}</span><div class="meter"><i style="width:${v}%"></i></div><b>${v}%</b></div>`).join("")}</div></div>` +
      `<div class="col"><h3>Where your files are</h3><p>The log, the video and the experiment file are on this MÖBIUS. Open <code>mobius.local</code> on your computer to copy them.</p></div></div>`, button("choose", "Done", "main"));
  },
  tools: () => frame(s.turning > 0 ? "moving" : "ready", s.turning > 0 ? s.moving : "Ready", "Tools", `<div class="body two"><div class="col"><h3>Sensors, live</h3><div class="sense">${["Left hole", "Middle hole", "Right hole", "Chute end", "Corner A", "Corner 2", "Corner 3", "Corner 4", "Chute reader", "Corner reader", "Table lock", "Red button"].map((n, i) => `<div><i class="${i === 10 || (i > 3 && i < 8 && Math.floor(clock * 1.3) % 4 === i - 4 && s.moving === "Belts are running" && s.turning > 0) ? "on" : ""}"></i>${n}</div>`).join("")}</div><p class="seen">A filled circle means that the sensor sees something.</p></div><div class="moves"><button type="button" data-hold="Table is turning">Turn the table once</button><button type="button" data-hold="Belts are running">Run the belts</button><button type="button" data-hold="Light is on">Test the light</button><p class="seen">Keep your hands clear. Hold a button for one second.</p></div></div>`, button("choose", "Back")),
};

let down = false, late = false, said = "";                     // a redraw during a tap would lose the tap, so it waits until the finger lifts
for (const k of ["pointerup", "pointercancel"]) addEventListener(k, () => { down = false; if (late) setTimeout(draw); });
ui.addEventListener("pointerdown", () => { down = true; }, true);

function draw() {
  if (down) { late = true; return; }
  late = false;
  const at = document.activeElement?.dataset?.go;
  ui.innerHTML = PAGE[s.page]();
  const now = ui.querySelector(".bar b").textContent;
  if (now !== said) document.getElementById("say").textContent = said = now;
  if (at) ui.querySelector(`[data-go="${at}"]:not(:disabled)`)?.focus({ preventScroll: true });
}

const GO = {
  begin: () => go("run", start()), pause: () => { s.pausing = true; draw(); }, stop: () => go("stop"), finish: () => go("done"),
  resume: () => go("run", { left: 60, pausing: false, turning: 0 }), choose: () => go("choose"), tools: () => go("tools", { turning: 0, moving: "" }),
};
let hold;
const let_go = () => { clearTimeout(hold); ui.querySelectorAll(".held").forEach((b) => b.classList.remove("held")); };
const press = (b) => { b.classList.add("held"); hold = setTimeout(() => { s.moving = b.dataset.hold; s.turning = 3; draw(); }, 1000); };
ui.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b || b.disabled) return; if (b.dataset.go) GO[b.dataset.go](); if (b.dataset.file) go("check", { file: +b.dataset.file }); });
ui.addEventListener("pointerdown", (e) => { const b = e.target.closest("[data-hold]"); if (b && !(s.turning > 0)) press(b); });
ui.addEventListener("keydown", (e) => { const b = e.target.closest("[data-hold]"); if (b && !e.repeat && (e.key === " " || e.key === "Enter") && !(s.turning > 0)) press(b); });
for (const k of ["pointerup", "pointercancel", "pointerleave", "keyup"]) ui.addEventListener(k, let_go);
document.querySelector(".demo").addEventListener("click", (e) => {
  const k = e.target.dataset.demo; if (!k) return;
  if (s.trial === undefined || !["run", "fault", "paused", "stop"].includes(s.page)) s = { ...s, file: s.file ?? 0, ...start() };
  if (k === "warn") go("run", { warn: true }); else if (k === "end") go("done", { trial: 401 }); else go("fault", { fault: k });
});

const STEP = 0.2;
setInterval(() => {
  clock += STEP;
  const before = s.turning > 0;
  if (s.turning > 0) s.turning -= STEP;
  if (s.page === "run" && !(s.turning > 0)) {
    s.left -= STEP * 4;                                       // the demonstration runs four times as fast as a real trial
    if (s.left < 26 + 20 * ((s.trial * 7) % 5) / 5) {
      const ok = random() < 0.68;
      s.last = [...s.last, ok ? "success" : "fail"]; s.won += ok; s.trial += 1; s.left = 60; s.object = PEGS[Math.floor(random() * 3)];
      if (s.pausing) return go("paused"); s.turning = 2;
    }
  }
  if (s.page === "run" || (s.page === "tools" && (before || s.turning > 0) && !ui.querySelector(".held")) || ((s.page === "check" || s.page === "fault") && Math.abs(clock - s.since - 6.2) < STEP)) draw();
}, STEP * 1000);
draw();
