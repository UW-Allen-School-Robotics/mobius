"""Give a copy of ABC's simulator a judge that checks whether every mug really hangs on the rack.

    python strict_judge.py <a copy of ABC's repository>          # works on ABC's own scene, and on the copy that to_mobius.py changed

ABC's judge passes any mug that is near the rack. This one needs every mug to hang for 2 seconds in a row, with no arm, table or foot of the rack touching it.
ABC's answer stays in the result as `abc_judge_passed`.
"""
import sys
from pathlib import Path

JUDGE = '''

# --- A stricter judge: every mug hangs for 2 seconds in a row -----------------------------------------------------------------------------
HOLD_S = 2.0


def _hanging(self, model, data):
    """The mugs that hang: they touch the rack above its foot, or a mug that hangs there, and nothing else."""
    if getattr(self, "_shapes_of", None) is not model:
        root = [model.body(model.body_rootid[b]).name for b in model.geom_bodyid]
        tree = self._tree_body_name
        low = {}
        for g in range(model.ngeom):
            if root[g] == tree and model.geom_contype[g] and model.geom_dataid[g] >= 0:
                k = model.geom_dataid[g]
                v = model.mesh_vert[model.mesh_vertadr[k]:model.mesh_vertadr[k] + model.mesh_vertnum[k]]
                low[g] = (v @ data.geom_xmat[g].reshape(3, 3).T + data.geom_xpos[g])[:, 2].max()
        base = min(low.values())
        self._shapes_of, self._kind = model, [("foot" if low.get(g) == base else "rack") if r == tree else r if r in self.mug_names else "other" for g, r in enumerate(root)]
    touch = {m: set() for m in self.mug_names}
    for c in data.contact[:data.ncon]:
        a, b = self._kind[c.geom[0]], self._kind[c.geom[1]]
        if a != b:
            for x, y in ((a, b), (b, a)):
                if x in touch:
                    touch[x].add(y)
    free = {m for m, t in touch.items() if not t & {"foot", "other"}}
    hung = {m for m in free if "rack" in touch[m]}
    while more := {m for m in free - hung if touch[m] & hung}:
        hung |= more
    return {m for m in hung if not touch[m] & (set(touch) - hung)}


def _evaluate_model_data(self, model, data):
    result = self.evaluate_qpos_batch(np.asarray(data.qpos, dtype=np.float32)[None, :])
    t = float(data.time)
    if t < getattr(self, "_last_t", -1.0):                                   # a new trial
        self._since, self._strict_ever = None, False
    self._last_t = t
    hung = _hanging(self, model, data)
    if len(hung) == len(self.mug_names):
        self._since = t if getattr(self, "_since", None) is None else self._since
    else:
        self._since = None
    now = self._since is not None and t - self._since >= HOLD_S
    self._strict_ever = getattr(self, "_strict_ever", False) or now
    metrics = dict(result.metrics, abc_judge_passed=result.metrics["ever_success"], mugs_hanging=[sorted(hung)], ever_success=np.array([self._strict_ever]))
    return TaskEvalResult(reward=np.array([len(hung) / len(self.mug_names)], dtype=np.float32), success=np.array([now]), metrics=metrics)


MugOnRackEvaluator.evaluate_model_data = _evaluate_model_data
'''
STATES = '''            if os.environ.get("MOBIUS_STATES"):
                os.makedirs(os.environ["MOBIUS_STATES"], exist_ok=True)
                np.savez(f"{os.environ['MOBIUS_STATES']}/{seed}.npz", seed=seed, qpos=env.env.data.qpos, ctrl=env.env.data.ctrl, success=bool(world["success"]))
'''

if __name__ == "__main__":
    root = Path(sys.argv[1])
    p = root / "abc_sim" / "task_eval" / "mug_tree.py"
    t = p.read_text()
    assert "_evaluate_model_data" not in t
    p.write_text(t + JUDGE)
    p = root / "abc_minimal" / "eval_policy.py"
    t = p.read_text()
    if "MOBIUS_STATES" not in t:                                             # to_mobius.py adds this too
        old = "            worlds.append(world)\n            print(\n"
        assert t.count(old) == 1
        t = t.replace(old, STATES + old).replace("import concurrent.futures\n", "import concurrent.futures\nimport os\n", 1)
    old = "                f\"steps={steps}\","
    assert t.count(old) == 1
    p.write_text(t.replace(old, "                f\"steps={steps} abc_judge={bool(final_eval.get('abc_judge_passed'))}\","))
