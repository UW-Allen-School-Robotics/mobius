// ---- the clips -----------------------------------------------------------------------------------
// A clip loads when its card comes near, plays only on screen, and stops for the pause button and for people who ask for less motion.
let paused = matchMedia("(prefers-reduced-motion: reduce)").matches;
const near = new Set(), videos = [...document.querySelectorAll(".tcard video, .clip video, .film video")];
const run = () => { for (const v of videos) if (near.has(v) && !paused) { if (!v.src) v.src = v.dataset.src; v.play().catch(() => {}); } else v.pause(); };
function show(card, id) {
  const v = card.querySelector("video"), say = card.querySelector(".caption"), own = TASK[id] ?? PLATE[id], lines = own.clip;
  v.pause(); v.removeAttribute("src"); v.poster = `clips/${id}.webp?v=${own.clip_version}`; v.dataset.src = `clips/${id}.mp4?v=${own.clip_version}`; v.setAttribute("aria-label", `A short animation of the ${TASK[id] ? "task" : "plate"}: ${own.name}`);
  const mine = card.dataset.clips.split(" "), clips = mine.map((k) => (TASK[k] ?? PLATE[k]).clip), first = clips.slice(0, mine.indexOf(id)).flat().length;      // room for every clip this card can show
  const line = caption(say, clips.flat().map((c) => esc(c.say))), follow = () => line(first + lineAt(lines, v.currentTime));
  v.ontimeupdate = follow; v.onseeked = follow; line(first);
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
