"""Check the MÖBIUS catalog, and write site/catalog.js and the site's pages.

    uv run --python 3.12 python build.py            # check, then write
    uv run --python 3.12 python build.py --check    # fail when site/catalog.js or a page is out of date

It refuses an unknown lever, setting, task or object, an entry with no proof, a plate or an object that failed its check or changed after
it, and a missing file. It also copies the plates' and objects' files into site/files, draws each setup,
and works out every run's score from its log.
"""
import hashlib
import json
import shutil
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import experiment  # noqa: E402
import pages  # noqa: E402
import published  # noqa: E402
import score  # noqa: E402

OUT = ROOT / "site" / "catalog.js"
PLATE_KINDS = ("quadrant", "deck", "wide-quadrant", "wide-half", "wide-three-quarter", "wide-deck")        # tools/check_plate.py checks each kind
LEVELS = ["sketch", "cad", "simulated", "built", "tested"]
# The licences that a catalog entry may carry: what a card says, and where the licence is
LICENCES = {"CC-BY-4.0": ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"), "CC-BY-SA-4.0": ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"),
            "CC-BY-NC-SA-4.0": ("CC BY-NC-SA 4.0", "https://creativecommons.org/licenses/by-nc-sa/4.0/")}


def load(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def main():
    bad = []
    levers = load(ROOT / "levers.toml")["lever"]
    allowed = {x["id"]: {s["id"] for s in x["settings"]} for x in levers}

    def check(where, picks):
        for lever, setting in picks.items():
            if lever not in allowed:
                bad.append(f"{where}: no lever is called {lever!r}")
            elif setting not in allowed[lever]:
                bad.append(f"{where}: {lever} has no setting {setting!r}")

    for x in levers:
        check(f"levers.toml, {x['id']}", x.get("needs", {}))
    tasks = []
    clips = json.loads((ROOT / "site" / "clips" / "captions.json").read_text())

    def add_clip(x, where):
        """A clip is optional, and it needs its film, its still and its captions. A task has one, and a plate that shares its task can have its own."""
        if x["id"] not in clips:
            return
        x["clip"] = [dict(at=c["at"], say=c["say"].rstrip(".") + ".") for c in clips[x["id"]]["captions"]]
        film = [ROOT / "site" / "clips" / f"{x['id']}{end}" for end in (".mp4", ".webp")]
        bad.extend(f"{where}: {f.relative_to(ROOT)} does not exist" for f in film if not f.exists())
        if film[0].exists():                             # a new film gets a new address, so no browser keeps showing the old one
            x["clip_version"] = hashlib.sha256(film[0].read_bytes()).hexdigest()[:8]

    def add_picture(x):
        """A task with no clip yet can show a still, site/img/task-<id>.webp, in the same place."""
        still = ROOT / "site" / "img" / f"task-{x['id']}.webp"
        if "clip" not in x and still.exists():
            x["picture"] = f"img/{still.name}?v={hashlib.sha256(still.read_bytes()).hexdigest()[:8]}"
    for p in sorted((ROOT / "catalog" / "tasks").glob("*/entry.toml")):
        t = load(p) | {"id": p.parent.name}
        where = f"tasks/{t['id']}"
        add_clip(t, where)
        add_picture(t)
        for key in ("name", "order", "summary", "skill", "arms", "levers", "status"):
            if key not in t:
                bad.append(f"{where}: {key} is missing")
        check(where, t.get("levers", {}))
        level, proof = t.get("status", {}).get("level"), t.get("status", {}).get("proof")
        if level not in LEVELS:
            bad.append(f"{where}: {level!r} is not one of {', '.join(LEVELS)}")
        sim = t.get("simulated")
        if level == "simulated" and not sim:
            bad.append(f"{where}: simulated needs a [simulated] record of its trials")
        if sim is not None and (set(sim) != {"environment", "policy", "trials", "successes", "arm_height_mm", "date"} or not 0 < sim.get("successes", 0) <= sim.get("trials", 0)):
            bad.append(f"{where}: [simulated] needs environment, policy, trials, successes, arm_height_mm and date, with at least one success")
        if level in LEVELS and level != "sketch" and not proof:
            bad.append(f"{where}: {level} needs a proof")
        if proof and not proof.startswith("http") and not (ROOT / proof).exists():
            bad.append(f"{where}: the proof {proof} does not exist")
        if "match" in t and t["match"].get("kind") not in ("direct", "skill"):
            bad.append(f"{where}: match.kind is direct or skill")
        tasks.append(t)
    tasks.sort(key=lambda t: t.get("order", 99))
    ids = {t["id"] for t in tasks}
    families = load(ROOT / "catalog" / "families.toml")["family"]
    chains = load(ROOT / "catalog" / "chains.toml")["chain"]
    fams, links = {f["id"] for f in families}, {c["id"] for c in chains}
    bad += [f"catalogue: {k} needs id, name and summary" for k in (*families, *chains) if not {"id", "name", "summary"} <= set(k)]
    bad += [f"chains.toml, {c['id']}: kind is ladder or sequence" for c in chains if c.get("kind") not in ("ladder", "sequence")]
    bad += [f"chains.toml, {c['id']}: it needs a short name" for c in chains if not c.get("short")]
    for t in tasks:
        if t.get("family") not in fams:
            bad.append(f"tasks/{t['id']}: family is one of {', '.join(sorted(fams))}")
        c = t.get("chain")
        if c is not None and (set(c) != {"id", "step"} or c["id"] not in links or not isinstance(c["step"], int)):
            bad.append(f"tasks/{t['id']}: chain needs an id from chains.toml and a whole-number step")
    for c in chains:                                      # a chain's steps run 1, 2, 3 with none missing
        steps = sorted(t["chain"]["step"] for t in tasks if t.get("chain", {}).get("id") == c["id"])
        if steps != list(range(1, len(steps) + 1)) or len(steps) < 2:
            bad.append(f"chains.toml, {c['id']}: its tasks' steps are {steps}, and they should run 1, 2, 3 with at least two")
    bad += [f"tasks/{t['id']}: easier_than names no task: {t['easier_than']!r}" for t in tasks if t.get("easier_than", t["id"]) not in ids]
    def checked(d, where, cad, tool):
        """What an item's fit check says about its CAD, or None."""
        step, seen = d / cad, d / "check.json"
        if not step.exists() or not seen.exists():
            bad.append(f"{where}: it needs {cad} and the check's check.json. Run tools/{tool}.")
            return None
        c = json.loads(seen.read_text())
        if c["sha256"] != hashlib.sha256(step.read_bytes()).hexdigest():
            bad.append(f"{where}: {cad} changed after its check. Run tools/{tool} again.")
        sim = d / "meta.yaml"                            # a simulation model is built from the same STEP file
        if sim.exists() and f"step_sha256: {hashlib.sha256(step.read_bytes()).hexdigest()}" not in sim.read_text():
            bad.append(f"{where}: {cad} changed after its simulation model. Run tools/build_sim.py again.")
        return c

    def common(d, e, where, keys):
        bad.extend(f"{where}: {key} is missing" for key in keys if key not in e)
        level, proof = e.get("status", {}).get("level"), e.get("status", {}).get("proof")
        if e.get("license") not in LICENCES:
            bad.append(f"{where}: its license is one of {', '.join(LICENCES)}")
        if e.get("license", "CC-BY-4.0") != "CC-BY-4.0" and not e.get("based_on", {}).keys() >= {"name", "link"}:
            bad.append(f"{where}: {e.get('license')} needs based_on, with the name and link of the work that asks for it")
        if level not in LEVELS[1:]:
            bad.append(f"{where}: its status is one of {', '.join(LEVELS[1:])}")
        if not proof or (not proof.startswith("http") and not (d / proof).exists()):
            bad.append(f"{where}: the proof {proof!r} does not exist")

    objects = []
    for p in sorted((ROOT / "catalog" / "objects").glob("*/entry.toml")):
        d, e = p.parent, load(p)
        where = f"objects/{d.name}"
        common(d, e, where, ("name", "by", "summary", "print", "license", "status"))
        tags = e.get("tags")
        if tags is not None and (set(tags) != {"flat", "capsule"} or not all(isinstance(v, int) and v >= 0 for v in tags.values()) or not sum(tags.values())):
            bad.append(f"{where}: tags needs flat and capsule, with at least one tag")
        if e.get("status", {}).get("level") == "simulated":
            bad.append(f"{where}: an object can't be simulated by itself. Its task can.")
        c = checked(d, where, "object.step", "check_object.py")
        if c:
            if not c["ok"]:
                bad.append(f"{where}: the object did not pass its check")
            objects.append(e | dict(id=d.name, size=c["size"], grams=c["grams"], files=[f for f in ("object.step", "object_print.stl", "object.svg", "tags.webp") if (d / f).exists()]))
    things = {o["id"] for o in objects}
    known, plates = {t["id"] for t in tasks}, []
    for p in sorted((ROOT / "catalog" / "plates").glob("*/entry.toml")):
        d, e = p.parent, load(p)
        where = f"plates/{d.name}"
        common(d, e, where, ("name", "kind", "standard", "by", "summary", "tasks", "objects", "print", "license", "status"))
        bad += [f"{where}: no object is called {o!r}" for o in e.get("objects", []) if o not in things]
        if e.get("status", {}).get("level") == "simulated" and not any("simulated" in t for t in tasks if t["id"] in e.get("tasks", [])):
            bad.append(f"{where}: none of its tasks has run in simulation")
        bad += [f"{where}: no task is called {t!r}" for t in e.get("tasks", []) if t not in known]
        if bool(e.get("passive")) == bool(e.get("tasks")):
            bad.append(f"{where}: a plate has at least one task. A plate that only holds things has tasks = [] and passive, which says what it is for.")
        if e.get("kind") not in PLATE_KINDS:
            bad.append(f"{where}: kind is one of {', '.join(PLATE_KINDS)}")
        if e.get("machine", "standard") != "standard":
            bad.append(f"{where}: machine is standard, or left out for a plate that also fits the white flat top")
        c = checked(d, where, "plate.step", "check_plate.py")
        if c is None:
            continue
        if not c["ok"] or c["standard"] != e.get("standard"):
            bad.append(f"{where}: the plate did not pass the fit check for standard {e.get('standard')}")
        bad += [f"{where}: {f} does not exist" for f in e.get("extra_files", []) if not (d / f).exists()]
        files = [f for f in ("plate.step", "plate_print.stl", "plate.svg", *e.get("extra_files", [])) if (d / f).exists()]
        plates.append(e | dict(id=d.name, files=files))
        add_clip(plates[-1], where)
    tools = []
    for p in sorted((ROOT / "catalog" / "tools").glob("*/entry.toml")):
        d, e = p.parent, load(p)
        where = f"tools/{d.name}"
        bad += [f"{where}: {key} is missing" for key in ("name", "by", "summary", "size", "kept_in", "used_in", "link", "get", "licence_note") if key not in e]
        bad += [f"{where}: no task is called {t!r}" for t in e.get("used_in", []) if t not in known]
        if not (d / "tool.svg").exists():
            bad.append(f"{where}: tool.svg does not exist")
        tools.append(e | dict(id=d.name, files=["tool.svg"]))
    inserts = []
    for p in sorted((ROOT / "catalog" / "inserts").glob("*/entry.toml")):
        d, e = p.parent, load(p)
        where = f"inserts/{d.name}"
        common(d, e, where, ("name", "standard", "by", "summary", "objects", "tools", "print", "license", "status"))
        bad += [f"{where}: no object is called {o!r}" for o in e.get("objects", []) if o not in things]
        bad += [f"{where}: no tool is called {t!r}" for t in e.get("tools", []) if t not in {x["id"] for x in tools}]
        c = checked(d, where, "insert.step", "check_insert.py")
        if c is None:
            continue
        if not c["ok"] or c["standard"] != e.get("standard"):
            bad.append(f"{where}: the insert did not pass the fit check for standard {e.get('standard')}")
        bad += [f"{where}: {f} does not exist" for f in e.get("extra_files", []) if not (d / f).exists()]
        inserts.append(e | dict(id=d.name, files=[f for f in ("insert.step", "insert_print.stl", "insert.svg", *e.get("extra_files", [])) if (d / f).exists()]))
    inserts.sort(key=lambda e: (e["id"] != "blank-insert", e["name"]))
    homes = {x["id"] for x in plates + inserts}
    bad += [f"tools/{t['id']}: nothing is called {k!r}" for t in tools for k in t.get("kept_in", []) if k not in homes]
    order = {t["id"]: t.get("order", 99) for t in tasks}
    plates.sort(key=lambda e: min([order.get(t, 99) for t in e.get("tasks", [])] or [99]))
    boards = []
    for p in sorted((ROOT / "catalog" / "tests").glob("*.toml")):
        t, wrong = load(p), []
        pinned = experiment.pin_test(t, f"tests/{p.stem}", wrong)
        bad += wrong
        if pinned:
            names = {x["id"]: x["name"] for x in plates + objects}
            boards.append(dict(id=p.stem, code=experiment.code(pinned), name=t["name"], summary=t["summary"], trials=t["trials"], time_limit_s=t["time_limit_s"], turning=experiment.TURNING[t["turning"]], tabletop=t["tabletop"],
                               quadrants=[names[q["plate"]] for q in pinned["quadrants"] if q["plate"] in names], objects=[dict(name=names[o], count=n) for o, n in t["objects"].items()], belt=t["belt"], may_use=t["may_use"]))
    setups, maps = [], {}
    for p in sorted((ROOT / "experiments").glob("*/experiment.toml")):
        wrong, missing, pinned = experiment.check(p.parent)
        bad += [f"experiments/{p.parent.name}: {x}" for x in wrong]
        if pinned:
            maps[p.parent.name] = experiment.plan(load(p), pinned["test"])
            setups.append(dict(id=p.parent.name, name=pinned["experiment"], test=pinned["test_code"], missing=len(missing)))
    rows = []
    for p in sorted((ROOT / "results").glob("*/")):
        wrong, row = score.entry(p)
        bad += [f"results/{p.name}: {x}" for x in wrong]
        if row:
            rows.append(row)
            maps[p.name] = experiment.plan(load(p / "experiment.toml"), json.loads((p / "experiment.lock").read_text())["test"])
    rows = score.places(rows)
    cards = published.cards(ROOT / "catalog", ROOT / "results", bad)
    parts = load(ROOT / "parts.toml")["group"]
    for g in parts:
        for x in g["parts"]:
            if not x.get("name") or not isinstance(x.get("qty"), int):
                bad.append(f"parts.toml, {g['name']}: a part needs a name and a whole qty")
    if bad:
        sys.exit("\n".join(bad))
    text = "// Written by build.py. Edit the TOML files instead.\nconst CATALOG = " + json.dumps(dict(levels=LEVELS, licences=LICENCES, levers=levers, families=families, chains=chains, tasks=tasks, plates=plates, inserts=inserts, objects=objects, tools=tools, boards=boards, setups=setups, scores=rows, parts=parts, published=cards), ensure_ascii=False, indent=1) + ";\n"
    written = {OUT: text} | {ROOT / "site" / p.name: pages.render(p, text) for p in sorted((ROOT / "pages").glob("*.html"))}
    if "--check" in sys.argv:
        old = [f"site/{p.name}" for p, t in written.items() if not p.exists() or p.read_text() != t]
        if old:
            sys.exit(f"{', '.join(old)} {'is' if len(old) == 1 else 'are'} out of date. Run build.py.")
    else:
        for p, t in written.items():
            p.write_text(t)
        for kind, items in (("plates", plates), ("inserts", inserts), ("objects", objects), ("tools", tools)):
            served = ROOT / "site" / "files" / kind
            shutil.rmtree(served, ignore_errors=True)
            for e in items:
                (served / e["id"]).mkdir(parents=True)
                for f in e["files"]:
                    shutil.copy(ROOT / "catalog" / kind / e["id"] / f, served / e["id"] / f)
        served = ROOT / "site" / "files" / "setups"
        shutil.rmtree(served, ignore_errors=True)
        served.mkdir(parents=True)
        for k, svg in maps.items():
            (served / f"{k}.svg").write_text(svg)
        for s in setups:
            shutil.copy(ROOT / "experiments" / s["id"] / "experiment.toml", served / f"{s['id']}.toml")
    print(f"{len(tasks)} tasks, {len(plates)} plates, {len(inserts)} inserts, {len(objects)} objects, {len(tools)} tools, {len(levers)} levers, {len(boards)} tests, {len(setups)} setups, {len(rows)} runs, {len(cards['cards'])} report cards and {sum(len(g['parts']) for g in parts)} parts pass")


if __name__ == "__main__":
    main()
