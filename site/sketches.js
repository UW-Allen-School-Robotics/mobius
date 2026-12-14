// Three moving sketches of MÖBIUS from above: the loop, the turning deck and a quadrant being swapped.
// Sizes are in millimetres from the CAD. The robot's side is at the bottom, and belt A runs left to right.
(() => {
  const INK = "#1b2129", TEAL = "#12697a", PART = { round: "#f08c00", hexagon: "#1c62c4", rectangle: "#e03131" };
  const rad = (d) => (d * Math.PI) / 180, clamp = (v) => Math.min(1, Math.max(0, v));
  const ease = (v) => { v = clamp(v); return v * v * (3 - 2 * v); };
  const mix = (a, b, v) => [a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v];
  const hex = (r) => [...Array(6)].map((_, i) => `${(r * Math.cos(rad(60 * i))).toFixed(1)},${(r * Math.sin(rad(60 * i))).toFixed(1)}`).join(" ");
  const shape = (kind, cls, grow = 0) => kind === "round" ? `<circle class="${cls}" r="${16.2 + grow}"/>` : kind === "hexagon" ? `<polygon class="${cls}" points="${hex(17 + grow)}"/>`
    : `<rect class="${cls}" x="${-16.2 - grow}" y="${-10.4 - grow}" width="${32.4 + 2 * grow}" height="${20.8 + 2 * grow}"/>`;
  const at = (el, [x, y], turn = 0, size = 1) => el.setAttribute("transform", `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${turn.toFixed(1)}) scale(${size.toFixed(3)})`);

  // ---- the deck -----------------------------------------------------------------------------------
  const R = 195, MID = 62, HOLES = { round: -48, hexagon: 0, rectangle: 48 };
  const a0 = rad(45.15), px = (R * Math.cos(a0)).toFixed(1), py = (R * Math.sin(a0)).toFixed(1);
  const QUAD = `M-${px} ${py} A${R} ${R} 0 0 0 ${px} ${py} L${MID} ${MID} L-${MID} ${MID} Z`;             // the front quadrant, toward the robot
  const face = {
    plain: () => Object.entries(HOLES).map(([k, x]) => `<g transform="translate(${x} 154)">${shape(k, "hole", 1.5)}</g>`).join(""),
    peg: () => `<rect class="block" x="-76" y="126" width="152" height="56" rx="3"/>` + face.plain(),
    screw: () => [-48, 0, 48].map((x) => `<g transform="translate(${x} 154)"><circle class="hole" r="15.5"/><circle class="thread" r="13"/></g>`).join(""),
    lid: () => face.plain() + `<g class="lid"><rect class="lidface" x="-74" y="128" width="148" height="52" rx="4"/><path class="spring" d="M-66 124l5-8 5 8 5-8 5 8M46 124l5-8 5 8 5-8 5 8"/></g>`,
    maze: () => [-48, 0, 48].map((x) => `<g transform="translate(${x} 154)"><circle class="hole" r="17"/><path class="pin" d="M0 17v-8"/></g>`).join(""),
    own: () => `<g transform="translate(0 154)"><path class="star" d="M0-25 7-8 25-7 11 5 16 23 0 13-16 23-11 5-25-7-7-8Z"/></g>`,
  };
  const quadrant = (kind, turn, cls = "") => `<g class="quad ${cls}" data-kind="${kind}" transform="rotate(${turn})"><path class="plate" d="${QUAD}"/>${face[kind]()}<circle class="thumb" cx="0" cy="100" r="8"/></g>`;
  const hub = `<rect class="middle" x="-66" y="-66" width="132" height="132" rx="3"/><rect class="post" x="-12" y="-12" width="24" height="24"/>`;
  const deck = (kinds) => kinds.map((k, i) => quadrant(k, -90 * i)).join("") + hub;

  // ---- a robot arm from above: two links from its base to a hand --------------------------------------
  // The hand sits on the end of the second link and points the same way: its wrist is at the link's end, and its fingers close round the part.
  const WRIST = 46;
  const ARM = `<path class="link back"/><path class="link"/><circle class="joint"/><circle class="joint"/><g class="hand"><rect class="wrist" x="-13" y="26" width="26" height="24" rx="4"/><rect class="palm" x="-37" y="16" width="74" height="15" rx="4"/><rect x="-35" y="-19" width="13" height="38" rx="3"/><rect x="22" y="-19" width="13" height="38" rx="3"/></g>`;
  function reach(g, base, hand, side, l1 = 215, l2 = 215 + WRIST) {
    const [back, link, j0, j1, grip] = g.children, dx = hand[0] - base[0], dy = hand[1] - base[1], n = Math.hypot(dx, dy) || 1, d = Math.min(n, l1 + l2 - 2);
    const along = (l1 * l1 - l2 * l2 + d * d) / (2 * d), up = Math.sqrt(Math.max(0, l1 * l1 - along * along));
    const e = [base[0] + (dx * along - side * up * dy) / n, base[1] + (dy * along + side * up * dx) / n];
    const f = [(hand[0] - e[0]) / l2, (hand[1] - e[1]) / l2], w = [hand[0] - f[0] * WRIST, hand[1] - f[1] * WRIST];      // the second link's direction, and the wrist
    const p = `M${base[0]} ${base[1]}L${e[0].toFixed(1)} ${e[1].toFixed(1)}L${w[0].toFixed(1)} ${w[1].toFixed(1)}`;
    back.setAttribute("d", p); link.setAttribute("d", p);
    for (const [c, q, r] of [[j0, base, 30], [j1, e, 19]]) { c.setAttribute("cx", q[0].toFixed(1)); c.setAttribute("cy", q[1].toFixed(1)); c.setAttribute("r", r); }
    grip.setAttribute("transform", `translate(${hand[0].toFixed(1)} ${hand[1].toFixed(1)}) rotate(${((Math.atan2(f[0], -f[1]) * 180) / Math.PI).toFixed(1)})`);
  }

  // ---- 1. the loop: every part rides the same endless route --------------------------------------------
  function loop(svg) {
    const belt = (turn) => `<g transform="rotate(${turn})"><rect class="frame" x="-284" y="198" width="508" height="112" rx="3"/><rect class="belt" x="-279" y="203" width="498" height="102"/><path class="slats" d="M-279 254H219"/></g>`;
    const scoop = (turn) => `<path class="scoop" transform="rotate(${turn})" d="M206 310H230A80 80 0 0 0 310 230V192H298V228A70 70 0 0 1 228 298H206Z"/>`;
    const chute = (turn) => `<g transform="rotate(${turn})"><path class="chute" d="M70 114h138v80H70z"/><path class="chutemouth" d="M198 118v72"/></g>`;
    const beam = (turn) => `<g class="beam" transform="rotate(${turn})"><path d="M196 200V308"/><circle cx="196" cy="200" r="6"/><circle cx="196" cy="308" r="6"/></g>`;
    const badge = (n, x, y, kind) => `<g class="badge ${kind}" transform="translate(${x} ${y})"><circle r="19"/><text y="8">${n}</text></g>`;
    svg.innerHTML = `<rect class="board" x="-381" y="-400" width="762" height="1100" rx="4"/>${[0, -90, 180, 90].map(belt).join("")}${[0, -90, 180, 90].map(scoop).join("")}` +
      `<rect class="square" x="-192" y="-192" width="384" height="384"/>${chute(0)}${chute(180)}${[0, -90, 180, 90].map(beam).join("")}<rect class="reader" x="136" y="130" width="34" height="48" rx="5"/><rect class="reader" x="-322" y="-300" width="14" height="60" rx="4"/><g class="riding"></g><g class="deck">${deck(["peg", "screw", "lid", "maze"])}</g><g class="beam under"><path d="M-72 133V175M-24 133V175M24 133V175M72 133V175"/></g><circle class="lens" r="17"/><circle class="lens eye" r="7"/><circle class="ping" cx="0" cy="154" r="24"/>` +
      `<rect class="riser" x="-275" y="494" width="250" height="120" rx="4"/><rect class="riser" x="25" y="494" width="250" height="120" rx="4"/><g class="arm">${ARM}</g><g class="arm">${ARM}</g><g class="held"></g>${badge(1, -196, -336, "b1")}${badge(2, 153, 102, "b2")}${badge(2, -316, -330, "b2")}${badge(3, 34, -34, "b3")}` +
      `<g class="tally" transform="translate(-335 -448)"><text y="22">Score</text><text class="big" x="96" y="26" data-score>0</text><text x="352" y="22">Resets by a person</text><text class="big" x="642" y="26">0</text></g>`;
    const [armL, armR] = svg.querySelectorAll(".arm"), riding = svg.querySelector(".riding"), held = svg.querySelector(".held"), ping = svg.querySelector(".ping"), score = svg.querySelector("[data-score]"), slats = svg.querySelectorAll(".slats"), beams = [...svg.querySelectorAll(".beam")], readers = [...svg.querySelectorAll(".reader")];
    const N = 7, STEP = 4.2, TOTAL = N * STEP, KINDS = ["round", "hexagon", "rectangle"], PICK = [-120, 254], MEET = [10, 352];
    const parts = [...Array(N)].map((_, i) => { const k = KINDS[i % 3], g = document.createElementNS("http://www.w3.org/2000/svg", "g"); g.innerHTML = shape(k, "part " + k); riding.append(g); return { k, g, i }; });
    // the belts' route, from the chute's mouth on belt 2 round to the pick on belt A
    const c = 254, r = 62, seg = [];
    const line = (a, b) => seg.push({ l: Math.hypot(b[0] - a[0], b[1] - a[1]), f: (u) => [...mix(a, b, u), (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI] });
    const bend = (x, y, from) => seg.push({ l: (r * Math.PI) / 2, f: (u) => [x + r * Math.cos(rad(from - 90 * u)), y + r * Math.sin(rad(from - 90 * u)), from - 90 * u - 90] });
    line([c, 154], [c, -c + r]); bend(c - r, -c + r, 0); line([c - r, -c], [-c + r, -c]); bend(-c + r, -c + r, -90); line([-c, -c + r], [-c, c - r]); bend(-c + r, c - r, -180); line([-c + r, c], PICK);
    const len = seg.reduce((a, s) => a + s.l, 0), RIDE = TOTAL - STEP * 1.12;                          // the rest of the time, the part is in a hand, a hole or the chute
    const onBelt = (u) => { let d = u * len; for (const s of seg) { if (d <= s.l) return s.f(d / s.l); d -= s.l; } return seg[seg.length - 1].f(1); };
    const key = (u, ks) => { for (let i = 1; i < ks.length; i++) if (u <= ks[i][0]) return mix(ks[i - 1][1], ks[i][1], ease((u - ks[i - 1][0]) / (ks[i][0] - ks[i - 1][0]))); return ks[ks.length - 1][1]; };
    const handL = (u) => key(u, [[0, PICK], [.26, MEET], [.36, MEET], [.6, [-150, 330]], [.86, PICK], [1, PICK]]);
    const handR = (u, hole, last) => key(u, [[0, mix(last, MEET, .35)], [.24, MEET], [.36, MEET], [.66, hole], [.76, hole], [1, mix(hole, MEET, .35)]]);
    const holeOf = (k) => [HOLES[k], 154];
    return (t) => {
      const now = t / STEP, turn = Math.floor(now), u = now - turn;                                     // which part the robot works on, and how far along
      const who = (n) => parts[((-n % N) + N * 1000) % N];
      const me = who(turn), hole = holeOf(me.k);
      const L = handL(u), Rh = handR(u, hole, holeOf(who(turn - 1).k));
      reach(armL, [-150, 554], L, -1, 178, 178 + WRIST); reach(armR, [150, 554], Rh, 1, 204, 204 + WRIST);
      const spots = [];
      for (const p of parts) {
        // how long ago this part was picked
        let age = ((turn + p.i) % N + N) % N * STEP + u * STEP;
        const h = holeOf(p.k), v = age / STEP;
        let pos, size = 1, box = riding, show = 1;
        if (v < .3) { pos = [...handL(v), 0]; box = held; }
        else if (v < .72) { pos = [...handR(v, h, h), 0]; box = held; }
        else if (v < .88) { const q = (v - .72) / .16; pos = [...h, 0]; size = 1 - .5 * q; show = 1 - q; box = held; }
        else if (v < 1.12) { const q = (v - .88) / .24; pos = [...mix([110, 154], [c, 154], q), 0]; size = .8 + .2 * q; }  // under the deck, then out of the chute's mouth
        else pos = onBelt((age - 1.12 * STEP) / RIDE);
        if (p.g.parentNode !== box) box.append(p.g);
        if (box === riding) spots.push(pos);
        at(p.g, pos, (pos[2] || 0) * (v >= 1.12 ? 1 : 0), size);
        p.g.setAttribute("opacity", show.toFixed(2));
      }
      const near = (x, y, r) => spots.some((s) => Math.hypot(s[0] - x, s[1] - y) < r);                // what the sensors notice right now
      [[196, 254], [254, -196], [-196, -254], [-254, 196]].forEach(([x, y], i) => beams[i].classList.toggle("seen", near(x, y, 20)));
      beams[4].classList.toggle("seen", u > .72 && u < .86);
      readers[0].classList.toggle("seen", u > .88 || near(153, 154, 34)); readers[1].classList.toggle("seen", near(-285, -262, 46));
      const q = clamp((u - .72) / .26);
      ping.setAttribute("cx", hole[0]); ping.setAttribute("r", 20 + 34 * q); ping.setAttribute("opacity", q > 0 && q < 1 ? (1 - q).toFixed(2) : 0);
      score.textContent = turn + (u > .74 ? 1 : 0);
      for (const s of slats) s.setAttribute("stroke-dashoffset", (-(t * len) / RIDE % 36).toFixed(1));
    };
  }

  // ---- 2. the deck turns to the next task ---------------------------------------------------------------
  const TASKS = [["peg", "Insert a peg", "from FMB"], ["screw", "Screw a part through", "as in FurnitureBench"], ["lid", "Hold a lid open", "as in DuoBench"], ["maze", "Steer through a maze", "new in MÖBIUS"]];
  const HAND = `<g class="hand solo"><rect x="-26" y="-14" width="11" height="28" rx="2"/><rect x="15" y="-14" width="11" height="28" rx="2"/><path d="M-26 14h52v10h-18v60h-16v-60h-18z"/></g>`;
  function turning(svg, say) {
    svg.innerHTML = `<g class="deck turn">${deck(TASKS.map((x) => x[0]))}</g><path class="sweep" d="M-206 118A238 238 0 0 0-118 206"/><path class="sweep head" d="M-136 182l18 24-30 0z"/><g class="work"></g><g class="lidhand">${HAND}</g><g class="parthand">${HAND}</g>`;
    const spin = svg.querySelector(".turn"), quads = [...svg.querySelectorAll(".quad")], work = svg.querySelector(".work"), ph = svg.querySelector(".parthand"), lh = svg.querySelector(".lidhand"), lid = svg.querySelector(".lid"), sweeps = svg.querySelectorAll(".sweep");
    work.innerHTML = shape("hexagon", "part hexagon") + `<g class="screwpart"><circle class="part round" r="15"/><circle class="part round core" r="12"/><path class="slot" d="M-8 0h16"/></g>` + shape("hexagon", "part hexagon") + shape("round", "part round");
    const HOLD = 3.4, MOVE = 1.1, STEP = HOLD + MOVE;
    let said = -1;
    return (t) => {
      const n = Math.floor(t / STEP), u = t - n * STEP, k = n % 4, go = ease((u - HOLD) / MOVE), w = clamp(u / HOLD);
      spin.setAttribute("transform", `rotate(${(90 * (n % 4 + go)).toFixed(2)})`);
      quads.forEach((q, i) => q.classList.toggle("live", u < HOLD && i === k));
      for (const s of sweeps) s.setAttribute("opacity", u > HOLD ? 1 : 0);
      if (said !== k) { said = k; say(TASKS[k]); }
      const home = [0, 330], hole = [0, 154], inn = ease(w / .25), drop = clamp((w - .62) / .14), out = ease((w - .8) / .2);
      let p = mix(home, hole, inn), turn = 0;
      if (TASKS[k][0] === "screw") turn = 270 * ease((w - .25) / .37);
      if (TASKS[k][0] === "maze" && w > .25 && w < .62) { const q = (w - .25) / .37; p = [hole[0] + 11 * Math.sin(q * Math.PI * 3), hole[1] - 5 * Math.sin(q * Math.PI * 4)]; }
      const back = w > .8 ? mix(hole, home, out) : p;
      at(ph, back, TASKS[k][0] === "screw" ? (turn % 90) - 20 : 0);
      ph.setAttribute("opacity", u > HOLD ? 0 : 1);
      [...work.children].forEach((e, i) => { e.setAttribute("opacity", i === k && u < HOLD ? (1 - drop).toFixed(2) : 0); at(e, p, turn * 2, 1 - .5 * drop); });
      const open = TASKS[k][0] === "lid" && u < HOLD ? ease(w / .2) * (1 - ease((w - .82) / .18)) : 0;
      lid.setAttribute("transform", `translate(0 ${(-58 * open).toFixed(1)})`);
      at(lh, mix([215, 250], [78, 154 - 58 * open], ease(w / .12) * (1 - ease((w - .9) / .1))), -60);
      lh.setAttribute("opacity", TASKS[k][0] === "lid" && u < HOLD ? 1 : 0);
    };
  }

  // ---- 3. one quadrant comes off and another goes on --------------------------------------------------------
  function swap(svg, say) {
    svg.innerHTML = `<g class="deck"><path class="hubplate" d="M-120 0A126 126 0 0 1 120 0A126 126 0 0 1-120 0"/><circle class="hubpin" cx="100" cy="-40" r="6"/><circle class="hubpin" cx="100" cy="40" r="6"/>${quadrant("peg", 0)}${quadrant("screw", 90)}${quadrant("lid", 180)}` +
      `<g class="slide">${quadrant("plain", -90, "live")}</g><g class="slide">${quadrant("own", -90, "live mine")}</g>${hub}<g class="key"><circle class="thumb" r="11"/><path class="grip" d="M-7 0h14M0-7v14"/></g></g>`;
    const [off, on] = svg.querySelectorAll(".slide"), key = svg.querySelector(".key");
    for (const s of [off, on]) s.querySelector(".thumb").remove();
    let said = -1;
    return (t) => {
      const T = 8.4, u = (t % T) / T, out = ease((u - .18) / .2), inn = ease((u - .42) / .2), over = ease((u - .95) / .05), lift = ease((u - .06) / .1) * (1 - ease((u - .64) / .1));
      off.setAttribute("transform", `translate(${(250 * out).toFixed(1)} ${(-46 * out).toFixed(1)}) rotate(${(-10 * out).toFixed(1)})`);
      off.setAttribute("opacity", u > .95 ? over : 1 - ease((u - .34) / .08));
      if (u > .95) off.setAttribute("transform", "");
      on.setAttribute("transform", `translate(${(250 * (1 - inn)).toFixed(1)} ${(46 * (1 - inn)).toFixed(1)}) rotate(${(10 * (1 - inn)).toFixed(1)})`);
      on.setAttribute("opacity", u > .95 ? 1 - over : ease((u - .38) / .08));
      at(key, [100 + 34 * lift, -64 * lift], 540 * lift, 1 + .25 * lift);
      const s = u < .18 ? 0 : u < .42 ? 1 : u < .64 ? 2 : 3;
      if (s !== said) { said = s; say(["Undo one thumbscrew", "Take the quadrant off", "Slide yours in", "Tighten the thumbscrew"][s]); }
    };
  }

  // ---- run only what is on screen, and hold still for people who ask for less motion --------------------------
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const label = (id) => (x) => { const el = document.getElementById(id); el.innerHTML = Array.isArray(x) ? `<b>${x[1]}</b> ${x[2]}` : `<b>${x}</b>`; };
  const shows = [["sk-loop", (s) => loop(s), 15.9], ["sk-turn", (s) => turning(s, label("sk-turn-say")), 1.6], ["sk-swap", (s) => swap(s, label("sk-swap-say")), 2.6]].map(([id, make, pose]) => {
    const svg = document.getElementById(id), draw = make(svg), me = { draw, t: pose, on: false };
    draw(pose);
    new IntersectionObserver(([e]) => { me.on = e.isIntersecting; }, { rootMargin: "60px" }).observe(svg);
    return me;
  });
  let paused = still.matches, last = 0;
  const buttons = document.querySelectorAll(".pause-all");            // every one of them stops the sketches and the clips
  const mark = () => { for (const b of buttons) { b.textContent = paused ? "Play the animations" : "Pause the animations"; b.setAttribute("aria-pressed", paused); } dispatchEvent(new CustomEvent("mobius-pause", { detail: paused })); };
  for (const b of buttons) b.addEventListener("click", () => { paused = !paused; mark(); });
  mark();
  requestAnimationFrame(function frame(ms) {
    const dt = Math.min(.05, (ms - last) / 1000); last = ms;
    if (!paused) for (const s of shows) if (s.on) s.draw((s.t += dt));
    requestAnimationFrame(frame);
  });
})();
