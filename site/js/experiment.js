// ---- the experiment file --------------------------------------------------------------------------
const setup = CATALOG.setups[0];
$("#setup-map").src = `files/setups/${setup.id}.svg`;
$("#setup-map").alt = `A map from above of ${setup.name}: two arms on one side, the four belts and the turntable.`;
$("#setup-note").textContent = `Our own experiment file produced this map of two YAM arms on the Peg test. It shows the design, and we have not measured it yet. The orange dot is MÖBIUS's camera, and the blue dots are the robot's.`;
$("#setup-files").innerHTML = `<a class="chip" href="files/setups/${setup.id}.toml" download="experiment.toml">experiment.toml</a><span class="muted">Test ${setup.test}</span>`;
