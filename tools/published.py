"""Read the report cards in catalog/published, and check them.

A card grades somebody else's tasks or objects: how much MÖBIUS has to change to run each one, and how the scene would return to its start.
A person writes the changes that each item needs. This file works out the levels and the counts, so nobody types a number in.
docs/report-cards.md explains the format.
"""
import tomllib

LEVELS = ["as-is", "small", "flat-top", "stand-in", "rework", "open"]
MARKS = ["simulated", "tested"]
LETTERS = ["A", "B", "C", "D", "F"]
CARDS = ["A+", *LETTERS]                               # a whole card can also earn an A+, with tasks of our own that go further
BY_MACHINE = {"digital", "driven", "recycled"}         # the resets that need no robot and no person
FACTS = {"fixture", "start", "unsuited", "better"}     # what a group may also say
HOW = ["measured", "published", "names"]           # what the sizes came from: the models themselves, the authors' numbers, or the tasks' names and typical sizes
HOME = {"home_trials", "home_successes"}                                   # the same policy in the benchmark's own scene
SIMULATED = {"item", "level", "environment", "policy", "trials", "successes", "date"}


def changes(path, bad):
    """The levels, the changes and the reset methods that every card uses."""
    d = tomllib.loads(path.read_text())
    ids = [x["id"] for x in d["level"]]
    if ids != LEVELS:
        bad.append(f"changes.toml: the levels are {', '.join(LEVELS)}, in that order")
    for kind, keys in (("level", {"id", "name", "summary"}), ("change", {"id", "name", "summary", "level", "state"}), ("reset", {"id", "name", "summary"}), ("limit", {"what", "size", "source"}), ("grade", {"id", "name", "summary"}), ("lift", {"id", "say"})):
        bad += [f"changes.toml, {x.get('id') or x.get('what')}: a {kind} has {', '.join(sorted(keys))}" for x in d[kind] if set(x) != keys]
    bad += [f"changes.toml, {x['id']}: no level is called {x['level']!r}" for x in d["change"] if x.get("level") not in ("small", "flat-top", "stand-in", "rework")]
    return d


def letter(g):
    """A task's grade, from the facts in its group. changes.toml says what each letter means, and the flat top never lowers one."""
    if "unsuited" in g:
        return "F"
    if "start" in g:
        return "D"
    if set(g["reset"]) <= BY_MACHINE:
        return "A"
    return "B" if g.get("fixture") else "C"


def middle(counts):
    """The grade that at least half of the tasks earn, or better."""
    total, so_far = sum(counts.values()), 0
    for x in LETTERS:
        so_far += counts.get(x, 0)
        if 2 * so_far >= total:
            return x


def level(needs, level_of):
    """The hardest level that an item's changes reach."""
    return max((level_of[n] for n in needs), key=LEVELS.index, default="as-is")


def card(folder, d, results):
    """One report card and what is wrong with it: (card, problems)."""
    c, bad, where = tomllib.loads((folder / "card.toml").read_text()), [], f"published/{folder.name}"
    lifts = {x["id"] for x in d["lift"]}
    level_of, resets = {x["id"]: x["level"] for x in d["change"]}, [x["id"] for x in d["reset"]]
    bad += [f"{where}: {k} is missing" for k in ("name", "kind", "by", "link", "unit", "order", "graded", "how", "counted", "basis", "says", "group") if k not in c]
    if ("more" in c) != ("adds" in c) or "more" in c and (len(set(c["more"])) < 2 or not all((folder.parent.parent / "tasks" / t / "entry.toml").exists() for t in c["more"])):
        bad.append(f"{where}: more names two or more tasks in catalog/tasks, and adds says in a sentence what they add")
    if c.get("how", "names") not in HOW:
        bad.append(f"{where}: how is one of {', '.join(HOW)}")
    if bad:
        return None, bad
    groups, seen = [], {}
    for g in c["group"]:
        name = ", ".join(g.get("items", [])[:2]) or "a group with no items"
        if "open" in g:
            if set(g) != {"items", "open"}:
                bad.append(f"{where}, {name}: an open group has items and open, which says what would settle it")
            g = dict(items=g.get("items", []), needs=[], reset=[], why=g["open"], level="open")
        else:
            if not {"items", "needs", "reset", "why"} <= set(g) <= {"items", "needs", "reset", "why"} | FACTS:
                bad.append(f"{where}, {name}: a group has items, needs, reset and why, and it may have {', '.join(sorted(FACTS))}")
                continue
            unknown = [n for n in g["needs"] if n not in level_of] + [r for r in g["reset"] if r not in resets]
            if unknown or not g["reset"]:
                bad.append(f"{where}, {name}: " + (f"changes.toml has no {unknown[0]!r}" if unknown else "it needs a reset"))
                continue
            g = g | dict(level=level(g["needs"], level_of), dearest=max(g["reset"], key=resets.index), grade=letter(g))
            up = g.get("better")
            if up and (up.get("change") not in lifts or up.get("grade") not in LETTERS or LETTERS.index(up["grade"]) >= LETTERS.index(g["grade"])):
                bad.append(f"{where}, {name}: better names a change from changes.toml and a grade above {g['grade']}")
                continue
        for i in g["items"]:
            if i in seen:
                bad.append(f"{where}: {i} is there twice")
            seen[i] = g["level"]
        groups.append(g)
    marks = c.get("mark", [])
    for m in marks:
        name = m.get("item")
        if name not in seen:
            bad.append(f"{where}: a mark names {name!r}, and no group has it")
        if m.get("level") not in MARKS:
            bad.append(f"{where}, {name}: a mark is simulated or tested")
        elif m["level"] == "simulated" and (not SIMULATED <= set(m) <= SIMULATED | HOME | {"note", "see"} or not 0 < m["successes"] <= m["trials"]):
            bad.append(f"{where}, {name}: a simulated mark needs environment, policy, trials, successes and date, with at least one success")
        elif m["level"] == "simulated" and (HOME & set(m) and not HOME <= set(m) or not 0 <= m.get("home_successes", 0) <= m.get("home_trials", 1)):
            bad.append(f"{where}, {name}: home_trials and home_successes go together")
        elif m["level"] == "simulated" and "see" in m and not (folder.parents[2] / m["see"]).is_dir():
            bad.append(f"{where}, {name}: see names a folder in this repository")
        elif m["level"] == "tested" and not (m.get("run") and (results / m["run"]).is_dir()):
            bad.append(f"{where}, {name}: a tested mark needs run, the name of a folder in results")
    if bad:
        return None, bad
    groups.sort(key=lambda g: (LETTERS.index(g["grade"]) if "grade" in g else 9, LEVELS.index(g["level"])))
    done = {k: {m["item"] for m in marks if m["level"] == k} for k in MARKS}
    counts = {x: dict(likely=sum(v == x for v in seen.values()), **{k: sum(seen[i] == x for i in done[k]) for k in MARKS}) for x in LEVELS}
    letters = {x: sum(len(g["items"]) for g in groups if g.get("grade") == x) for x in LETTERS}
    after = {x: sum(len(g["items"]) for g in groups if g.get("better", {}).get("grade", g.get("grade")) == x) for x in LETTERS}
    ups = {}
    for g in groups:
        if "better" in g:
            key = (g["better"]["change"], g["grade"], g["better"]["grade"])
            ups[key] = ups.get(key, 0) + len(g["items"])
    ups = [dict(change=k[0], start=k[1], end=k[2], count=n) for k, n in sorted(ups.items(), key=lambda x: -x[1])]
    by, goal = [], middle(after)                                             # the fewest changes, biggest first, that lift the whole card
    if goal != middle(letters):
        for u in ups:
            if u["change"] not in by:
                by.append(u["change"])
            now = [g["better"]["grade"] if g.get("better", {}).get("change") in by else g.get("grade") for g in groups for _ in g["items"]]
            if middle({x: now.count(x) for x in LETTERS}) == goal:
                break
    plus = lambda g: "A+" if g == "A" and "more" in c else g
    return c | dict(id=folder.name, grade=plus(middle(letters)), letters=letters, ups=ups, after=plus(goal), by=by, group=groups, mark=marks, total=len(seen), counts=counts,
                    resets={r: sum(len(g["items"]) for g in groups if g.get("dearest") == r) for r in resets},
                    needs={n: sum(len(g["items"]) for g in groups if n in g["needs"]) for n in level_of}), []


def cards(folder, results, bad):
    """Every card, in the order the site shows them, with the shared levels, changes and resets."""
    d, out = changes(folder / "changes.toml", bad), []
    for p in sorted((folder / "published").glob("*/card.toml")):
        c, wrong = card(p.parent, d, results)
        bad += wrong
        if c:
            out.append(c)
    out.sort(key=lambda c: (CARDS.index(c["grade"]), c["order"]))          # the best match with MÖBIUS first
    return dict(levels=d["level"], changes=d["change"], resets=d["reset"], limits=d["limit"], grades=sorted(d["grade"], key=lambda x: CARDS.index(x["id"])), lifts={x["id"]: x["say"] for x in d["lift"]}, cards=out)
