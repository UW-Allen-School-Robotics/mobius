# Where this model comes from

[MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie), folder `franka_emika_panda`, commit `c78175e250ba36b0c131b8886bdce64eb77bb22a`.
The model is © Franka Robotics under the Apache 2.0 licence in [LICENSE](LICENSE). This folder holds only the Franka Hand.

We made the visual meshes thinner. Their surfaces moved by 0.25 mm at most, and they are STL files now, so `hand.xml` names them as `.stl`. The collision shapes are the same.
