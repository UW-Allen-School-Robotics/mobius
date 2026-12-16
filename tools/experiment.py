"""Check an experiment file, pin it to exact designs, and draw its setup. docs/experiment-format.md explains the format.

    uv run --python 3.12 python tools/experiment.py check experiments/two-yam-arms      # says what is wrong or missing
    uv run --python 3.12 python tools/experiment.py lock experiments/two-yam-arms       # writes experiment.lock
    uv run --python 3.12 python tools/experiment.py map experiments/two-yam-arms        # writes setup.svg

It needs only Python. Positions are in millimetres in the MÖBIUS frame: the origin is the middle of the square, on the board's top. The robot
stands on the -X side, +Y is on its left, and Z points up.
"""
import hashlib
import json
import math
import sys
import tomllib
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA, STANDARD = "mobius-experiment/1", 1
TURNING = {"same": "the first quadrant stays in front", "random": "a random quadrant each trial", "in order": "the next quadrant each trial", "robot": "the robot asks for each turn"}
MAY_USE = ("task", "camera", "events", "table", "belts", "ask")
KNOWN = ("design", "estimated", "measured")
BLANK = "blank"
TEST = {"name": str, "summary": str, "quadrants": list, "objects": dict, "turning": str, "belt": dict, "time_limit_s": (int, float), "trials": int, "may_use": list, "tabletop": bool, "inserts": list, "tools": list, "facts": dict}
NEEDS = ("quadrants", "objects", "turning", "belt", "time_limit_s", "trials", "may_use", "tabletop")
TOP = {"schema", "name", "by", "runs_on", "use_test", "test", "robot", "machine", "seed", "notify", "census"}
NOTIFY, WHEN_MISSING, NO_ANSWER = ("fault", "parts", "ended"), ("ask", "go_on", "wait"), ("wait", "go_on", "end")
ARM = {"id", "model", "gripper", "side", "base", "known"}
CAMERA = {"id", "model", "on", "at", "look_at", "mount", "image", "fps", "fov_deg", "known"}


def load(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def code(test):
    """The short name of a test. Two tests have the same code only when everything in them is the same."""
    n, out = int.from_bytes(hashlib.sha256(canonical(test)).digest()[:5], "big"), ""
    for _ in range(5):
        out, n = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"[n % 32] + out, n // 32
    return "MB-" + out


def point(p, where, bad, extra=()):
    """A place is a table with x, y and z."""
    if not isinstance(p, dict) or not {"x", "y", "z"} <= set(p) or set(p) - {"x", "y", "z", *extra} or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in p.values()):
        bad.append(f"{where}: give x, y and z in millimetres" + (f", and {', '.join(extra)} in degrees if you need it" if extra else ""))
        return False
    return True


def pin_test(t, where, bad):
    """Turn a test's names into exact designs. The result holds only what two scores must share."""
    bad += [f"{where}: {k} is not a setting of a test" for k in t if k not in TEST]
    bad += [f"{where}: {k} is missing" for k in NEEDS if k not in t]
    bad += [f"{where}: {k} has the wrong type" for k, v in t.items() if k in TEST and (not isinstance(v, TEST[k]) or TEST[k] is not bool and isinstance(v, bool))]
    if bad:
        return None
    seen = lambda d: json.loads((d / "check.json").read_text()).get("shape", {}) if (d / "check.json").exists() else {}
    quadrants = []
    names = [q.get("plate") if isinstance(q, dict) else q for q in t["quadrants"]]
    deck = [n for n in names if (ROOT / "catalog" / "plates" / str(n) / "entry.toml").exists() and load(ROOT / "catalog" / "plates" / str(n) / "entry.toml").get("kind") in ("deck", "wide-deck")]
    if deck and len(names) != 1:
        bad.append(f"{where}: {deck[0]} covers the whole turntable, so it is the only plate in the list")
    elif not deck and len(names) != 4:
        bad.append(f"{where}: the table has four quadrants. Use \"{BLANK}\" for an empty one.")
    for n, q in enumerate(t["quadrants"], 1):
        q = {"plate": q} if isinstance(q, str) else dict(q)
        plate = q.get("plate")
        if set(q) - {"plate", "task"}:
            bad.append(f"{where}: quadrant {n} takes a plate and a task")
        if plate == BLANK:
            quadrants.append({"plate": BLANK})
            continue
        d = ROOT / "catalog" / "plates" / str(plate)
        if not (d / "entry.toml").exists():
            bad.append(f"{where}: no plate is called {plate!r}")
            continue
        entry = load(d / "entry.toml")
        if entry.get("passive"):                              # it only holds things, so it has no trials of its own
            if "task" in q:
                bad.append(f"{where}: quadrant {n}, {plate}, only holds things and has no task")
            quadrants.append({"plate": plate, "shape": seen(d)})
            continue
        can = entry["tasks"]
        task = q.get("task") or (can[0] if len(can) == 1 else None)
        if task not in can:
            bad.append(f"{where}: quadrant {n}, {plate}, needs a task from {', '.join(can)}")
            continue
        steps = load(ROOT / "catalog" / "tasks" / task / "entry.toml").get("steps", [])
        if not steps:
            bad.append(f"{where}: the task {task} has no steps yet")
        quadrants.append({"plate": plate, "shape": seen(d), "task": task, "steps": [s["seen_by"] for s in steps]})
    if all("task" not in q for q in quadrants):
        bad.append(f"{where}: at least one quadrant needs a plate with a task")
    if quadrants and t["turning"] == "same" and "task" not in quadrants[0]:
        bad.append(f"{where}: the first quadrant stays in front, and it has no task")
    objects = {}
    for o, n in t["objects"].items():
        d = ROOT / "catalog" / "objects" / o
        if not (d / "entry.toml").exists():
            bad.append(f"{where}: no object is called {o!r}")
        elif not isinstance(n, int) or isinstance(n, bool) or n < 1:
            bad.append(f"{where}: say how many of {o} ride the belts")
        else:
            objects[o] = {"count": n, "shape": seen(d)}
    for q in quadrants:
        if "task" in q and not set(load(ROOT / "catalog" / "plates" / q["plate"] / "entry.toml")["objects"]) & set(objects):
            bad.append(f"{where}: none of these objects suits {q['plate']}")
    if t["turning"] not in TURNING:
        bad.append(f"{where}: turning is one of {', '.join(TURNING)}")
    if set(t["belt"]) != {"pick_mm_s", "rest_mm_s"} or not all(isinstance(v, (int, float)) and v >= 0 for v in t["belt"].values()):
        bad.append(f"{where}: belt needs pick_mm_s, the speed while the robot picks, and rest_mm_s, the speed of the other belts")
    if set(t["may_use"]) - set(MAY_USE) or "task" not in t["may_use"]:
        bad.append(f"{where}: may_use starts with \"task\", and it can add {', '.join(MAY_USE[1:])}")
    if t["turning"] == "robot" and "table" not in t["may_use"]:
        bad.append(f"{where}: the robot can't turn the table without \"table\" in may_use")
    if t["time_limit_s"] <= 0 or t["trials"] < 1:
        bad.append(f"{where}: the time limit and the number of trials are more than zero")
    if t.get("inserts") and not t["tabletop"]:
        bad.append(f"{where}: an insert needs the tabletop")
    facts = t.get("facts", {})
    if ("ask" in t["may_use"]) != bool(facts):
        bad.append(f"{where}: \"ask\" in may_use and [test.facts] go together")
    for part, known_facts in facts.items():
        if not isinstance(known_facts, dict) or not known_facts:
            bad.append(f"{where}: {part} needs at least one fact")
        if part.rpartition("-")[0] not in t["objects"]:
            bad.append(f"{where}: {part} should be an object's name and a number, such as round-peg-07")
    if "ask" in t["may_use"] and not {"reader-insert", "reader-quadrant"} & {*(x.get("id") for x in t.get("inserts", [])), *(q["plate"] for q in quadrants)}:
        bad.append(f"{where}: the robot needs the reader-quadrant or the reader-insert to ask about a part")
    if "reader-insert" in [x.get("id") for x in t.get("inserts", [])] and "reader-quadrant" in [q["plate"] for q in quadrants]:
        bad.append(f"{where}: MÖBIUS has one socket for the robot's reader, so take the reader-quadrant or the reader-insert")
    for kind in ("inserts", "tools"):
        bad += [f"{where}: no {kind[:-1]} is called {x.get('id')!r}" for x in t.get(kind, []) if not (ROOT / "catalog" / kind / str(x.get("id")) / "entry.toml").exists()]
    if bad:
        return None
    pinned = dict(standard=STANDARD, quadrants=quadrants, objects=objects, turning=t["turning"], belt={k: float(v) for k, v in t["belt"].items()}, time_limit_s=float(t["time_limit_s"]),
                trials=t["trials"], may_use=sorted(t["may_use"]), tabletop=t["tabletop"], inserts=[x | dict(shape=seen(ROOT / "catalog" / "inserts" / x["id"])) for x in t.get("inserts", [])], tools=t.get("tools", []))
    return pinned | (dict(facts=facts) if facts else {})       # a test without facts keeps the code it always had


def check_robot(r, bad, missing):
    bad += [f"robot: {k} is missing" for k in ("name", "policy", "version") if not r.get(k)]
    bad += [f"robot: {k} is not known" for k in r if k not in ("name", "policy", "version", "trained_on_this_test", "arm", "camera")]
    if "trained_on_this_test" not in r:
        missing.append("robot: say whether the policy trained on this test, with trained_on_this_test")
    arms = r.get("arm", [])
    if not arms:
        bad.append("robot: list at least one [[robot.arm]]")
    ids = [a.get("id") for a in arms] + [c.get("id") for c in r.get("camera", [])]
    bad += [f"robot: the name {i!r} is used twice" for i in {i for i in ids if ids.count(i) > 1}]
    for a in arms:
        w = f"arm {a.get('id')}"
        bad += [f"{w}: {k} is not known" for k in a if k not in ARM]
        bad += [f"{w}: {k} is missing" for k in ("id", "model", "gripper", "base") if k not in a]
        if a.get("side", "front") not in ("front", "back"):
            bad.append(f"{w}: side is front or back")
        if "base" in a and point(a["base"], w, bad, ("yaw",)) and max(abs(a["base"]["x"]), abs(a["base"]["y"])) < 330 and a["base"]["z"] < 400:
            bad.append(f"{w}: its base is inside the belts")
        known(a, w, bad, missing)
    for c in r.get("camera", []):
        w = f"camera {c.get('id')}"
        bad += [f"{w}: {k} is not known" for k in c if k not in CAMERA]
        bad += [f"{w}: {k} is missing" for k in ("id", "model", "on") if k not in c]
        if c.get("on") != "scene" and c.get("on") not in [a.get("id") for a in arms]:
            bad.append(f"{w}: it is on \"scene\" or on one of the arms")
        for k in ("at", "look_at"):
            if k in c:
                point(c[k], f"{w}, {k}", bad)
            elif c.get("on") == "scene":
                bad.append(f"{w}: a scene camera needs {k}")
        if c.get("on") != "scene" and "at" not in c:
            missing.append(f"{w}: its place on the wrist isn't given")
        missing += [f"{w}: {k} isn't given" for k in ("image", "fps", "fov_deg") if k not in c]
        if "at" in c:
            known(c, w, bad, missing)


def known(x, w, bad, missing):
    if x.get("known") not in (None, *KNOWN):
        bad.append(f"{w}: known is one of {', '.join(KNOWN)}")
    elif x.get("known") != "measured":
        missing.append(f"{w}: its place is {'a design value' if x.get('known') == 'design' else 'an estimate' if x.get('known') == 'estimated' else 'given without saying how it is known'}, so measure it")


def check(folder):
    """(what is wrong, what is missing, the pinned experiment)."""
    bad, missing, e = [], [], load(Path(folder) / "experiment.toml")
    bad += [f"{k} is not part of the format" for k in e if k not in TOP]
    if e.get("schema") != SCHEMA:
        bad.append(f"schema is {SCHEMA!r}")
    if e.get("runs_on") not in ("real", "sim"):
        bad.append("runs_on is real or sim")
    bad += [f"{k} is missing" for k in ("name", "by") if not e.get(k)]
    n, c = e.get("notify", {}), e.get("census", {})
    if n and (set(n) != {"webhook", "on"} or not str(n["webhook"]).startswith("https://") or not n["on"] or set(n["on"]) - set(NOTIFY)):
        bad.append(f"notify needs a webhook that starts with https://, and on, which lists {', '.join(NOTIFY)}")
    if set(c) - {"when_missing", "if_no_answer", "after_min"} or c.get("when_missing", "ask") not in WHEN_MISSING or c.get("if_no_answer", "wait") not in NO_ANSWER:
        bad.append(f"census takes when_missing, one of {', '.join(WHEN_MISSING)}, if_no_answer, one of {', '.join(NO_ANSWER)}, and after_min")
    after = c.get("after_min", 30)
    if isinstance(after, bool) or not isinstance(after, (int, float)) or after <= 0:
        bad.append("after_min is a number of minutes above zero")
    if c.get("when_missing", "ask") != "ask" and {"if_no_answer", "after_min"} & set(c):
        bad.append("if_no_answer and after_min only matter when when_missing is ask")
    if ("use_test" in e) == ("test" in e):
        bad.append("name a test from the catalog with use_test, or write your own under [test]")
        return bad, missing, None
    if "use_test" in e:
        f = ROOT / "catalog" / "tests" / f"{e['use_test']}.toml"
        if not f.exists():
            return bad + [f"no test is called {e['use_test']!r}"], missing, None
        t = load(f)
    else:
        t = e["test"]
    wrong = []
    test = pin_test(t, "test", wrong)
    bad += wrong
    check_robot(e.get("robot", {}), bad, missing)
    m = e.get("machine", {})
    missing += [f"machine: {k} isn't given" for k in ("id", "software", "calibration") if not m.get(k)]
    if bad:
        return bad, missing, None
    return bad, missing, dict(schema="mobius-experiment-lock/1", experiment=e["name"], by=e["by"], runs_on=e["runs_on"], test_code=code(test), test=test, seed=e.get("seed"), robot=e["robot"], machine=m,
                              file_sha256=hashlib.sha256((Path(folder) / "experiment.toml").read_bytes()).hexdigest())


SHORT = {"blank": "empty"}


def plan(e, test):
    """The setup from above, as an SVG. The robot is at the bottom."""
    q = lambda x, y: (-y, -x)
    o = []

    def rect(x0, x1, y0, y1, css):
        a, b = q(x1, y1), q(x0, y0)
        o.append(f'<rect x="{a[0]:.0f}" y="{a[1]:.0f}" width="{b[0] - a[0]:.0f}" height="{b[1] - a[1]:.0f}" {css}/>')

    def label(x, y, s, size=26, css='fill="#1b2129"', anchor="middle"):
        a = q(x, y)
        o.append(f'<text x="{a[0]:.0f}" y="{a[1]:.0f}" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central" {css}>{escape(s)}</text>')
    arms, cams = e["robot"]["arm"], e["robot"].get("camera", [])
    rect(-715, 505, -381, 381, 'fill="#f4ecdb" stroke="#d9c9a3" stroke-width="3"')
    for n, (x0, x1, y0, y1) in (("A", (-310, -198, -198, 315)), ("2", (-315, 198, -310, -198)), ("3", (198, 310, -315, 198)), ("4", (-198, 315, 198, 310))):
        rect(x0, x1, y0, y1, 'fill="#e3e6ea" stroke="#1b2129" stroke-width="2.5"')
        label((x0 + x1) / 2, (y0 + y1) / 2, n, 34, 'fill="#5f6b76" font-weight="600"')
    o.append('<circle cx="0" cy="0" r="195" fill="#fff" stroke="#17607e" stroke-width="4"/><path d="M-138-138 138 138M138-138-138 138" stroke="#17607e" stroke-width="3"/>')
    if len(test["quadrants"]) == 1:                           # one plate covers the whole turntable
        o[-1] = '<circle cx="0" cy="0" r="195" fill="#fff" stroke="#17607e" stroke-width="4"/>'
    for (x, y), d in zip(((-132, 0), (0, -132), (132, 0), (0, 132)), test["quadrants"]):
        words = (SHORT.get(d["plate"]) or d["plate"].replace("-quadrant", "").replace("fmb", "FMB").replace("-", " ")).split(" ")
        for i, w in enumerate(words):
            label(x - 26 * (i - (len(words) - 1) / 2), y, w, 26, 'fill="#9aa4ae"' if d["plate"] == BLANK else 'fill="#17607e" font-weight="600"')
    for a in arms:
        x, y, t = a["base"]["x"], a["base"]["y"], math.radians(a["base"].get("yaw", 0) + (180 if a.get("side") == "back" and "yaw" not in a["base"] else 0))
        p, r = q(x, y), q(x + 105 * math.cos(t), y + 105 * math.sin(t))
        o.append(f'<rect x="{p[0] - 58:.0f}" y="{p[1] - 58:.0f}" width="116" height="116" rx="12" fill="#4a535e"/><circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="34" fill="#fff" stroke="#1b2129" stroke-width="3"/>')
        o.append(f'<path d="M{p[0]:.0f} {p[1]:.0f} {r[0]:.0f} {r[1]:.0f}" stroke="#1b2129" stroke-width="12" stroke-linecap="round"/>')
        label(x - 88, y, a["id"], 28, 'fill="#1b2129" font-weight="600"')
        for c in cams:
            if c["on"] == a["id"]:
                o.append(f'<circle cx="{r[0]:.0f}" cy="{r[1]:.0f}" r="17" fill="#2d62c4" stroke="#fff" stroke-width="4"/>')
    o.append('<circle cx="0" cy="45" r="15" fill="#e8590c" stroke="#fff" stroke-width="4"/>')
    for c in cams:
        if c["on"] == "scene":
            p, r = q(c["at"]["x"], c["at"]["y"]), q(c["look_at"]["x"], c["look_at"]["y"])
            o.append(f'<path d="M{p[0]:.0f} {p[1]:.0f} {r[0]:.0f} {r[1]:.0f}" stroke="#2d62c4" stroke-width="5" stroke-dasharray="14 12"/><circle cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="20" fill="#2d62c4" stroke="#fff" stroke-width="4"/>')
            label(c["at"]["x"] - 42, c["at"]["y"], c["id"], 26, 'fill="#2d62c4" font-weight="600"')
    xs = [-715, 505, *[a["base"]["x"] - 110 for a in arms], *[a["base"]["x"] + 110 for a in arms], *[c["at"]["x"] - 70 for c in cams if c["on"] == "scene"]]
    ys = [-381, 381, *[a["base"]["y"] + 80 * s for a in arms for s in (-1, 1)], *[c["at"]["y"] + 60 * s for c in cams if c["on"] == "scene" for s in (-1, 1)]]
    x0, y0, x1, y1 = -max(ys) - 14, -max(xs) - 14, -min(ys) + 14, -min(xs) + 14
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" font-family="IBM Plex Sans, Helvetica, Arial, sans-serif">\n' + "\n".join(o) + "\n</svg>\n"


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("check", "lock", "map"):
        sys.exit(__doc__)
    what, folder = sys.argv[1], Path(sys.argv[2])
    bad, missing, pinned = check(folder)
    for x in bad:
        print("WRONG   |", x)
    for x in missing:
        print("MISSING |", x)
    if bad:
        sys.exit(1)
    print(f"{pinned['experiment']}: test {pinned['test_code']}. The file is valid" + (f", and {len(missing)} things would describe it better." if missing else " and complete."))
    if what == "lock":
        (folder / "experiment.lock").write_text(json.dumps(pinned, indent=1, ensure_ascii=False) + "\n")
    if what == "map":
        (folder / "setup.svg").write_text(plan(load(folder / "experiment.toml"), pinned["test"]))


if __name__ == "__main__":
    main()
