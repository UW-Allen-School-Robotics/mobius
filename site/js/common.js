// What every page shares. catalog.js comes from build.py.
const $ = (q) => document.querySelector(q);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

const proofLink = (p) => p.startsWith("catalog/plates/") ? `catalog.html#plate-${p.split("/")[2]}` : p.replace(/^site\//, "");          // a plate's own check is not on the site, so show the plate
const LEVEL = { sketch: ["Sketch", "We drew it and worked out its sizes."], cad: ["In CAD", "We modelled it and fitted it to the turntable."], simulated: ["Simulated", "A robot did it in simulation."], built: ["Built", "Someone made it and fitted it."], tested: ["Tested", "A real robot ran it."] };
const TASK = Object.fromEntries(CATALOG.tasks.map((t) => [t.id, t])), PLATE = Object.fromEntries(CATALOG.plates.map((x) => [x.id, x]));
const FILE = (f) => ({ "plate.step": "STEP", "plate_print.stl": "STL to print", "print_pieces.zip": "STL pieces to print", "plate.svg": "", "object.step": "STEP", "object_print.stl": "STL to print", "object.svg": "", "tags.webp": "", "insert.step": "STEP", "insert_print.stl": "STL to print", "insert.svg": "", "tool.svg": "" }[f] ?? f);
const licence = (x) => { const [name, url] = CATALOG.licences[x.license]; return `<a href="${url}" rel="noopener">${name}</a>${x.based_on ? `<br>Based on <a href="${esc(x.based_on.link)}" rel="noopener">${esc(x.based_on.name)}</a>` : ""}`; };
const OBJECT = Object.fromEntries(CATALOG.objects.map((o) => [o.id, o]));
const get = (kind, x) => x.files.filter(FILE).map((f) => `<a class="chip" href="files/${kind}/${x.id}/${f}" download="${x.id}-${f}">${esc(FILE(f))}</a>`).join("");
const FAMILY = Object.fromEntries(CATALOG.families.map((f) => [f.id, f])), CHAIN = Object.fromEntries(CATALOG.chains.map((c) => [c.id, c]));
const INSERT = Object.fromEntries(CATALOG.inserts.map((x) => [x.id, x])), TOOL = Object.fromEntries(CATALOG.tools.map((x) => [x.id, x]));

// A report card's letter, and how many of its tasks earn each one.
const badge = (g, size = "") => `<b class="grade g${g[0]} ${size}" aria-label="Grade ${g}">${g}</b>`;
function gradeStrip(c) {
  const all = Object.entries(c.letters).filter((x) => x[1]);
  return `<span class="strip" role="img" aria-label="${all.map(([g, n]) => `${g}: ${n}`).join(", ")}">${all.map(([g, n]) => `<i class="g${g}" style="flex:${n}" title="${g}: ${n} of ${c.total}">${n / c.total > 0.12 ? `${g} ${n}` : ""}</i>`).join("")}</span>`;
}

// A caption that changes with its animation keeps room for its longest line, so the page around it never moves.
// It lays every line in the same place and shows one. The result is a function that takes the number of the line to show.
function caption(el, lines) {
  el.classList.add("lines");
  el.innerHTML = lines.map((l) => `<span>${l}</span>`).join("");
  let at = -1;
  return (i) => { if (i !== at) { el.children[at]?.classList.remove("on"); el.children[i].classList.add("on"); at = i; } };
}
const lineAt = (clip, time) => Math.max(0, clip.findLastIndex((c) => c.at <= time + 0.05));
