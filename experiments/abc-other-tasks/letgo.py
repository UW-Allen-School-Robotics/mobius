"""Does a pass last once the arms let go? Ask ABC's own judge again, 2 seconds later.

    cd <the changed copy> && MUJOCO_GL=egl <ABC's repository>/.venv/bin/python <mobius>/experiments/abc-other-tasks/letgo.py turn_mug_right_side_up
"""
import sys

from end_states import let_go, trials

for task in sys.argv[1:]:
    passed = lasted = count = 0
    for r, env in trials(task):
        count += 1
        if r["success"]:
            let_go(env.model, env.data)
            still = bool(env.evaluate_task().to_info(squeeze=True)["success"])
            passed, lasted = passed + 1, lasted + still
            if not still:
                print(f"  seed {r['seed']} passed, and then failed after the arms let go")
    print(f"{task}: {passed} of {count} passed, and {lasted} of those still passed after the arms let go", flush=True)
