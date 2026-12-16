"""Turn a copy of ABC's simulator into MÖBIUS's flat top, with two YAM arms.

    python to_mobius.py <a copy of ABC's repository>

ABC's objects, random places, judges, cameras, light and evaluation stay as they are. These change:
- the arms stand 305 mm from the middle, not 310, with their bases level with the top,
- ABC's gate and its tall walls go. MÖBIUS's white wing, walls, goRAIL frame, two posts and the turntable's raised middle come in their place,
- objects start clear of the turntable's raised middle. Otherwise they start wherever ABC puts them: the flat top is as big as ABC's table.
ABC's frame is MÖBIUS's moved by (0.9025, 0, 0.456). The hatch stays shut, and the belts under the top can't be seen, so they aren't drawn.
"""
import re
import sys
from pathlib import Path

SCENES = ["yam_mug_flip_scene", "yam_dishrack_base", "yam_sweep_scene", "yam_mug_tree_scene", "yam_put_bottles_scene"]
X, Z = 0.9025, 0.456
WHITE, FOAM, RAIL = "0.97 0.97 0.97 1", "0.95 0.93 0.96 1", "0.75 0.76 0.78 1"
# MÖBIUS's frame: name, colour, x, y and z from and to
PARTS = [("wing", WHITE, (-0.882, -0.600), (-0.406, 0.406), (0.274, 0.292)), ("raised_middle", WHITE, (-0.078, 0.078), (-0.078, 0.078), (0.294, 0.309)),
         ("back", FOAM, (-0.005, 0.0), (-0.645, 0.645), (0.294, 0.896)), ("side_left", FOAM, (-0.864, 0.0), (0.645, 0.650), (0.294, 0.896)),
         ("side_right", FOAM, (-0.864, 0.0), (-0.650, -0.645), (0.294, 0.896)), ("front_bar", RAIL, (-0.888, -0.864), (-0.660, 0.660), (0.896, 0.920)),
         ("back_bar", RAIL, (0.0, 0.024), (-0.660, 0.660), (0.896, 0.920)), ("left_rail", RAIL, (-0.864, 0.0), (0.636, 0.660), (0.896, 0.920)),
         ("right_rail", RAIL, (-0.864, 0.0), (-0.660, -0.636), (0.896, 0.920)), ("front_post", RAIL, (-0.888, -0.864), (-0.012, 0.012), (0.294, 1.206)),
         ("camera_post", RAIL, (-0.012, 0.012), (-0.012, 0.012), (0.294, 1.0))]


def geoms():
    out = []
    for name, rgba, *spans in PARTS:
        mid = [(a + b) / 2 + shift for (a, b), shift in zip(spans, (X, 0, Z))]
        half = [(b - a) / 2 for a, b in spans]
        out.append(f'    <geom name="mobius_{name}" type="box" pos="{mid[0]:.4f} {mid[1]:.4f} {mid[2]:.4f}" size="{half[0]:.4f} {half[1]:.4f} {half[2]:.4f}" group="2" rgba="{rgba}"/>')
    return "\n".join(out)


def scene(text):
    def swap(pattern, new, count):
        nonlocal text
        text, n = re.subn(pattern, new, text, flags=re.S)
        assert n == count, (n, count, pattern)
    swap(r'[ ]*<geom type="mesh"[^>]*mesh="base_visual_gate"/>', lambda _: geoms(), 1)
    swap(r'[ ]*<geom size="0\.2975 0\.65 0\.375"[^>]*/>\n', "", 1)
    swap(r'[ ]*<geom size="0\.015 0\.015 0\.(45|59)"[^>]*/>\n', "", 3)
    swap(r'[ ]*<geom name="(back|left|right)_wall(_collision)?"[^>]*/>\n', "", 6)
    swap(r'(<body name="left_arm" pos=)"0\.2525 0\.31 0\.7[56]"', r'\1"0.2525 0.305 0.75"', 1)
    swap(r'(<body name="right_arm" pos=)"0\.2525 -0\.31 0\.7[56]"', r'\1"0.2525 -0.305 0.75"', 1)
    return text


BOUNDS = '''

# --- MÖBIUS's flat top ---------------------------------------------------------------------------------------------------------------
# Objects start clear of the turntable's raised middle. The radii are each thing's reach from its own middle, in metres.
_MOBIUS_REACH = {"tray": 0.17, "dishrack": 0.22, "plate": 0.13, "mug_tree": 0.10, "mug": 0.07, "bin": 0.13, "brush": 0.12, "dustpan": 0.12, "trash": 0.03, "bottle": 0.09}
_abc_bounds_ok = SceneRandomizer._bounds_ok


def _mobius_bounds_ok(self, states):
    if not _abc_bounds_ok(self, states):
        return False
    for name, s in states.items():
        x, y = s["pos"][0], s["pos"][1]
        reach = next((r for k, r in _MOBIUS_REACH.items() if name.startswith(k)), 0.10)
        if (max(abs(x - 0.9025) - 0.078, 0) ** 2 + max(abs(y) - 0.078, 0) ** 2) ** 0.5 < reach:
            return False
    return True


SceneRandomizer._bounds_ok = _mobius_bounds_ok
'''

if __name__ == "__main__":
    root = Path(sys.argv[1])
    for name in SCENES:
        p = root / "abc_sim" / "models" / f"{name}.xml"
        p.write_text(scene(p.read_text()))
    p = root / "abc_sim" / "randomization" / "core.py"
    assert "_mobius_bounds_ok" not in p.read_text()
    p.write_text(p.read_text() + BOUNDS)
    p = root / "abc_minimal" / "eval_policy.py"                                   # keep each trial's last state, for letgo.py and hang_check.py
    t = p.read_text()
    old = "            worlds.append(world)\n            print(\n"
    assert t.count(old) == 1
    p.write_text(t.replace(old, '''            if os.environ.get("MOBIUS_STATES"):
                os.makedirs(os.environ["MOBIUS_STATES"], exist_ok=True)
                np.savez(f"{os.environ['MOBIUS_STATES']}/{seed}.npz", seed=seed, qpos=env.env.data.qpos, ctrl=env.env.data.ctrl, success=bool(world["success"]))
''' + old).replace("import concurrent.futures\n", "import concurrent.futures\nimport os\n", 1))
    print("changed", len(SCENES), "scenes")
