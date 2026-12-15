"""Read the report cards in catalog/published, and check them.

A card grades somebody else's tasks or objects: how much MÖBIUS has to change to run each one, and how the scene would return to its start.
A person writes the changes that each item needs. This file works out the levels and the counts, so nobody types a number in.
docs/report-cards.md explains the format.
"""
import tomllib

LEVELS = ["as-is", "small", "flat-top", "stand-in", "rework", "open"]
MARKS = ["simulated", "tested"]
HOW = ["measured", "published", "names"]           # what the sizes came from: the models themselves, the authors' numbers, or the tasks' names and typical sizes
SIMULATED = {"item", "level", "environment", "policy", "trials", "successes", "date"}


def changes(path, bad):
    """The levels, the changes and the reset methods that every card uses."""
    d = tomllib.loads(path.read_text())
    ids = [x["id"] for x in d["level"]]
    if ids != LEVELS:
        bad.append(f"changes.toml: the levels are {', '.join(LEVELS)}, in that order")
    for kind, keys in (("level", {"id", "name", "summary"}), ("change", {"id", "name", "summary", "level", "state"}), ("reset", {"id", "name", "summary"})):
        bad += [f"changes.toml, {x.get('id')}: a {kind} has {', '.join(sorted(keys))}" for x in d[kind] if set(x) != keys]
    bad += [f"changes.toml, {x['id']}: no level is called {x['level']!r}" for x in d["change"] if x.get("level") not in ("small", "flat-top", "stand-in", "rework")]
    return d


def level(needs, level_of):
    """The hardest level that an item's changes reach."""
    return max((level_of[n] for n in needs), key=LEVELS.index, default="as-is")


def card(folder, d, results):
    """One report card and what is wrong with it: (card, problems)."""
    c, bad, where = tomllib.loads((folder / "card.toml").read_text()), [], f"published/{folder.name}"
    level_of, resets = {x["id"]: x["level"] for x in d["change"]}, [x["id"] for x in d["reset"]]
    bad += [f"{where}: {k} is missing" for k in ("name", "kind", "by", "link", "unit", "order", "graded", "how", "counted", "basis", "group") if k not in c]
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
            if set(g) != {"items", "needs", "reset", "why"}:
                bad.append(f"{where}, {name}: a group has items, needs, reset and why")
                continue
            unknown = [n for n in g["needs"] if n not in level_of] + [r for r in g["reset"] if r not in resets]
            if unknown or not g["reset"]:
                bad.append(f"{where}, {name}: " + (f"changes.toml has no {unknown[0]!r}" if unknown else "it needs a reset"))
                continue
            g = g | dict(level=level(g["needs"], level_of), dearest=max(g["reset"], key=resets.index))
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
        elif m["level"] == "simulated" and (not SIMULATED <= set(m) <= SIMULATED | {"note"} or not 0 < m["successes"] <= m["trials"]):
            bad.append(f"{where}, {name}: a simulated mark needs environment, policy, trials, successes and date, with at least one success")
        elif m["level"] == "tested" and not (m.get("run") and (results / m["run"]).is_dir()):
            bad.append(f"{where}, {name}: a tested mark needs run, the name of a folder in results")
    if bad:
        return None, bad
    groups.sort(key=lambda g: (LEVELS.index(g["level"]), len(g["needs"])))
    done = {k: {m["item"] for m in marks if m["level"] == k} for k in MARKS}
    counts = {x: dict(likely=sum(v == x for v in seen.values()), **{k: sum(seen[i] == x for i in done[k]) for k in MARKS}) for x in LEVELS}
    return c | dict(id=folder.name, group=groups, mark=marks, total=len(seen), counts=counts,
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
    out.sort(key=lambda c: c["order"])
    return dict(levels=d["level"], changes=d["change"], resets=d["reset"], cards=out)
