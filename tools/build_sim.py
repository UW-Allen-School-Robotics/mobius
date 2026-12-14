"""Write the MuJoCo model and meta.yaml of the objects and plates in SIM, from their STEP files.

    uv run --python 3.12 --group cad --group dev python tools/build_sim.py              # writes every model in SIM
    uv run --python 3.12 --group cad --group dev python tools/build_sim.py round-peg    # writes one

Each folder gets <id>.xml and meta.yaml. The picture is the folder's own print STL. The collision shapes come from the STEP file:
an object is one convex shape, and a plate is cut into upright prisms, because MuJoCo would collide a whole plate as its convex
hull and fill in its holes. A maze part is a round core with the walls between its grooves standing on it. STEP files are in
millimetres, and the models are in metres.
"""
import hashlib
import math
import sys
import tomllib
from pathlib import Path

import cadquery as cq
import numpy as np
import shapely
import yaml
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import maze  # noqa: E402
PETG = 1270.0                                   # kg/m³, solid
FRICTION = [0.4, 0.005, 0.0001]                 # a placeholder. Nobody has measured PETG on PETG here.
STEEL = 0.25                                    # the same, for a steel pin on PETG
SOLREF = [0.004, 1.0]                           # stiffer than MuJoCo's 0.02 s: the clearances are about 1 mm. It needs a timestep of 2 ms or less.
ARC = 48                                        # how many flat sides stand in for a full circle
EPS = 1e-4                                      # mm
THIN = 0.05                                     # mm: MuJoCo can't make a hull of a thinner piece, so the plate goes without it

FMB = "Functional Manipulation Benchmark (FMB), small set"
SIM = {
    "round-peg": dict(kind="objects", shape="cylinder", aliases=["round peg", "fmb round"], category=["peg", "graspable", "fmb"]),
    "hexagon-peg": dict(kind="objects", shape="prism", aliases=["hexagon peg", "hex peg", "fmb hexagon"], category=["peg", "graspable", "fmb"]),
    "rectangle-peg": dict(kind="objects", shape="box", aliases=["rectangle peg", "rectangular peg", "fmb rectangle"], category=["peg", "graspable", "fmb"]),
    "fmb-quadrant": dict(kind="plates", aliases=["fmb quadrant", "peg board"], category=["fixture", "plate", "fmb"], copies=FMB,
                         holes=[dict(name="round", accepts="round-peg", at=[-154.0, 48.0]), dict(name="hexagon", accepts="hexagon-peg", at=[-154.0, 0.0]),
                                dict(name="rectangle", accepts="rectangle-peg", at=[-154.0, -48.0])]),
    "shapes-quadrant": dict(kind="plates", aliases=["shapes quadrant", "shape sorter"], category=["fixture", "plate"],
                            holes=[dict(name="hexagon", accepts="hexagon-peg", at=[-154.0, 48.0]), dict(name="rectangle", accepts="rectangle-peg", at=[-154.0, 0.0]),
                                   dict(name="round", accepts="round-peg", at=[-154.0, -48.0])]),
    "maze-stairs-2": dict(kind="objects", shape="maze", level="stairs", seed=2, aliases=["maze part, stairs", "stairs maze"], category=["maze part", "graspable"]),
    "maze-forks-3": dict(kind="objects", shape="maze", level="forks", seed=3, aliases=["maze part, forks", "forks maze"], category=["maze part", "graspable"]),
    "maze-quadrant": dict(kind="plates", aliases=["maze quadrant", "maze plate"], category=["fixture", "plate", "maze"], pins=True,
                          holes=[dict(name=n, accepts=["maze-stairs-2", "maze-forks-3"], at=[-154.0, y]) for n, y in (("left", 48.0), ("middle", 0.0), ("right", -48.0))]),
}


def load(step):
    s = cq.importers.importStep(str(step)).solids().vals()
    assert len(s) == 1, f"{step} holds {len(s)} solids"
    return s[0]


def ring(wire):
    """A closed wire as points. A full circle becomes ARC sides, with its corners on the circle."""
    pts = []
    for e, back in ordered(wire):
        n = 1
        if e.geomType() != "LINE":
            n = max(2, math.ceil(ARC * e.Length() / (2 * math.pi * e.radius()))) if e.geomType() == "CIRCLE" else 24
        pts += [e.positionAt(1 - i / n if back else i / n).toTuple()[:2] for i in range(n)]
    return pts


def ordered(wire):
    """The wire's edges head to tail, each with a flag that says whether to walk it backwards."""
    left = list(wire.Edges())
    first = left.pop(0)
    out, at = [(first, False)], first.positionAt(1)
    while left:
        for i, e in enumerate(left):
            a, b = e.positionAt(0), e.positionAt(1)
            if (a - at).Length < 1e-3 or (b - at).Length < 1e-3:
                back = (a - at).Length >= 1e-3
                out.append((left.pop(i), back))
                at = a if back else b
                break
        else:
            raise ValueError("the wire has a gap")
    return out


def section(s, z):
    """The solid's cut at height z, as a shapely shape."""
    size = 2000.0
    face = cq.Face.makePlane(size, size, cq.Vector(0, 0, z), cq.Vector(0, 0, 1))
    cut = s.intersect(face)
    return shapely.union_all([Polygon(ring(f.outerWire()), [ring(w) for w in f.innerWires()]).buffer(0) for f in cut.Faces()])


def flats(s):
    """The heights of the solid's level faces."""
    z = sorted(f.Center().z for f in s.Faces() if f.geomType() == "PLANE" and abs(f.normalAt().z) > 1 - 1e-6)
    return [v for i, v in enumerate(z) if i == 0 or v - z[i - 1] > EPS]


def polygons(g):
    return [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-3]


def convex(p):
    return p.convex_hull.area - p.area < 1e-6 * max(1.0, p.area) and not p.interiors


def pieces(region):
    """A flat region as few convex polygons: triangles, joined again wherever the pair stays convex."""
    out = []
    for poly in polygons(region):
        todo = [t for t in shapely.constrained_delaunay_triangles(poly).geoms if t.area > 1e-6]
        while True:
            best = None
            for i in range(len(todo)):
                for j in range(i + 1, len(todo)):
                    side = todo[i].intersection(todo[j]).length
                    if side > 1e-3 and (best is None or side > best[0]):
                        both = shapely.union(todo[i], todo[j], grid_size=1e-7)
                        if both.geom_type == "Polygon" and convex(both):
                            best = (side, i, j, both)
            if not best:
                break
            _, i, j, both = best
            todo = [t for k, t in enumerate(todo) if k not in (i, j)] + [both]
        out += todo
    return out


def around(hole, cell):
    """A cell with a hole in it, as one wedge for each side of the hole."""
    c, pts, out = hole.centroid, list(hole.exterior.coords)[:-1], []
    far = 1000.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        if math.dist(a, b) < 1e-6:
            continue
        ends = [(q[0] + far * (q[0] - c.x), q[1] + far * (q[1] - c.y)) for q in (a, b)]
        out += polygons(Polygon([a, ends[0], ends[1], b]).intersection(cell))
    return out


def prisms(s, holes, cuts=()):
    """(polygon, z0, z1) for each convex prism of a plate with upright walls. cuts are more heights to cut at, such as the foot of a chamfer."""
    z = sorted({*flats(s), *cuts})
    layers = [section(s, (a + b) / 2) for a, b in zip(z, z[1:])]
    out = []
    for i in range(len(layers)):
        for j in range(i, len(layers)):
            r = shapely.intersection_all(layers[i:j + 1])
            if i:
                r = r.difference(layers[i - 1])
            if j + 1 < len(layers):
                r = r.difference(layers[j + 1])
            r = r.buffer(-1e-4).buffer(1e-4, join_style="mitre")                # drops slivers
            for h in holes:
                x, y = h["at"]
                gap = [g for p in polygons(r) for g in map(Polygon, p.interiors) if g.contains(shapely.Point(x, y))]
                if not gap:
                    continue
                cell = shapely.box(x - 26, y - 24, x + 26, y + 24)               # the block round one hole
                near = r.union(gap[0]).intersection(cell)
                if convex(near):
                    out += [(p, z[i], z[j + 1]) for p in around(gap[0], near)]
                    r = r.difference(cell)
            out += [(p, z[i], z[j + 1]) for p in pieces(r)]
    return [q for q in out if width(q[0]) > THIN]


def width(p):
    """How thin a polygon is, in mm."""
    c = list(p.minimum_rotated_rectangle.exterior.coords)
    return min(math.dist(c[0], c[1]), math.dist(c[1], c[2]))


def num(v):
    return f"{v if abs(v) > 1e-12 else 0.0:.7g}"


def nums(*v):
    return " ".join(num(x) for x in v)


def mesh(name, poly, z0, z1, top=None):
    """A convex piece between two heights. top is its shape at the upper one, if a chamfer makes the two differ."""
    ends = [(z, list(shapely.remove_repeated_points(p, 1e-4).exterior.coords)[:-1]) for z, p in ((z0, poly), (z1, top or poly))]
    return f'    <mesh name="{name}" inertia="shell" vertex="{"  ".join(nums(x / 1000, y / 1000, z / 1000) for z, pts in ends for x, y in pts)}"/>'


HEAD = '<!-- Written by tools/build_sim.py from {step}. Edit the CAD or the script instead. -->\n'
DEFAULTS = ('  <default>\n    <default class="{c}/visual"><geom type="mesh" group="2" contype="0" conaffinity="0" mass="0" rgba="{rgba}"/></default>\n'
            '    <default class="{c}/collision"><geom group="3" mass="0" friction="{f}" solref="{s}" rgba="0.9 0.3 0.2 0.5"/></default>\n  </default>\n')


def entry(folder):
    return tomllib.loads((folder / "entry.toml").read_text())


def source(folder, step):
    e = entry(folder)
    return dict(geometry=f"{step.name}, by {e['by']}", step_sha256=hashlib.sha256(step.read_bytes()).hexdigest(), license=e["license"], unmeasured=["mass", "friction"])


def write(folder, name, xml, meta):
    (folder / f"{name}.xml").write_text(xml)
    (folder / "meta.yaml").write_text("# Written by tools/build_sim.py. Edit the CAD, entry.toml or the script instead.\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=120))


def build_object(folder, name, spec):
    step = folder / "object.step"
    s = load(step)
    b = s.BoundingBox()
    size = [b.xlen, b.ylen, b.zlen]
    assert max(abs(b.center.x), abs(b.center.y), abs(b.zmin)) < EPS, "the STEP should stand on z = 0, centred on the axis"
    half = b.zlen / 2
    flat = section(s, half)
    assert abs(s.Volume() / (flat.area * b.zlen) - 1) < 5e-3, "the object is not a plain prism"
    mass = s.Volume() * 1e-9 * PETG
    inertia = [v * PETG * 1e-15 for v in inertia_diag(s)]
    extra, geo = "", dict(type=spec["shape"], height=round(b.zlen / 1000, 5))
    if spec["shape"] == "cylinder":
        geom = f'type="cylinder" size="{nums(size[0] / 2000, half / 1000)}"'
        geo["radius"] = round(size[0] / 2000, 5)
    elif spec["shape"] == "box":
        geom = f'type="box" size="{nums(*(v / 2000 for v in size))}"'
        geo["size"] = [round(v / 1000, 5) for v in size]
    else:
        geom = 'type="mesh" mesh="collision"'
        extra = mesh("collision", flat, -half, half) + "\n"
        geo.update(type="prism", sides=len(flat.exterior.coords) - 1, across_flats=round(size[0] / 1000, 5), across_corners=round(size[1] / 1000, 5))
    xml = (f'<mujoco model="{name}">\n' + HEAD.format(step=step.name) + '  <compiler angle="radian"/>\n' + DEFAULTS.format(c=name, rgba="0.91 0.35 0.05 1", f=nums(*FRICTION), s=nums(*SOLREF))
           + f'  <asset>\n    <mesh name="visual" file="object_print.stl" scale="0.001 0.001 0.001"/>\n{extra}  </asset>\n  <worldbody>\n'
           f'    <body name="{name}" pos="0 0 {num(half / 1000)}">\n      <freejoint name="{name}"/>\n'
           f'      <inertial pos="0 0 0" mass="{num(mass)}" diaginertia="{nums(*inertia)}"/>\n'
           f'      <geom name="visual" class="{name}/visual" mesh="visual" pos="0 0 {num(-half / 1000)}"/>\n      <geom name="collision" class="{name}/collision" {geom}/>\n'
           f'      <site name="bottom" pos="0 0 {num(-half / 1000)}" size="0.002" group="4"/>\n      <site name="top" pos="0 0 {num(half / 1000)}" size="0.002" group="4"/>\n    </body>\n  </worldbody>\n</mujoco>\n')
    e = entry(folder)
    meta = dict(name=name, description=e["summary"], category=spec["category"], mass=round(mass, 5), dimensions=[round(v / 1000, 5) for v in size], material="PETG", geometric_properties=geo,
                mujoco=dict(xml_path=f"{name}.xml", friction=FRICTION, max_timestep=0.002), perception=dict(aliases=spec["aliases"]),
                frames=dict(asset="The origin is the peg's middle, +Z runs along the peg, and the units are metres."), mobius=dict(copies=FMB), provenance=source(folder, step))
    write(folder, name, xml, meta)
    print(f"{name}: {1000 * mass:.1f} g, {size[0]:.1f} × {size[1]:.1f} × {size[2]:.1f} mm")


def maze_walls(s, tall, core):
    """The walls between a maze part's grooves: (first angle, last angle, z0, z1, outer radius), in degrees and mm. Every side of a groove points at the axis."""
    z = sorted({*(v for v in flats(s) if v <= tall + EPS), *(f.BoundingBox().zmax for f in s.Faces() if f.geomType() == "CONE" and f.BoundingBox().zmin < EPS)})
    done, open_ = [], {}
    for a, b in zip(z, z[1:]):
        cut = section(s, (a + b) / 2)
        outer = shapely.minimum_bounding_radius(cut)
        mid = (core + outer) / 2
        turn = np.arange(0, 360, 0.05)
        solid = shapely.contains_xy(cut, mid * np.cos(np.radians(turn)), mid * np.sin(np.radians(turn)))
        edges = np.flatnonzero(solid != np.roll(solid, 1))
        runs = [(0.0, 360.0)] if not len(edges) and solid[0] else []
        for i, k in enumerate(edges):
            if solid[k]:
                end = turn[edges[(i + 1) % len(edges)]]
                runs.append((float(turn[k]), float(end if end > turn[k] else end + 360)))
        now = {}
        for a0, a1 in runs:                                                      # a wall that goes on from the layer below stays one piece, so the pin meets fewer seams
            same = next((k for k, w in open_.items() if abs(k[0] - a0) < 0.3 and abs(k[1] - a1) < 0.3 and abs(w[1] - outer) < 0.05), None)
            now[same or (a0, a1)] = open_.pop(same) if same else (a, outer)
        done += [(*k, z0, a, r) for k, (z0, r) in open_.items()]
        open_ = now
    return done + [(*k, z0, z[-1], r) for k, (z0, r) in open_.items()]


def sector(a0, a1, inner, outer):
    """A convex slice of a ring. Its inner side runs inside the core."""
    n = max(1, math.ceil((a1 - a0) / 7.5))
    at = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    return Polygon([at(outer, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [at(inner, a1), at(inner, a0)])


def build_maze(folder, name, spec):
    """A maze part: a round core, a round handle on top, and the walls that stand between the grooves."""
    step = folder / "object.step"
    s, P = load(step), maze.PART
    m = maze.make(spec["level"], spec["seed"])
    b = s.BoundingBox()
    assert max(abs(b.center.x), abs(b.center.y), abs(b.zmin)) < EPS and abs(b.zlen - P["whole"]) < EPS and abs(b.xlen - P["across"]) < EPS, "the STEP isn't a part from tools/maze_part.py"
    half, tall, core, neck = b.zlen / 2, P["tall"], P["across"] / 2 - P["depth"] - 0.03, P["neck"] / 2
    walls = maze_walls(s, tall, core)
    foot, full = shapely.minimum_bounding_radius(section(s, 0.001)), P["across"] / 2          # the chamfer at the bottom leads the part into its hole
    blocks = []
    for a0, a1, z0, z1, r in walls:
        n = math.ceil((a1 - a0) / 46)
        for i in range(n):
            at = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n, core - 1.5
            blocks.append((sector(*at, foot if z0 < EPS else full), z0 - half, z1 - half, *([sector(*at, full)] if z0 < EPS else [])))
    ring_area = [(a1 - a0) / 360 * math.pi * (r * r - core * core) * (z1 - z0) for a0, a1, z0, z1, r in walls]
    made = sum(ring_area) + math.pi * (core * core * tall + neck * neck * (b.zlen - tall))
    assert abs(made / s.Volume() - 1) < 0.01, f"the pieces hold {made:.0f} mm³ and the CAD holds {s.Volume():.0f} mm³"
    e, c = entry(folder), s.Center()
    mass = s.Volume() * 1e-9 * PETG
    cls = f'class="{name}/collision"'
    xml = (f'<mujoco model="{name}">\n' + HEAD.format(step=step.name) + '  <compiler angle="radian"/>\n' + DEFAULTS.format(c=name, rgba="0.91 0.35 0.05 1", f=nums(*FRICTION), s=nums(*SOLREF))
           + '  <asset>\n    <mesh name="visual" file="object_print.stl" scale="0.001 0.001 0.001"/>\n' + "\n".join(mesh(f"w{i}", *q) for i, q in enumerate(blocks)) + "\n  </asset>\n  <worldbody>\n"
           f'    <body name="{name}" pos="0 0 {num(half / 1000)}">\n      <freejoint name="{name}"/>\n'
           f'      <inertial pos="{nums(c.x / 1000, c.y / 1000, (c.z - half) / 1000)}" mass="{num(mass)}" diaginertia="{nums(*(v * PETG * 1e-15 for v in inertia_diag(s)))}"/>\n'
           f'      <geom name="visual" class="{name}/visual" mesh="visual" pos="0 0 {num(-half / 1000)}"/>\n'
           f'      <geom name="core" {cls} type="cylinder" size="{nums(core / 1000, tall / 2000)}" pos="0 0 {num((tall / 2 - half) / 1000)}"/>\n'
           f'      <geom name="handle" {cls} type="cylinder" size="{nums(neck / 1000, (b.zlen - tall) / 2000)}" pos="0 0 {num(((b.zlen + tall) / 2 - half) / 1000)}"/>\n'
           + "".join(f'      <geom {cls} type="mesh" mesh="w{i}"/>\n' for i in range(len(blocks)))
           + f'      <site name="bottom" pos="0 0 {num(-half / 1000)}" size="0.002" group="4"/>\n      <site name="top" pos="0 0 {num(half / 1000)}" size="0.002" group="4"/>\n    </body>\n  </worldbody>\n</mujoco>\n')
    up, n = tall / m["rows"], m["numbers"]
    meta = dict(name=name, description=e["summary"], category=spec["category"], mass=round(mass, 5), dimensions=[round(v / 1000, 5) for v in (b.xlen, b.ylen, b.zlen)], material="PETG",
                geometric_properties=dict(type="maze part", height=round(b.zlen / 1000, 5), radius=round(b.xlen / 2000, 5), handle_radius=round(neck / 1000, 5), handle_height=round((b.zlen - tall) / 1000, 5)),
                mujoco=dict(xml_path=f"{name}.xml", friction=FRICTION, max_timestep=0.002), perception=dict(aliases=spec["aliases"]),
                frames=dict(asset="The origin is the part's middle, +Z runs up to the handle, column 0 of the maze faces +X, and the units are metres."),
                mobius=dict(maze=dict(level=spec["level"], seed=spec["seed"], **{k: n[k] for k in ("moves", "turns", "lifts", "dead_ends")},
                                      groove=round((P["pin"] + P["play"]) / 1000, 5), way_in_deg=m["route"][0][1] * 360 // m["cols"],
                                      route=[[round((r + 0.5) * up / 1000, 5), c * 360 // m["cols"]] for r, c in m["route"]])), provenance=source(folder, step))
    write(folder, name, xml, meta)
    print(f"{name}: {1000 * mass:.1f} g, {len(blocks)} wall pieces, and {100 * (made / s.Volume() - 1):+.2f}% of the CAD's volume")


def corners(stl):
    """The corners of a binary STL's triangles."""
    d = np.frombuffer(stl.read_bytes()[84:], dtype=np.dtype([("f", "<12f4"), ("n", "<u2")]))["f"]
    return np.unique(d[:, 3:].reshape(-1, 3).round(3), axis=0)


def picture_pose(s, stl):
    """Where the print STL sits in the CAD's frame. A print is turned on the bed, and it may be upside down."""
    cad = np.array([v.toTuple() for e in s.Edges() for v in e.positions(np.linspace(0, 1, 2 + int(e.Length() / 0.4)).tolist())])     # every corner of the print is on an edge
    pts, best = corners(stl), None
    for over in (0, 1):
        for k in range(8):
            h = k * math.pi / 8
            quat = np.array([math.cos(h), 0, 0, math.sin(h)] if not over else [0, math.cos(h), math.sin(h), 0])         # a turn about Z, or a half turn about a level axis
            w, x, y, z = quat
            r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
            q = pts @ r.T
            pos = (cad.min(0) + cad.max(0) - q.min(0) - q.max(0)) / 2
            off = max(np.linalg.norm((q[i:i + 200] + pos)[:, None] - cad[None], axis=-1).min(1).max() for i in range(0, len(q), 200))
            if best is None or off < best[0]:
                best = off, pos, quat
    assert best[0] < 0.5, f"{stl.name} doesn't match the CAD: a corner is {best[0]:.1f} mm away"
    return best[1], best[2]


def slope(parts, s, holes, z):
    """Cuts the block round each hole into wedges that run as far up as they stay the same, with the true chamfer above them, from its foot at z.
    A step would catch a part that the chamfer leads in."""
    levels, top, out = [v for v in flats(s) if v < z] + [z], s.BoundingBox().zmax, []
    cells = [shapely.box(x - 23, y - 23, x + 23, y + 23) for x, y in (h["at"] for h in holes)]
    rest = shapely.union_all(cells)
    for p, a, b in parts:
        out += [(q, a, b) for q in (pieces(p.difference(rest)) if p.intersects(rest) else [p]) if width(q) > THIN]
    cuts, ends = [section(s, (a + b) / 2) for a, b in zip(levels, levels[1:])], (section(s, z - 0.001), section(s, top - 0.001))
    for h, cell in zip(holes, cells):
        gaps = [next(g for p in polygons(cut) for g in map(Polygon, p.interiors) if g.contains(shapely.Point(*h["at"]))) for cut in ends]
        for wedge in around(gaps[0], cell):
            start, now = levels[0], wedge.intersection(cuts[0])
            for v, cut in zip(levels[1:], [*cuts[1:], None]):
                new = None if cut is None else wedge.intersection(cut)
                if new is None or new.symmetric_difference(now).area > 0.02:
                    out += [(q, start, v) for q in ([now] if now.geom_type == "Polygon" and now.area > 1e-3 and convex(now) else pieces(now)) if width(q) > THIN]
                    start, now = v, new
        low, high = (around(g, cut.union(g).intersection(cell)) for g, cut in zip(gaps, ends))
        assert len(low) == len(high), "the chamfer's two ends have different sides"
        out += [(p, z, top, q) for p, q in zip(low, high)]
    return out


def find_pins(s, step, holes):
    """The steel pin in each hole's side, which lies in a level bore along X, and the plate with its bores filled."""
    length, pins = load(step).BoundingBox().zlen, []
    for h in holes:
        x, y = h["at"]
        bore = next(f for f in s.Faces() if f.geomType() == "CYLINDER" and abs(f._geomAdaptor().Cylinder().Axis().Direction().X()) > 0.999 and abs(f.Center().y - y) < 1)
        b, axis = bore.BoundingBox(), bore._geomAdaptor().Cylinder()
        r, z = axis.Radius(), axis.Axis().Location().Z()
        hole = next(f._geomAdaptor().Cylinder().Radius() for f in s.Faces() if f.geomType() == "CYLINDER" and abs(f._geomAdaptor().Cylinder().Axis().Direction().Z()) > 0.999
                    and math.hypot(f._geomAdaptor().Cylinder().Axis().Location().X() - x, f._geomAdaptor().Cylinder().Axis().Location().Y() - y) < 0.01)
        plug = cq.Solid.makeCylinder(r, x - b.xmin, cq.Vector(b.xmin, y, z), cq.Vector(1, 0, 0)).cut(cq.Solid.makeCylinder(hole, 100, cq.Vector(x, y, -50)))
        pins.append(dict(hole=h["name"], x0=b.xmin, x1=b.xmin + length, y=y, z=z, r=r, stands=b.xmin + length - (x - hole), plug=plug))
    whole = s
    for p in pins:
        whole = whole.fuse(p["plug"])
    whole = whole.clean()
    return pins, whole.Solids()[0]


def build_plate(folder, name, spec):
    step = folder / "plate.step"
    s = load(step)
    pins, whole = find_pins(s, folder / "pin.step", spec["holes"]) if spec.get("pins") else ([], s)
    lip = [f.BoundingBox().zmin for f in s.Faces() if f.geomType() == "CONE"] if pins else []          # a part starts at the chamfer, so the maze plate keeps it
    parts = prisms(whole, spec["holes"], lip)
    if lip:
        parts = slope(parts, whole, spec["holes"], max(lip))
    made, cad = sum((p.area + (q[0] if q else p).area) / 2 * (b - a) for p, a, b, *q in parts), whole.Volume()
    assert all(p.convex_hull.area - p.area < 1e-3 * p.area + 1e-3 for p, *_ in parts), "a piece is not convex"
    pos, quat = picture_pose(s, folder / "plate_print.stl")
    b = s.BoundingBox()
    mass = s.Volume() * 1e-9 * PETG
    top = b.zmax
    holes, sites = [], ""
    for h in spec["holes"]:
        x, y = h["at"]
        gap = next(g for p in polygons(section(s, top - 1)) for g in map(Polygon, p.interiors) if g.contains(shapely.Point(x, y)))
        low = min(a for p, a, *_ in parts if p.distance(gap) < 0.01)               # a sleeve under the plate makes its hole deeper
        gx0, gy0, gx1, gy1 = gap.bounds
        one = h["accepts"] if isinstance(h["accepts"], str) else h["accepts"][0]                     # every maze part has the same barrel
        peg = load(ROOT / "catalog" / "objects" / one / "object.step").BoundingBox()
        room = [(gx1 - gx0 - peg.xlen) / 2, (gy1 - gy0 - peg.ylen) / 2]
        holes.append(dict(name=h["name"], accepts=h["accepts"], top=[x / 1000, y / 1000, top / 1000], depth=round((top - low) / 1000, 5), opening=[round((gx1 - gx0) / 1000, 4), round((gy1 - gy0) / 1000, 4)], clearance=round(min(room) / 1000, 4)))
        for p in pins:
            if p["hole"] == h["name"]:
                holes[-1]["pin"] = dict(height=round(p["z"] / 1000, 5), stands=round(p["stands"] / 1000, 5), radius=round(p["r"] / 1000, 5), toward_deg=180)
        sites += f'      <site name="hole_{h["name"]}" pos="{nums(x / 1000, y / 1000, top / 1000)}" size="0.002" group="4"/>\n'
    xml = (f'<mujoco model="{name}">\n' + HEAD.format(step=step.name) + '  <compiler angle="radian"/>\n' + DEFAULTS.format(c=name, rgba="0.40 0.72 0.78 1", f=nums(*FRICTION), s=nums(*SOLREF))
           + '  <asset>\n    <mesh name="visual" file="plate_print.stl" scale="0.001 0.001 0.001"/>\n' + "\n".join(mesh(f"c{i}", *q) for i, q in enumerate(parts))
           + f'\n  </asset>\n  <worldbody>\n    <body name="{name}">\n      <inertial pos="{nums(*(v / 1000 for v in s.Center().toTuple()))}" mass="{num(mass)}" diaginertia="{nums(*(v * PETG * 1e-15 for v in inertia_diag(s)))}"/>\n'
           f'      <geom name="visual" class="{name}/visual" mesh="visual" pos="{nums(*(v / 1000 for v in pos))}" quat="{nums(*quat)}"/>\n'
           + "".join(f'      <geom class="{name}/collision" type="mesh" mesh="c{i}"/>\n' for i in range(len(parts)))
           + "".join(f'      <geom name="pin_{p["hole"]}" class="{name}/collision" type="cylinder" size="{nums(p["r"] / 1000, (p["x1"] - p["x0"]) / 2000)}" pos="{nums((p["x0"] + p["x1"]) / 2000, p["y"] / 1000, p["z"] / 1000)}" '
                     f'quat="0.70710678 0 0.70710678 0" friction="{nums(STEEL, *FRICTION[1:])}"/>\n' for p in pins)
           + "".join(f'      <geom name="pin_{p["hole"]}_picture" class="{name}/visual" type="cylinder" size="{nums(p["r"] / 1000, (p["x1"] - p["x0"]) / 2000)}" pos="{nums((p["x0"] + p["x1"]) / 2000, p["y"] / 1000, p["z"] / 1000)}" '
                     f'quat="0.70710678 0 0.70710678 0" rgba="0.75 0.76 0.78 1"/>\n' for p in pins) + sites + "    </body>\n  </worldbody>\n</mujoco>\n")
    e = entry(folder)
    meta = dict(name=name, description=e["summary"], category=spec["category"], mass=round(mass, 5), dimensions=[round(v / 1000, 5) for v in (b.xlen, b.ylen, b.zlen)], material="PETG",
                mujoco=dict(xml_path=f"{name}.xml", friction=FRICTION, max_timestep=0.002), perception=dict(aliases=spec["aliases"]),
                frames=dict(asset="The plate standard's frame, in metres: the origin is the turntable's centre on the plate's underside, the robot is at -X and up is +Z."),
                mobius=dict(**({"copies": spec["copies"]} if "copies" in spec else {}), standard=e["standard"], tasks=e["tasks"], holes=holes), provenance=source(folder, step))
    write(folder, name, xml, meta)
    print(f"{name}: {len(parts)} collision pieces hold {made:.0f} mm³, and the CAD holds {cad:.0f} mm³ ({100 * (made / cad - 1):+.2f}%)")


def inertia_diag(s):
    m = cq.Shape.matrixOfInertia(s)
    return m[0][0], m[1][1], m[2][2]


def main():
    for name in sys.argv[1:] or SIM:
        spec = SIM[name]
        folder = ROOT / "catalog" / spec["kind"] / name
        (build_plate if spec["kind"] == "plates" else build_maze if spec["shape"] == "maze" else build_object)(folder, name, spec)


if __name__ == "__main__":
    main()
