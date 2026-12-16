"""Does a mug that ABC's judge calls hung really hang? It has to touch the rack and nothing else, 2 seconds after the arms let go.

    cd <the changed copy> && MUJOCO_GL=egl <ABC's repository>/.venv/bin/python <mobius>/experiments/abc-other-tasks/hang_check.py
"""
from end_states import let_go, touching, trials

passed = hung = 0
for r, env in trials("hang_mug_on_mug_rack"):
    if not r["success"]:
        continue
    m, d = env.model, env.data
    mugs = [m.body(b).name for b in range(m.nbody) if m.body(b).name.startswith("mug_") and m.body_jntnum[b]]
    before = {x: sorted(touching(m, d, x)) for x in mugs}
    let_go(m, d)
    after = {x: touching(m, d, x) for x in mugs}
    every = all(t == {"mug_tree"} for t in after.values())
    passed, hung = passed + 1, hung + every
    print(f"  seed {r['seed']}: " + ". ".join(f"{x} touched {', '.join(before[x]) or 'nothing'}, and then {', '.join(sorted(after[x])) or 'nothing'}" for x in mugs))
print(f"{passed} trials passed ABC's judge, and in {hung} of them every mug hung on the rack")
