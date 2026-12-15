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
