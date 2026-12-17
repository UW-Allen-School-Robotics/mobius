# Where this model comes from

[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie), folder `franka_fr3`, commit `c78175e250ba36b0c131b8886bdce64eb77bb22a`.
The model is © Franka Robotics under the Apache 2.0 licence in [LICENSE](LICENSE). That file also holds a BSD notice, which we kept.

We changed three things:
- **The visual meshes are thinner.** Their surfaces moved by 0.25 mm at most. They are STL files now, so `fr3.xml` names them as `.stl`. The collision shapes are the same.
- **`fr3_franka_hand.xml` is new.** It is `fr3.xml` with the Franka Hand from [franka_emika_panda](../franka_emika_panda), a wrist camera and gravity compensation.
- **The README's pictures and the other models aren't here.**
