// Written by build.py. Edit the TOML files instead.
const CATALOG = {
 "levels": [
  "sketch",
  "cad",
  "simulated",
  "built",
  "tested"
 ],
 "licences": {
  "CC-BY-4.0": [
   "CC BY 4.0",
   "https://creativecommons.org/licenses/by/4.0/"
  ],
  "CC-BY-SA-4.0": [
   "CC BY-SA 4.0",
   "https://creativecommons.org/licenses/by-sa/4.0/"
  ],
  "CC-BY-NC-SA-4.0": [
   "CC BY-NC-SA 4.0",
   "https://creativecommons.org/licenses/by-nc-sa/4.0/"
  ]
 },
 "levers": [
  {
   "id": "shape",
   "group": "task",
   "name": "Shape",
   "question": "Which outline must the part match?",
   "settings": [
    {
     "id": "round",
     "name": "Round"
    },
    {
     "id": "rectangle",
     "name": "Rectangle"
    },
    {
     "id": "hexagon",
     "name": "Hexagon"
    }
   ]
  },
  {
   "id": "clearance",
   "group": "task",
   "name": "Fit",
   "question": "How tight is the hole?",
   "settings": [
    {
     "id": "loose",
     "name": "Loose"
    },
    {
     "id": "tight",
     "name": "Tight"
    }
   ]
  },
  {
   "id": "path",
   "group": "task",
   "name": "Path",
   "question": "How does the part go through?",
   "settings": [
    {
     "id": "drop",
     "name": "Drop it in"
    },
    {
     "id": "screw",
     "name": "Screw it in"
    },
    {
     "id": "maze",
     "name": "Steer it through a maze"
    },
    {
     "id": "trapped",
     "name": "Slide it along a maze that holds it"
    }
   ]
  },
  {
   "id": "cover",
   "group": "task",
   "name": "Cover",
   "question": "Does a lid cover the hole?",
   "settings": [
    {
     "id": "open",
     "name": "No lid"
    },
    {
     "id": "stays",
     "name": "A lid that stays open"
    },
    {
     "id": "lid",
     "name": "A lid that springs shut"
    },
    {
     "id": "latch",
     "name": "A lid that springs shut and latches"
    }
   ]
  },
  {
   "id": "drawer",
   "group": "task",
   "name": "Drawer",
   "question": "Must the robot open a drawer?",
   "settings": [
    {
     "id": "none",
     "name": "No drawer"
    },
    {
     "id": "stays",
     "name": "It stays open"
    },
    {
     "id": "spring",
     "name": "It springs shut"
    },
    {
     "id": "first",
     "name": "The part goes in first"
    },
    {
     "id": "shut",
     "name": "Shut it again"
    }
   ]
  },
  {
   "id": "release",
   "group": "task",
   "name": "Trap door",
   "question": "What lets the part fall?",
   "settings": [
    {
     "id": "none",
     "name": "Nothing holds it"
    },
    {
     "id": "turn",
     "name": "Turn a knob afterwards"
    },
    {
     "id": "hold",
     "name": "Hold a knob open"
    }
   ]
  },
  {
   "id": "pattern",
   "group": "run",
   "name": "Pattern",
   "question": "Which quadrant comes next?",
   "settings": [
    {
     "id": "same",
     "name": "The same one"
    },
    {
     "id": "random",
     "name": "One of four, at random"
    }
   ]
  },
  {
   "id": "speed",
   "group": "run",
   "name": "Belt speed",
   "question": "Is the part moving?",
   "settings": [
    {
     "id": "stopped",
     "name": "Stopped"
    },
    {
     "id": "slow",
     "name": "Slow"
    },
    {
     "id": "fast",
     "name": "Fast"
    }
   ]
  },
  {
   "id": "pass",
   "group": "run",
   "name": "Handover",
   "question": "How do two arms share a part?",
   "settings": [
    {
     "id": "tray",
     "name": "Through a tray"
    },
    {
     "id": "hands",
     "name": "Hand to hand"
    }
   ]
  },
  {
   "id": "knowledge",
   "group": "run",
   "name": "Knowledge",
   "question": "What does the robot know about a part?",
   "settings": [
    {
     "id": "told",
     "name": "Everything"
    },
    {
     "id": "ask",
     "name": "It can ask the reader"
    },
    {
     "id": "task",
     "name": "The task alone"
    }
   ]
  },
  {
   "id": "tool",
   "group": "run",
   "name": "Tool",
   "question": "What turns the screw?",
   "needs": {
    "path": "screw"
   },
   "settings": [
    {
     "id": "fingers",
     "name": "Fingers"
    },
    {
     "id": "driver",
     "name": "A driver"
    }
   ]
  }
 ],
 "families": [
  {
   "id": "place",
   "name": "Place and insert",
   "summary": "Put a part into a hole, from a loose drop to a tight fit."
  },
  {
   "id": "threads",
   "name": "Threads and tools",
   "summary": "Turn things: screws, a driver, threaded parts and gears."
  },
  {
   "id": "mechanisms",
   "name": "Mechanisms",
   "summary": "Lids, drawers and knobs that move, latch and spring back."
  },
  {
   "id": "paths",
   "name": "Paths and mazes",
   "summary": "Lead a part along a way that holds it, by sight or by touch."
  },
  {
   "id": "search",
   "name": "Search and pack",
   "summary": "Find one object among many, and pack or empty a space."
  },
  {
   "id": "controls",
   "name": "Controls",
   "summary": "Buttons, switches, knobs and sliders that show their own goal and reset themselves."
  }
 ],
 "chains": [
  {
   "id": "peg",
   "short": "Pegs",
   "name": "From dropping a peg to steering it",
   "kind": "ladder",
   "summary": "The same pegs, from letting one drop through a loose hole, to a tight insertion, to sliding one along a maze that holds it."
  },
  {
   "id": "assembly",
   "short": "Assembly",
   "name": "Build it, then take it apart",
   "kind": "sequence",
   "summary": "One robot screws two parts together. Then a robot takes them apart again, so the parts can ride round once more."
  },
  {
   "id": "cabinet",
   "short": "Cabinet",
   "name": "Pack, find, unpack",
   "kind": "sequence",
   "summary": "The robot packs the cabinet, then finds one object in it, then empties it. Each task starts where the last one left the cabinet."
  },
  {
   "id": "knob",
   "short": "Knob",
   "name": "Turn a knob, then hold it",
   "kind": "ladder",
   "summary": "First the robot turns a knob to release a part. Then it has to hold the knob open with one hand while the other hand works."
  }
 ],
 "tasks": [
  {
   "name": "Drop a part through",
   "order": 1,
   "summary": "The robot matches a part to its hole and lets go. The holes are 10 or 24 mm deep, so it doesn't have to hold the part as straight.",
   "easier_than": "fmb-insertion",
   "skill": "Pick and place",
   "family": "place",
   "chain": {
    "id": "peg",
    "step": 1
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "cover": "open",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the part",
     "seen_by": "camera"
    },
    {
     "do": "Put it through its hole",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "simulated",
    "proof": "site/img/turntable.webp"
   },
   "simulated": {
    "environment": "mobius/drop-through-v0",
    "policy": "A script that is told where the peg is",
    "trials": 12,
    "successes": 12,
    "arm_height_mm": 250,
    "date": "2026-12-16"
   },
   "id": "drop-through",
   "clip": [
    {
     "at": 0,
     "say": "Match each part to its hole."
    },
    {
     "at": 3.6,
     "say": "Let go, and it drops onto the belts below."
    }
   ],
   "clip_version": "6ef5e6c4"
  },
  {
   "name": "Insert a peg",
   "order": 2,
   "summary": "The holes are 50 mm deep, so the robot has to hold the peg straight.",
   "skill": "Precise insertion",
   "family": "place",
   "chain": {
    "id": "peg",
    "step": 2
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "cover": "open",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the peg",
     "seen_by": "camera"
    },
    {
     "do": "Put it through its hole",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "simulated",
    "proof": "site/img/insert.webp"
   },
   "match": {
    "benchmark": "FMB",
    "task": "Peg insertion",
    "kind": "direct",
    "differs": "The holes are as deep as FMB's. Our pegs are 60 mm long, and FMB's are 100 or 150 mm. The hexagon peg has 1.0 mm of room on each side, and FMB's has 1.5 mm.",
    "link": "https://functional-manipulation-benchmark.github.io/"
   },
   "simulated": {
    "environment": "mobius/fmb-insertion-v0",
    "policy": "A script that is told where the peg is",
    "trials": 12,
    "successes": 12,
    "arm_height_mm": 250,
    "date": "2026-12-16"
   },
   "id": "fmb-insertion",
   "clip": [
    {
     "at": 0,
     "say": "Line the peg up with a tight hole."
    },
    {
     "at": 2.3,
     "say": "Keep it straight for all 50 mm."
    },
    {
     "at": 4.5,
     "say": "Let go."
    }
   ],
   "clip_version": "a5ffdcb1"
  },
  {
   "name": "Screw a part through",
   "order": 3,
   "summary": "The robot turns a screw 1½ turns. The screw drops when its thread runs out.",
   "skill": "Turning and regrasping",
   "family": "threads",
   "arms": 1,
   "levers": {
    "path": "screw",
    "cover": "open",
    "release": "none",
    "tool": "fingers"
   },
   "steps": [
    {
     "do": "Pick the screw",
     "seen_by": "camera"
    },
    {
     "do": "Turn it until the thread catches",
     "seen_by": "camera"
    },
    {
     "do": "Turn it all the way through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/screw.webp"
   },
   "match": {
    "benchmark": "FurnitureBench",
    "task": "Table leg",
    "kind": "skill",
    "differs": "Both tasks take a 540° turn. Their leg ends up tight.",
    "link": "https://github.com/clvrai/furniture-bench"
   },
   "id": "screw-through",
   "clip": [
    {
     "at": 0,
     "say": "Set the screw in a threaded hole."
    },
    {
     "at": 1.5,
     "say": "Turn it, let go, and grip it again."
    },
    {
     "at": 4.4,
     "say": "The thread runs out, and it drops."
    }
   ],
   "clip_version": "7aa327ab"
  },
  {
   "name": "Turn a driver",
   "order": 4,
   "summary": "The robot drops a short screw into a ring, turns it through with a driver and puts the driver back.",
   "skill": "Tool use",
   "family": "threads",
   "arms": 1,
   "levers": {
    "path": "screw",
    "cover": "open",
    "release": "none",
    "tool": "driver"
   },
   "steps": [
    {
     "do": "Drop the screw into the ring",
     "seen_by": "camera"
    },
    {
     "do": "Take the driver",
     "seen_by": "camera"
    },
    {
     "do": "Turn the screw all the way through",
     "seen_by": "gate"
    },
    {
     "do": "Put the driver back",
     "seen_by": "camera"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/driver-cad.webp"
   },
   "match": {
    "benchmark": "ContactBench",
    "task": "Screwdriver",
    "kind": "direct",
    "differs": "Our screw drops through at the end.",
    "link": "https://jingyi-xiang.github.io/contactbench"
   },
   "id": "driver",
   "clip": [
    {
     "at": 0,
     "say": "A short screw sinks where fingers can't reach."
    },
    {
     "at": 1.5,
     "say": "Take the driver."
    },
    {
     "at": 3.9,
     "say": "Turn the screw until it drops."
    },
    {
     "at": 6.6,
     "say": "Put the driver back."
    }
   ],
   "clip_version": "00fdbe4b"
  },
  {
   "name": "Hold a lid open",
   "order": 5,
   "summary": "One arm holds a sprung lid while the other puts the part in.",
   "skill": "Two arms at once",
   "family": "mechanisms",
   "arms": 2,
   "levers": {
    "path": "drop",
    "cover": "lid",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the part",
     "seen_by": "camera"
    },
    {
     "do": "Hold the lid open",
     "seen_by": "camera"
    },
    {
     "do": "Put the part through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/lid.webp"
   },
   "match": {
    "benchmark": "DuoBench",
    "task": "Hinge-Chest",
    "kind": "skill",
    "differs": "Their task opens a small chest for a cube.",
    "link": "https://duobench.github.io/"
   },
   "id": "sprung-lid",
   "clip": [
    {
     "at": 0,
     "say": "One hand holds a sprung lid open."
    },
    {
     "at": 2.0,
     "say": "The other puts the part in."
    },
    {
     "at": 5.1,
     "say": "Let go, and the lid shuts itself."
    }
   ],
   "clip_version": "8fef99c1"
  },
  {
   "name": "Open and shut a drawer",
   "order": 6,
   "summary": "The robot pulls a drawer all the way open, drops the part through, and shuts the drawer for the next trial.",
   "skill": "Steps in order",
   "family": "mechanisms",
   "arms": 1,
   "levers": {
    "path": "drop",
    "drawer": "shut",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pull the drawer all the way open",
     "seen_by": "camera"
    },
    {
     "do": "Put the part through",
     "seen_by": "gate and tag"
    },
    {
     "do": "Shut the drawer",
     "seen_by": "camera"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/drawer-cad.webp"
   },
   "match": {
    "benchmark": "LIBERO",
    "task": "Open the top drawer and put the bowl inside",
    "kind": "skill",
    "differs": "Their task is in simulation, and the bowl stays in the drawer.",
    "link": "https://github.com/Lifelong-Robot-Learning/LIBERO"
   },
   "id": "drawer",
   "clip": [
    {
     "at": 0,
     "say": "Pull the drawer all the way open."
    },
    {
     "at": 2.4,
     "say": "Now the two holes line up."
    },
    {
     "at": 5.2,
     "say": "Shut it for the next trial."
    }
   ],
   "clip_version": "9ff09903"
  },
  {
   "name": "Steer through a maze",
   "order": 7,
   "summary": "The robot lowers, turns and lifts a part until a hidden pin has been through its maze. A program makes new mazes.",
   "skill": "Moving by touch",
   "family": "paths",
   "arms": 1,
   "levers": {
    "path": "maze",
    "cover": "open",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the part",
     "seen_by": "camera"
    },
    {
     "do": "Find the way in",
     "seen_by": "camera"
    },
    {
     "do": "Bring the part through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "simulated",
    "proof": "site/img/maze-cad.webp"
   },
   "simulated": {
    "environment": "mobius/maze-v0",
    "policy": "A script that is told where the part is and the way through its maze",
    "trials": 12,
    "successes": 12,
    "arm_height_mm": 250,
    "date": "2026-12-14"
   },
   "id": "maze",
   "clip": [
    {
     "at": 0,
     "say": "A hidden pin sits in the hole."
    },
    {
     "at": 1.1,
     "say": "Lower, turn and feel the way through."
    },
    {
     "at": 6.2,
     "say": "The pin leaves the groove, and the part drops."
    }
   ],
   "clip_version": "d4bbc3ef"
  },
  {
   "name": "Turn a knob to release",
   "order": 8,
   "summary": "The part waits on a shutter until the robot turns a knob.",
   "skill": "Steps in order",
   "family": "mechanisms",
   "chain": {
    "id": "knob",
    "step": 1
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "cover": "open",
    "release": "turn"
   },
   "steps": [
    {
     "do": "Put the part in the ring",
     "seen_by": "camera"
    },
    {
     "do": "Turn the knob until the part falls",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/knob-cad.webp"
   },
   "match": {
    "benchmark": "BusyBox",
    "task": "Knob",
    "kind": "skill",
    "differs": "Their knob stops at a number. Ours releases a part.",
    "link": "https://arxiv.org/html/2602.05441"
   },
   "id": "knob-release",
   "clip": [
    {
     "at": 0,
     "say": "The part waits on a shutter."
    },
    {
     "at": 3.0,
     "say": "Turn the knob all the way."
    },
    {
     "at": 4.6,
     "say": "The part drops, and the shutter shuts itself."
    }
   ],
   "clip_version": "fe53369e"
  },
  {
   "name": "Hold a knob open",
   "order": 9,
   "summary": "One arm holds the knob open while the other puts the part in. The shutter shuts by itself.",
   "skill": "Two arms at once",
   "family": "mechanisms",
   "chain": {
    "id": "knob",
    "step": 2
   },
   "arms": 2,
   "levers": {
    "path": "drop",
    "cover": "open",
    "release": "hold"
   },
   "steps": [
    {
     "do": "Pick the part",
     "seen_by": "camera"
    },
    {
     "do": "Hold the knob open",
     "seen_by": "camera"
    },
    {
     "do": "Put the part through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/knob-cad.webp"
   },
   "match": {
    "benchmark": "DuoBench",
    "task": "Spring-Door",
    "kind": "skill",
    "differs": "Their task holds a sprung microwave door, in simulation.",
    "link": "https://duobench.github.io/"
   },
   "id": "knob-hold",
   "clip": [
    {
     "at": 0,
     "say": "One hand turns the knob and holds it."
    },
    {
     "at": 2.0,
     "say": "The other puts the part in."
    },
    {
     "at": 4.9,
     "say": "Let go, and the shutter shuts itself."
    }
   ],
   "clip_version": "afe17ede"
  },
  {
   "name": "Screw two parts together",
   "order": 10,
   "summary": "The robot screws a headless screw into a block. Only a finished piece reaches the hole.",
   "skill": "Assembly with threads",
   "family": "threads",
   "chain": {
    "id": "assembly",
    "step": 1
   },
   "arms": 2,
   "levers": {
    "path": "drop",
    "cover": "open",
    "drawer": "none",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick both parts",
     "seen_by": "camera"
    },
    {
     "do": "Screw them together",
     "seen_by": "camera"
    },
    {
     "do": "Push the piece across the track",
     "seen_by": "gate and both tags"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/assembly-cad.webp"
   },
   "match": {
    "benchmark": "NIST Assembly Task Board 1",
    "task": "Nut threading",
    "kind": "skill",
    "differs": "Their board also tests pegs, gears and connectors.",
    "link": "https://www.nist.gov/el/intelligent-systems-division-73500/robotic-grasping-and-manipulation-assembly/assembly"
   },
   "id": "assemble",
   "clip": [
    {
     "at": 0,
     "say": "Screw the two parts together."
    },
    {
     "at": 2.7,
     "say": "Stand the piece in a sliding frame."
    },
    {
     "at": 5.0,
     "say": "Push it along. Only a finished piece reaches the hole."
    }
   ],
   "clip_version": "8f58810d"
  },
  {
   "name": "Take two parts apart",
   "order": 11,
   "summary": "The robot unscrews the piece and puts each part through its own hole.",
   "skill": "Disassembly",
   "family": "threads",
   "chain": {
    "id": "assembly",
    "step": 2
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "cover": "open",
    "drawer": "none",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the piece",
     "seen_by": "camera"
    },
    {
     "do": "Unscrew it",
     "seen_by": "camera"
    },
    {
     "do": "Put the screw through its hole",
     "seen_by": "gate and tag"
    },
    {
     "do": "Put the block through its slot",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/assembly-cad.webp"
   },
   "id": "take-apart",
   "clip": [
    {
     "at": 0,
     "say": "Stand the piece in the bench."
    },
    {
     "at": 1.3,
     "say": "Unscrew it."
    },
    {
     "at": 3.3,
     "say": "Put the screw through its hole."
    },
    {
     "at": 6.2,
     "say": "Put the block through its slot."
    }
   ],
   "clip_version": "63cfd7fe"
  },
  {
   "name": "Hold a drawer open",
   "order": 12,
   "summary": "One arm holds a sprung drawer open while the other puts the part in. The drawer shuts by itself.",
   "skill": "Two arms at once",
   "family": "mechanisms",
   "arms": 2,
   "levers": {
    "path": "drop",
    "drawer": "spring",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the part",
     "seen_by": "camera"
    },
    {
     "do": "Hold the drawer open",
     "seen_by": "camera"
    },
    {
     "do": "Put the part through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/drawer-spring-cad.webp"
   },
   "match": {
    "benchmark": "DuoBench",
    "task": "Spring-Door",
    "kind": "skill",
    "differs": "Their task holds a sprung microwave door, in simulation.",
    "link": "https://duobench.github.io/"
   },
   "id": "drawer-hold",
   "clip": [
    {
     "at": 0,
     "say": "One hand pulls the drawer open and holds it."
    },
    {
     "at": 2.0,
     "say": "The other drops the part through."
    },
    {
     "at": 4.9,
     "say": "Let go, and the drawer shuts itself."
    }
   ],
   "clip_version": "987bd441"
  },
  {
   "name": "Slide a trapped peg",
   "order": 13,
   "summary": "The peg has a groove, and the maze holds it by the groove. The robot slides it to the hole where it falls through, and the turntable turns on the way.",
   "skill": "Moving along a path",
   "family": "paths",
   "chain": {
    "id": "peg",
    "step": 3
   },
   "arms": 1,
   "levers": {
    "path": "trapped",
    "cover": "open",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the peg",
     "seen_by": "camera"
    },
    {
     "do": "Lower it through its hole into the maze",
     "seen_by": "camera"
    },
    {
     "do": "Slide it to the last hole",
     "seen_by": "camera"
    },
    {
     "do": "Let it fall through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "catalog/plates/trapped-maze-deck/check.json"
   },
   "id": "trapped-maze",
   "clip": [
    {
     "at": 0.0,
     "say": "A hole of the same shape lets the grooved peg in."
    },
    {
     "at": 1.7,
     "say": "The groove sits level with the top of the maze."
    },
    {
     "at": 2.6,
     "say": "Now the peg can slide. It can't lift out or fall over."
    },
    {
     "at": 4.7,
     "say": "At the last hole, it falls through."
    },
    {
     "at": 6.6,
     "say": "The round peg drops into the maze."
    },
    {
     "at": 7.95,
     "say": "It slides past the dead ends."
    },
    {
     "at": 11.4,
     "say": "The robot lets go, and the deck turns with the peg inside."
    },
    {
     "at": 13.45,
     "say": "Then the robot carries on."
    },
    {
     "at": 14.52,
     "say": "The robot lets go, and the deck turns with the peg inside."
    },
    {
     "at": 16.57,
     "say": "Then the robot carries on."
    },
    {
     "at": 18.37,
     "say": "The last hole is over the chute, and the peg falls through."
    }
   ],
   "clip_version": "c8f74151"
  },
  {
   "name": "Sort trapped pegs",
   "order": 14,
   "summary": "Three shapes share one maze, and their paths cross. Each peg goes in and comes out only through a hole of its own shape.",
   "skill": "Moving along a path",
   "family": "paths",
   "arms": 1,
   "levers": {
    "path": "trapped",
    "cover": "open",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the peg",
     "seen_by": "camera"
    },
    {
     "do": "Lower it through its hole into the maze",
     "seen_by": "camera"
    },
    {
     "do": "Slide it to the last hole",
     "seen_by": "camera"
    },
    {
     "do": "Let it fall through",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "catalog/plates/trapped-maze-shapes-deck/check.json"
   },
   "id": "trapped-maze-shapes",
   "clip": [
    {
     "at": 0.0,
     "say": "The round peg goes into the round hole."
    },
    {
     "at": 1.35,
     "say": "It goes straight over the crossing on its way."
    },
    {
     "at": 2.08,
     "say": "The robot lets go, and the deck turns with the peg inside."
    },
    {
     "at": 4.13,
     "say": "It goes straight over the crossing on its way."
    },
    {
     "at": 5.93,
     "say": "Only the round peg fits this hole, and it falls through."
    },
    {
     "at": 7.08,
     "say": "The deck turns the hexagon hole to the robot."
    },
    {
     "at": 8.13,
     "say": "The hexagon peg goes into the hexagon hole."
    },
    {
     "at": 9.53,
     "say": "The robot lets go, and the deck turns with the peg inside."
    },
    {
     "at": 11.58,
     "say": "It goes straight over the crossing on its way."
    },
    {
     "at": 14.4,
     "say": "Only the hexagon peg fits this hole, and it falls through."
    },
    {
     "at": 15.55,
     "say": "The deck turns the rectangle hole to the robot."
    },
    {
     "at": 16.6,
     "say": "The rectangle peg goes into the rectangle hole."
    },
    {
     "at": 18.0,
     "say": "The robot lets go, and the deck turns with the peg inside."
    },
    {
     "at": 20.05,
     "say": "It goes straight over the crossing on its way."
    },
    {
     "at": 22.53,
     "say": "Only the rectangle peg fits this hole, and it falls through."
    }
   ],
   "clip_version": "e186bc1e"
  },
  {
   "name": "Squeeze a soft part through",
   "order": 15,
   "summary": "A soft part is too wide for its hole. The robot lines it up and squeezes it by the right amount, and it goes through.",
   "skill": "Handling soft parts",
   "family": "place",
   "arms": 1,
   "levers": {
    "path": "drop",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pick the soft part",
     "seen_by": "camera"
    },
    {
     "do": "Line it up and squeeze it",
     "seen_by": "camera"
    },
    {
     "do": "Lower it through and let go",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/squeeze-cad.webp"
   },
   "id": "squeeze",
   "clip": [
    {
     "at": 0,
     "say": "This soft part is too wide for its hole."
    },
    {
     "at": 1.0,
     "say": "Squeeze it too little, and it stays too wide."
    },
    {
     "at": 2.35,
     "say": "Squeeze it too much, and it gets too long."
    },
    {
     "at": 3.85,
     "say": "Squeeze it just right, and it goes in."
    },
    {
     "at": 5.65,
     "say": "Let go, and it springs open and falls."
    },
    {
     "at": 6.65,
     "say": "The second part has springy arms."
    },
    {
     "at": 7.65,
     "say": "Squeeze its top, and its feet close."
    }
   ],
   "clip_version": "14928819"
  },
  {
   "name": "Put a part away in a drawer",
   "order": 16,
   "summary": "The robot pulls a drawer out by its handle, lays the part in and pushes it shut. Shutting it drops the part into the chute.",
   "skill": "Steps in order",
   "family": "mechanisms",
   "arms": 1,
   "levers": {
    "path": "drop",
    "drawer": "first",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pull the drawer out by its handle",
     "seen_by": "camera"
    },
    {
     "do": "Lay the part in",
     "seen_by": "camera"
    },
    {
     "do": "Push the drawer shut",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/box-drawer-cad.webp"
   },
   "match": {
    "benchmark": "RLBench",
    "task": "Put an item in a drawer",
    "kind": "skill",
    "differs": "Their task is in simulation, and the item stays in the drawer.",
    "link": "https://github.com/stepjam/RLBench"
   },
   "id": "box-drawer",
   "picture": "img/task-box-drawer.webp?v=b3c41d70"
  },
  {
   "name": "Mesh a gear on a shaft",
   "order": 17,
   "summary": "The robot slides a loose shaft in under the crank's gear until it drops into place, and then slides a gear onto it. A crank or a motor turns the gears, and at one place in the turn the shaft and its gear fall through.",
   "skill": "Assembly with gears",
   "family": "threads",
   "arms": 1,
   "levers": {
    "path": "drop",
    "release": "turn"
   },
   "steps": [
    {
     "do": "Slide the shaft in under the gear, and let it drop into its hole",
     "seen_by": "camera"
    },
    {
     "do": "Slide the gear on until it meshes",
     "seen_by": "camera"
    },
    {
     "do": "Turn the gears until both parts fall through",
     "seen_by": "gate and both tags"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/gears-cad.webp"
   },
   "match": {
    "benchmark": "NIST Assembly Task Board 1",
    "task": "Gear meshing",
    "kind": "skill",
    "differs": "Their shafts are fixed to the board. Ours is loose, so both parts come back.",
    "link": "https://www.nist.gov/el/intelligent-systems-division-73500/robotic-grasping-and-manipulation-assembly/assembly"
   },
   "id": "gears",
   "clip": [
    {
     "at": 0,
     "say": "Slide the shaft in under the gear's edge, and let it drop onto five ledges."
    },
    {
     "at": 3.5,
     "say": "Slide the gear down the shaft until it meshes."
    },
    {
     "at": 6.9,
     "say": "Turn the crank. Its knob spins, so the hand doesn't have to."
    },
    {
     "at": 10.8,
     "say": "At one place in the turn, the shaft and its gear fall through together."
    }
   ],
   "clip_version": "e900904f"
  },
  {
   "name": "Pack a cabinet",
   "order": 18,
   "summary": "The robot puts every object into a small acrylic cabinet and shuts the door. MÖBIUS measures how full the cabinet is and counts the objects that fell down the chute.",
   "skill": "Packing",
   "family": "search",
   "chain": {
    "id": "cabinet",
    "step": 1
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "release": "none"
   },
   "steps": [
    {
     "do": "Open the door",
     "seen_by": "camera"
    },
    {
     "do": "Put the objects inside",
     "seen_by": "camera"
    },
    {
     "do": "Shut the door",
     "seen_by": "camera"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/cabinet-kit-parts.webp"
   },
   "match": {
    "benchmark": "RLBench",
    "task": "Put groceries in a cupboard",
    "kind": "skill",
    "differs": "Their task is in simulation, and nothing measures how full the cupboard is.",
    "link": "https://github.com/stepjam/RLBench"
   },
   "id": "cabinet-pack",
   "clip": [
    {
     "at": 0,
     "say": "Open the empty cabinet."
    },
    {
     "at": 3.0,
     "say": "Put each object in, from the back."
    },
    {
     "at": 10.8,
     "say": "Shut the door. The score is how much it holds, and how many fell."
    }
   ],
   "clip_version": "056ad298"
  },
  {
   "name": "Find an object in a packed cabinet",
   "order": 19,
   "summary": "Several objects stand in the cabinet, and the robot looks for the one that the task names. It scans the object to say that it has the right one, and then drops it into the chute.",
   "skill": "Searching in clutter",
   "family": "search",
   "chain": {
    "id": "cabinet",
    "step": 2
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "release": "none"
   },
   "steps": [
    {
     "do": "Open the door",
     "seen_by": "camera"
    },
    {
     "do": "Take out the named object and scan it",
     "seen_by": "the robot's reader"
    },
    {
     "do": "Drop it into the chute",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/cabinet-kit.webp"
   },
   "match": {
    "benchmark": "Mechanical Search",
    "task": "Find a known object under clutter",
    "kind": "skill",
    "differs": "Their objects lie in a heap in a bin. Ours stand packed in a cabinet, and an NFC scan confirms the find.",
    "link": "https://ai.stanford.edu/mech-search/multistep"
   },
   "id": "cabinet-find",
   "clip": [
    {
     "at": 0,
     "say": "Open the cabinet. One object is red, hidden at the back."
    },
    {
     "at": 3.0,
     "say": "Set aside what stands in the way."
    },
    {
     "at": 6.0,
     "say": "This one slips and falls down the chute. It counts as a mistake."
    },
    {
     "at": 7.9,
     "say": "Take the red object."
    },
    {
     "at": 10.4,
     "say": "Scan it at the reader. Now the robot has said that it has the right one."
    },
    {
     "at": 12.3,
     "say": "Drop it down the chute."
    }
   ],
   "clip_version": "f41f2660"
  },
  {
   "name": "Find an object in a drawer",
   "order": 20,
   "summary": "Two small drawers hold several objects. One hand pulls a drawer open, takes the named object and scans it. The other hand shuts the drawer, and the first drops the object into the chute.",
   "skill": "Searching in clutter",
   "family": "search",
   "arms": 2,
   "levers": {
    "path": "drop",
    "release": "none"
   },
   "steps": [
    {
     "do": "Pull the right drawer open",
     "seen_by": "camera"
    },
    {
     "do": "Take out the named object and scan it",
     "seen_by": "the robot's reader"
    },
    {
     "do": "Shut the drawer",
     "seen_by": "camera"
    },
    {
     "do": "Drop the object into the chute",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/cabinet-kit.webp"
   },
   "match": {
    "benchmark": "Mechanical Search",
    "task": "Find a known object under clutter",
    "kind": "skill",
    "differs": "Their objects lie in a heap in a bin. Ours stand in a drawer, and an NFC scan confirms the find.",
    "link": "https://ai.stanford.edu/mech-search/multistep"
   },
   "id": "drawer-find",
   "clip": [
    {
     "at": 0,
     "say": "Pull the top drawer open."
    },
    {
     "at": 2.2,
     "say": "Take the red object from above."
    },
    {
     "at": 3.6,
     "say": "Scan it at the reader."
    },
    {
     "at": 5.6,
     "say": "The other hand shuts the drawer."
    },
    {
     "at": 7.8,
     "say": "Then the first one drops the object down the chute."
    }
   ],
   "clip_version": "10e2dec9"
  },
  {
   "name": "Unpack a cabinet",
   "order": 21,
   "summary": "The robot takes every object out, scans it and drops it into the chute. An object that goes down the chute without a scan counts as fallen.",
   "skill": "Steps in order",
   "family": "search",
   "chain": {
    "id": "cabinet",
    "step": 3
   },
   "arms": 1,
   "levers": {
    "path": "drop",
    "release": "none"
   },
   "steps": [
    {
     "do": "Open the door",
     "seen_by": "camera"
    },
    {
     "do": "Take out an object and scan it",
     "seen_by": "the robot's reader"
    },
    {
     "do": "Drop it into the chute",
     "seen_by": "gate and tag"
    },
    {
     "do": "Empty the cabinet",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/cabinet-kit.webp"
   },
   "match": {
    "benchmark": "RLBench",
    "task": "Take a cup out of a cabinet",
    "kind": "skill",
    "differs": "Their task is in simulation, and the robot takes out one cup.",
    "link": "https://github.com/stepjam/RLBench"
   },
   "id": "cabinet-unpack",
   "clip": [
    {
     "at": 0,
     "say": "Open the cabinet."
    },
    {
     "at": 3.0,
     "say": "Take each object out."
    },
    {
     "at": 4.35,
     "say": "Scan it at the reader."
    },
    {
     "at": 6.6,
     "say": "Then drop it down the chute."
    },
    {
     "at": 8.1,
     "say": "An object that falls without a scan counts as a mistake."
    }
   ],
   "clip_version": "b4cd799f"
  },
  {
   "name": "Steer through a 3D maze",
   "order": 22,
   "summary": "A slotted roof holds a ball on a stem. The robot leads it up ramps and over bridges to the hole where it falls through.",
   "skill": "Moving along a path",
   "family": "paths",
   "arms": 1,
   "levers": {
    "path": "trapped",
    "cover": "open",
    "release": "none"
   },
   "steps": [
    {
     "do": "Lower the ball into the maze",
     "seen_by": "camera"
    },
    {
     "do": "Lead it up the ramp and over the bridge",
     "seen_by": "camera"
    },
    {
     "do": "Let it fall through the way out",
     "seen_by": "gate and tag"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/img/maze-3d-cad.webp"
   },
   "id": "maze-3d",
   "clip": [
    {
     "at": 0,
     "say": "Lower the ball into the start."
    },
    {
     "at": 1.7,
     "say": "Lead it by its handle, up a ramp and over a bridge."
    },
    {
     "at": 6.4,
     "say": "The deck turns, and the robot carries on."
    },
    {
     "at": 9.9,
     "say": "At the way out, the whole part falls through."
    }
   ],
   "clip_version": "177faeab"
  },
  {
   "name": "Set a dial",
   "order": 23,
   "summary": "The robot turns a dial on a motor to the number it is given. The dial reads its own angle, so it scores itself. Then its motor turns it to a new start, so no two trials begin alike.",
   "skill": "Fine, continuous turning",
   "family": "controls",
   "arms": 1,
   "levers": {},
   "steps": [
    {
     "do": "Read the goal",
     "seen_by": "camera"
    },
    {
     "do": "Turn the dial to it",
     "seen_by": "the dial"
    },
    {
     "do": "Let go on the number",
     "seen_by": "the dial"
    }
   ],
   "status": {
    "level": "cad",
    "proof": "site/clips/set-a-dial.webp"
   },
   "match": {
    "benchmark": "BusyBox",
    "task": "Knob",
    "kind": "skill",
    "differs": "Their board's controls are put back by a person between trials.",
    "link": "https://microsoft.github.io/BusyBox"
   },
   "id": "set-a-dial",
   "clip": [
    {
     "at": 0,
     "say": "The goal: set the dial to 3."
    },
    {
     "at": 3.4,
     "say": "The dial reads its own angle, so it scores itself."
    },
    {
     "at": 4.7,
     "say": "Then its motor turns it to a new start, with no person."
    },
    {
     "at": 6.6,
     "say": "The next goal: set it to 1. The same motor can also push back, like a spring."
    }
   ],
   "clip_version": "df099971"
  }
 ],
 "plates": [
  {
   "name": "Reader quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "The robot holds a part against the upright reader and learns what the experiment lets it know. A round peg can then go through the plain hole beside it.",
   "tasks": [
    "drop-through"
   ],
   "objects": [
    "round-peg"
   ],
   "hardware": [
    "One M5Stack Unit NFC with its Grove cable",
    "Two M3 × 8 screws and four M3 × 8 flat-head screws"
   ],
   "print": "PETG, post up, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "extra_files": [
    "cap.step",
    "cap_print.stl",
    "lid.step",
    "lid_print.stl"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "reader-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "cap.step",
    "cap_print.stl",
    "lid.step",
    "lid_print.stl"
   ],
   "clip": [
    {
     "at": 0,
     "say": "Hold the part against the reader."
    },
    {
     "at": 1.5,
     "say": "Turn it until a tag faces the reader."
    },
    {
     "at": 2.4,
     "say": "The robot learns what the experiment lets it know."
    },
    {
     "at": 3.9,
     "say": "Then the part goes through the plain hole."
    }
   ],
   "clip_version": "c37e7e09"
  },
  {
   "name": "Shapes quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "This is the easy version of the FMB quadrant, with the same three shapes. The hexagon hole is 10 mm deep, and the other two are 24 mm deep.",
   "tasks": [
    "drop-through"
   ],
   "objects": [
    "round-peg",
    "hexagon-peg",
    "rectangle-peg"
   ],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "status": {
    "level": "simulated",
    "proof": "check.json"
   },
   "id": "shapes-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "FMB quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "The three holes are 50 mm deep. They copy the small round, hexagon and rectangle from the Functional Manipulation Benchmark (FMB). The hexagon hole is 1 mm smaller than FMB's, so the round peg stays out of it.",
   "tasks": [
    "fmb-insertion"
   ],
   "objects": [
    "round-peg",
    "hexagon-peg",
    "rectangle-peg"
   ],
   "print": "PETG, underside down, no supports",
   "license": "CC-BY-4.0",
   "status": {
    "level": "simulated",
    "proof": "check.json"
   },
   "id": "fmb-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Screw quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "One screw fits all three threaded holes, from loose to snug. It drops through after 1½ turns.",
   "tasks": [
    "screw-through"
   ],
   "objects": [
    "headless-screw"
   ],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "screw-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Driver quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A short screw drops into a raised ring, where fingers can't hold it. The robot takes the driver from its socket, turns the screw through and puts the driver back.",
   "tasks": [
    "driver"
   ],
   "objects": [
    "short-screw"
   ],
   "hardware": [
    "One ContactBench screwdriver with a 5 mm square tip, made from ContactBench's own files"
   ],
   "print": "PETG, rings up, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "driver-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Sprung-lid quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "One lid covers three holes. One arm holds it open while the other puts the part in, and a spring shuts it.",
   "tasks": [
    "sprung-lid"
   ],
   "objects": [
    "round-peg",
    "hexagon-peg",
    "rectangle-peg"
   ],
   "hardware": [
    "12 mm rod, 224 mm long",
    "4 mm steel pin, 136 mm long",
    "Two small torsion springs"
   ],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "extra_files": [
    "lid.step",
    "lid_print.stl"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "lid-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "lid.step",
    "lid_print.stl"
   ]
  },
  {
   "name": "Drawer quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A drawer covers the hole. The drawer's own hole lines up only in the last 3 mm of the pull. Add a spring to make it shut by itself. Take the roof off to put the part in first.",
   "tasks": [
    "drawer",
    "drawer-hold"
   ],
   "objects": [
    "round-peg"
   ],
   "hardware": [
    "Two 4 mm steel pins",
    "For the sprung drawer: one Lee Spring LEM045B 13 M and two M3 × 16 button-head screws"
   ],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "extra_files": [
    "drawer.step",
    "drawer_print.stl",
    "roof.step",
    "roof_print.stl"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "drawer-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "drawer.step",
    "drawer_print.stl",
    "roof.step",
    "roof_print.stl"
   ]
  },
  {
   "name": "Maze quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A short pin stands in each hole, and the maze is cut into the part. One plate takes mazes of any complexity.",
   "tasks": [
    "maze"
   ],
   "objects": [
    "maze-stairs-2",
    "maze-forks-3"
   ],
   "hardware": [
    "Three 3 × 20 mm steel dowel pins"
   ],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "extra_files": [
    "pin.step"
   ],
   "status": {
    "level": "simulated",
    "proof": "check.json"
   },
   "id": "maze-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "pin.step"
   ]
  },
  {
   "name": "Knob quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A quarter turn of the knob slides a shutter out from under the part. A spring shuts it again when the robot lets go. It needs no motor.",
   "tasks": [
    "knob-release",
    "knob-hold"
   ],
   "objects": [
    "round-peg"
   ],
   "hardware": [
    "One Lee Spring LEM045B 13 M",
    "Four M3 × 10 and three M3 × 16 screws"
   ],
   "way_in": "The part drops into the ring from above and waits on the shutter.",
   "print": "PETG",
   "license": "CC-BY-4.0",
   "extra_files": [
    "lid.step",
    "lid_print.stl",
    "shutter.step",
    "shutter_print.stl",
    "crank.step",
    "crank_print.stl",
    "knob.step",
    "knob_print.stl"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "knob-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "lid.step",
    "lid_print.stl",
    "shutter.step",
    "shutter_print.stl",
    "crank.step",
    "crank_print.stl",
    "knob.step",
    "knob_print.stl"
   ]
  },
  {
   "name": "Assembly quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "The robot pushes a finished piece along a track to the hole. A loose or half-screwed part sits too low, so a solid step stops it.",
   "tasks": [
    "assemble"
   ],
   "objects": [
    "headless-screw",
    "tapped-block"
   ],
   "hardware": [
    "Two 4 mm steel pins"
   ],
   "way_in": "The sliding frame carries the part in from the side.",
   "print": "PETG, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "extra_files": [
    "frame.step",
    "frame_print.stl"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "assembly-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "frame.step",
    "frame_print.stl"
   ]
  },
  {
   "name": "Take-apart quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A round hole takes the screw and a slot takes the block. A finished piece fits neither. A square pocket holds the block for a robot with one arm.",
   "tasks": [
    "take-apart"
   ],
   "objects": [
    "headless-screw",
    "tapped-block"
   ],
   "hardware": [],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "take-apart-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Trapped maze, one shape",
   "kind": "deck",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "The round peg has an 18-step way through, with 7 places to go wrong and 2 quarter turns of the table.",
   "replaces": "raised middle",
   "tasks": [
    "trapped-maze"
   ],
   "objects": [
    "grooved-round-peg"
   ],
   "hardware": [
    "47 M3 × 16 cap screws, from below",
    "It uses the raised middle's own four M4 screws"
   ],
   "print": "PETG, the floor in four pieces and the top in 9, top pieces face down",
   "license": "CC-BY-4.0",
   "extra_files": [
    "print_pieces.zip"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "trapped-maze-deck",
   "files": [
    "plate.step",
    "plate.svg",
    "print_pieces.zip"
   ]
  },
  {
   "name": "Trapped maze, three shapes",
   "kind": "deck",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "Each shape has its own way in, its own way out and its own path. The paths cross twice.",
   "replaces": "raised middle",
   "tasks": [
    "trapped-maze-shapes"
   ],
   "objects": [
    "grooved-round-peg",
    "grooved-hexagon-peg",
    "grooved-rectangle-peg"
   ],
   "hardware": [
    "44 M3 × 16 cap screws, from below",
    "It uses the raised middle's own four M4 screws"
   ],
   "print": "PETG, the floor in four pieces and the top in 9, top pieces face down",
   "license": "CC-BY-4.0",
   "extra_files": [
    "print_pieces.zip"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "trapped-maze-shapes-deck",
   "files": [
    "plate.step",
    "plate.svg",
    "print_pieces.zip"
   ]
  },
  {
   "name": "3D maze",
   "kind": "deck",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "Covered lanes with ramps and bridges fill the deck. The robot leads a ball on a stem about 1 m through them, with two bridges and three quarter turns of the table, and the ball falls out over the chute.",
   "replaces": "raised middle",
   "tasks": [
    "maze-3d"
   ],
   "objects": [
    "maze-3d-ball"
   ],
   "hardware": [
    "Four M4 × 8 screws from below, in place of the raised middle's M4 × 10",
    "M4 heat-set inserts no longer than 5.5 mm"
   ],
   "print": "PETG, each quarter as it stands. Only the step for the hub needs supports, because the lanes' roofs lean 45°.",
   "license": "CC-BY-4.0",
   "extra_files": [
    "print_pieces.zip"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "maze-3d-deck",
   "files": [
    "plate.step",
    "plate.svg",
    "print_pieces.zip"
   ]
  },
  {
   "name": "Pegboard quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A plate of 4 mm holes on goBILDA's 8 mm grid takes M5Stack's knobs, keys, switches and sliders anywhere. The first example is a dial on a motor, which reads its own angle and turns itself to a new start.",
   "tasks": [
    "set-a-dial"
   ],
   "objects": [],
   "hardware": [
    "One M5Stack RollerCAN, with a short lead from its power socket to a plain XT30 plug",
    "Two M4 × 12 flat-head screws and two M4 nuts",
    "Four M3 × 8 screws for the scale ring",
    "Two M3 × 8 flat-head screws for the dial"
   ],
   "print": "PETG. The plate prints flat with supports under the hub's step, the sleeve upside down and the dial face down. Push an M4 nut into each pocket under a holder.",
   "license": "CC-BY-4.0",
   "extra_files": [
    "sleeve.step",
    "sleeve_print.stl",
    "scale.step",
    "scale_print.stl",
    "dial.step",
    "dial_print.stl"
   ],
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "pegboard-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg",
    "sleeve.step",
    "sleeve_print.stl",
    "scale.step",
    "scale_print.stl",
    "dial.step",
    "dial_print.stl"
   ]
  },
  {
   "name": "Bench quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It holds the tapped block still, so a robot with one arm can drive the screw.",
   "passive": "The robot works on the block and puts everything back.",
   "tasks": [],
   "objects": [
    "tapped-block",
    "headless-screw"
   ],
   "print": "PETG, underside down, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "bench-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Bin quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It is a wide tray with walls 20 mm high. The robot puts parts there that don't belong in the run.",
   "passive": "The robot puts parts in it and takes them out again.",
   "tasks": [],
   "objects": [],
   "print": "PETG, underside down, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "bin-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Kit quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It has a nest for each peg and one for the long screw. The nests are 6 mm deep.",
   "passive": "The robot takes a part from its nest and puts it back.",
   "tasks": [],
   "objects": [
    "round-peg",
    "hexagon-peg",
    "rectangle-peg",
    "headless-screw"
   ],
   "print": "PETG, underside down, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "kit-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  },
  {
   "name": "Tool holder quadrant",
   "kind": "quadrant",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "Two sockets hold drivers upright, 60 mm apart. The robot fetches one, uses it and puts it back.",
   "passive": "The robot takes a tool from it and puts it back.",
   "tasks": [],
   "objects": [],
   "hardware": [
    "Two ContactBench screwdrivers with a 5 mm square tip, made from ContactBench's own files"
   ],
   "print": "PETG, underside down, with supports under the step near the middle",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "tool-holder-quadrant",
   "files": [
    "plate.step",
    "plate_print.stl",
    "plate.svg"
   ]
  }
 ],
 "inserts": [
  {
   "name": "Blank insert",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It covers a cut-out and sits level with the tabletop. Start your own design from it.",
   "objects": [],
   "tools": [],
   "print": "PETG, flat",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "blank-insert",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg"
   ]
  },
  {
   "name": "Bench",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It holds the tapped block still, so a robot with one arm can drive the screw.",
   "objects": [
    "tapped-block",
    "headless-screw"
   ],
   "tools": [],
   "print": "PETG, flat",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "bench-insert",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg"
   ]
  },
  {
   "name": "Bin",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It is a tray 40 mm deep. The robot puts parts there that don't belong in the run.",
   "objects": [],
   "tools": [],
   "lifts_by": "Pinch one of its walls and lift.",
   "print": "PETG, upright, with supports under the rim",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "bin",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg"
   ]
  },
  {
   "name": "Control panel",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It has three lit buttons, a slider and a knob. MÖBIUS reads every press, slide and turn.",
   "objects": [],
   "tools": [],
   "hardware": [
    "Three 24 mm arcade buttons, Adafruit 3429",
    "One 75 mm slide potentiometer, Adafruit 4219",
    "One 10 kΩ potentiometer, Adafruit 562"
   ],
   "extra_files": [
    "knob.step",
    "knob_print.stl",
    "strap.step",
    "strap_print.stl"
   ],
   "print": "PETG, flat, with its top face on the bed",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "control-panel",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg",
    "knob.step",
    "knob_print.stl",
    "strap.step",
    "strap_print.stl"
   ]
  },
  {
   "name": "Kit tray",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It has a nest for each peg and one for the screw. Each peg fits only its own nest.",
   "objects": [
    "round-peg",
    "hexagon-peg",
    "rectangle-peg",
    "headless-screw"
   ],
   "tools": [],
   "print": "PETG, flat",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "kit-tray",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg"
   ]
  },
  {
   "name": "PRISM mount",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It clamps a PRISM to the tabletop. PRISM is an open motor that can feel like a valve, a door handle or a knob.",
   "objects": [],
   "tools": [],
   "hardware": [
    "One PRISM",
    "Four M4 × 45 cap screws, washers and wing nuts",
    "Two printed clamp bars"
   ],
   "extra_files": [
    "bar.step",
    "bar_print.stl"
   ],
   "print": "PETG, flat",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "prism-mount",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg",
    "bar.step",
    "bar_print.stl"
   ]
  },
  {
   "name": "Reader",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "The robot holds a part against it and learns what the experiment lets it know. Two parts can look the same and still belong in different places.",
   "objects": [
    "round-peg",
    "hexagon-peg",
    "rectangle-peg",
    "headless-screw",
    "short-screw",
    "tapped-block"
   ],
   "tools": [],
   "hardware": [
    "One M5Stack Unit NFC with its Grove cable",
    "Two M3 × 8 screws"
   ],
   "extra_files": [
    "cap.step",
    "cap_print.stl"
   ],
   "print": "PETG",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "reader-insert",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg",
    "cap.step",
    "cap_print.stl"
   ]
  },
  {
   "name": "SwapBot dock",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "A parked SwapBot tool lies in its cradle with the magnet ring facing up. The robot comes down onto the ring and lifts the tool out.",
   "objects": [],
   "tools": [],
   "hardware": [
    "SwapBot's own tool holder and ring, from their project"
   ],
   "print": "PETG, flat, no supports",
   "license": "CC-BY-NC-SA-4.0",
   "based_on": {
    "name": "SwapBot In The Wild",
    "link": "https://personalrobotics.github.io/SwapBot-Wild/"
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "swapbot-dock",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg"
   ]
  },
  {
   "name": "Tool holder",
   "standard": 1,
   "by": "The MÖBIUS Authors",
   "summary": "It holds two drivers upright. The robot fetches one, uses it and puts it back.",
   "objects": [],
   "tools": [
    "driver"
   ],
   "print": "PETG, flat",
   "license": "CC-BY-4.0",
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "tool-holder",
   "files": [
    "insert.step",
    "insert_print.stl",
    "insert.svg"
   ]
  }
 ],
 "objects": [
  {
   "name": "Grooved hexagon peg",
   "by": "The MÖBIUS Authors",
   "summary": "It is the plain hexagon peg, 29.4 mm across its flats, with a groove 6.4 mm high round its middle. The maze holds it by the groove.",
   "print": "PETG, standing up, with support in the groove",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "grooved-hexagon-peg",
   "size": [
    60.0,
    33.9,
    29.4
   ],
   "grams": 52,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg"
   ]
  },
  {
   "name": "Grooved rectangle peg",
   "by": "The MÖBIUS Authors",
   "summary": "It is the plain rectangle peg, 32.4 × 20.9 mm, with a groove 6.4 mm high round its middle. The maze holds it by the groove.",
   "print": "PETG, standing up, with support in the groove",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "grooved-rectangle-peg",
   "size": [
    60.0,
    32.4,
    20.9
   ],
   "grams": 47,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg"
   ]
  },
  {
   "name": "Grooved round peg",
   "by": "The MÖBIUS Authors",
   "summary": "It is the plain round peg, 32.4 mm across, with a groove 6.4 mm high round its middle. The maze holds it by the groove.",
   "print": "PETG, standing up, with support in the groove",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "grooved-round-peg",
   "size": [
    60.0,
    32.4,
    32.4
   ],
   "grams": 57,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg"
   ]
  },
  {
   "name": "Headless screw",
   "by": "The MÖBIUS Authors",
   "summary": "This is a 24 mm shaft with a short 30 mm thread in the middle. It works either way up.",
   "print": "PETG, standing up, with a brim",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "headless-screw",
   "size": [
    60.0,
    30.0,
    30.0
   ],
   "grams": 36,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Hexagon peg",
   "by": "The MÖBIUS Authors",
   "summary": "It measures 29.4 mm across its flats, like FMB's small hexagon peg.",
   "print": "PETG, standing up",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "hexagon-peg",
   "size": [
    60.0,
    33.9,
    29.4
   ],
   "grams": 57,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Ball on a stem",
   "by": "The MÖBIUS Authors",
   "summary": "A 16 mm ball on a 6 mm stem, with a 15 mm handle on top, 60 mm long in all. The 3D maze's slotted roofs hold it by the ball, and the robot leads it by the handle.",
   "print": "PETG, lying down, with supports",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 0,
    "capsule": 3
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "maze-3d-ball",
   "size": [
    60.0,
    16.0,
    16.0
   ],
   "grams": 7,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg"
   ]
  },
  {
   "name": "Maze part, forks",
   "by": "The MÖBIUS Authors",
   "summary": "This maze takes 9 moves, with 4 turns and 1 lift. It has 5 dead ends. Run tools/maze_part.py --level forks --seed 3 to make it again.",
   "print": "PETG, standing up with the handle on top",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "show_side": 225,
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "maze-forks-3",
   "size": [
    60.0,
    32.4,
    32.4
   ],
   "grams": 52,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Maze part, stairs",
   "by": "The MÖBIUS Authors",
   "summary": "This maze takes 7 moves, with 3 turns and no dead ends. Run tools/maze_part.py --level stairs --seed 2 to make it again.",
   "print": "PETG, standing up with the handle on top",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "show_side": 0,
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "maze-stairs-2",
   "size": [
    60.0,
    32.4,
    32.4
   ],
   "grams": 55,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Rectangle peg",
   "by": "The MÖBIUS Authors",
   "summary": "It measures 32.4 × 20.9 mm, like FMB's small rectangle peg.",
   "print": "PETG, standing up",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "rectangle-peg",
   "size": [
    60.0,
    32.4,
    20.9
   ],
   "grams": 52,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Round peg",
   "by": "The MÖBIUS Authors",
   "summary": "It is 32.4 mm across, like FMB's small round peg.",
   "print": "PETG, standing up",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 0
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "round-peg",
   "size": [
    60.0,
    32.4,
    32.4
   ],
   "grams": 63,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Short screw",
   "by": "The MÖBIUS Authors",
   "summary": "This screw is too short for fingers once it sits in its ring. It has a 5.5 mm square socket in both ends, so it works either way up.",
   "print": "PETG, standing up",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 2
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "short-screw",
   "size": [
    30.0,
    30.0,
    30.0
   ],
   "grams": 18,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  },
  {
   "name": "Tapped block",
   "by": "The MÖBIUS Authors",
   "summary": "This block has a thread for the headless screw. A thin lip stops the screw after about one turn.",
   "print": "PETG, lip down",
   "license": "CC-BY-4.0",
   "tags": {
    "flat": 2,
    "capsule": 1
   },
   "status": {
    "level": "cad",
    "proof": "check.json"
   },
   "id": "tapped-block",
   "size": [
    40.0,
    40.0,
    15.0
   ],
   "grams": 18,
   "files": [
    "object.step",
    "object_print.stl",
    "object.svg",
    "tags.webp"
   ]
  }
 ],
 "tools": [
  {
   "name": "Screwdriver",
   "by": "ContactBench",
   "summary": "It has a 5 mm square tip that fits the short screw's socket. Using ContactBench's own driver makes scores easier to compare.",
   "size": [
    125,
    12,
    12
   ],
   "kept_in": [
    "driver-quadrant",
    "tool-holder-quadrant",
    "tool-holder"
   ],
   "used_in": [
    "driver"
   ],
   "link": "https://jingyi-xiang.github.io/contactbench",
   "licence_note": "See ContactBench's page",
   "get": "Make it from ContactBench's own files. We drew this picture from the sizes that they publish.",
   "id": "driver",
   "files": [
    "tool.svg"
   ]
  }
 ],
 "boards": [
  {
   "id": "drop",
   "code": "MB-YV3Q8",
   "name": "Drop",
   "summary": "Put each peg through its own hole. The holes are shallow.",
   "trials": 400,
   "time_limit_s": 60,
   "turning": "the first quadrant stays in front",
   "tabletop": false,
   "quadrants": [
    "Shapes quadrant"
   ],
   "objects": [
    {
     "name": "Round peg",
     "count": 2
    },
    {
     "name": "Hexagon peg",
     "count": 2
    },
    {
     "name": "Rectangle peg",
     "count": 2
    }
   ],
   "belt": {
    "pick_mm_s": 0,
    "rest_mm_s": 50
   },
   "may_use": [
    "task"
   ]
  },
  {
   "id": "peg",
   "code": "MB-A17W0",
   "name": "Peg",
   "summary": "Put each peg through its own hole. The holes are 50 mm deep.",
   "trials": 400,
   "time_limit_s": 60,
   "turning": "the first quadrant stays in front",
   "tabletop": false,
   "quadrants": [
    "FMB quadrant"
   ],
   "objects": [
    {
     "name": "Round peg",
     "count": 2
    },
    {
     "name": "Hexagon peg",
     "count": 2
    },
    {
     "name": "Rectangle peg",
     "count": 2
    }
   ],
   "belt": {
    "pick_mm_s": 0,
    "rest_mm_s": 50
   },
   "may_use": [
    "task"
   ]
  },
  {
   "id": "screw",
   "code": "MB-CCHFF",
   "name": "Screw",
   "summary": "Turn a headless screw all the way through a threaded hole.",
   "trials": 400,
   "time_limit_s": 60,
   "turning": "the first quadrant stays in front",
   "tabletop": false,
   "quadrants": [
    "Screw quadrant"
   ],
   "objects": [
    {
     "name": "Headless screw",
     "count": 4
    }
   ],
   "belt": {
    "pick_mm_s": 0,
    "rest_mm_s": 50
   },
   "may_use": [
    "task"
   ]
  }
 ],
 "setups": [
  {
   "id": "two-yam-arms",
   "name": "Two YAM arms on the Peg test",
   "test": "MB-A17W0",
   "missing": 14
  }
 ],
 "scores": [],
 "parts": [
  {
   "name": "Belts",
   "parts": [
    {
     "qty": 4,
     "name": "Desktop belt conveyor",
     "detail": "4 in wide belt with variable speed",
     "link": "https://www.amazon.com/Moonshan-Step-Less-Adjustment-Packaging-Production/dp/B0D945H8TG"
    },
    {
     "qty": 4,
     "name": "Motor controller",
     "detail": "ServoCity 1x5A, 6 to 24 V",
     "link": "https://www.servocity.com/1x5a-motor-controller-6-24v-input-9a-burst/"
    },
    {
     "qty": 4,
     "name": "Belt sensor",
     "detail": "M5Stack Unit OP180. It counts the slots of a small wheel under each belt.",
     "link": "https://docs.m5stack.com/en/unit/Unit_OP180"
    }
   ]
  },
  {
   "name": "Frame",
   "parts": [
    {
     "qty": 2,
     "name": "goBILDA U-channel, 384 mm",
     "detail": "1120 Series, 15 hole",
     "link": "https://www.servocity.com/1120-series-u-channel-15-hole-384mm-length/"
    },
    {
     "qty": 4,
     "name": "goBILDA U-channel, 288 mm",
     "detail": "1120 Series, 11 hole",
     "link": "https://www.servocity.com/1120-series-u-channel-11-hole-288mm-length/"
    },
    {
     "qty": 8,
     "name": "goBILDA quad block",
     "detail": "1201 Series, 43-2",
     "link": "https://www.servocity.com/1201-series-quad-block-pattern-mount-43-2/"
    }
   ]
  },
  {
   "name": "Table",
   "parts": [
    {
     "qty": 1,
     "name": "Plywood sheet",
     "detail": "18 mm, 4 × 8 ft. It makes the notched shelf, the wall between the legs and the optional tabletop."
    },
    {
     "qty": 4,
     "name": "Steel loop leg",
     "detail": "28 in high and 24 in wide, such as VEVOR's",
     "link": "https://vevor.com/metal-table-leg-c_10545/vevor-28-inch-adjustable-furniture-legs-square-reinforced-steel-office-table-legs-set-of-2-for-diy-max-load-1000-lbs-heavy-duty-desk-legs-quick-instalation-rich-accessories-legs-black-p_010863491290"
    },
    {
     "qty": 4,
     "name": "Step-down caster",
     "detail": "A foot on each lever lifts the table to roll.",
     "link": "https://rockler.com/rockler-workbench-caster-kit-4-pack"
    },
    {
     "qty": 4,
     "name": "goBILDA U-channel, 264 mm",
     "detail": "1120 Series, 10 hole. These are the uprights that a robot's wing bolts to.",
     "link": "https://www.servocity.com/1120-series-u-channel-10-hole-264mm-length/"
    },
    {
     "qty": 8,
     "name": "goBILDA quad block",
     "detail": "1201 Series, 43-2, for the uprights",
     "link": "https://www.servocity.com/1201-series-quad-block-pattern-mount-43-2/"
    },
    {
     "qty": 8,
     "name": "goBILDA steel bracket",
     "detail": "1142 Series. Two hold each upright to the shelf.",
     "link": "https://www.servocity.com/1142-series-steel-angle-pattern-bracket-1-1-/"
    },
    {
     "qty": 8,
     "name": "M8 threaded insert for wood",
     "detail": "With an M8 × 16 bolt and a 25 mm washer for each bracket"
    },
    {
     "qty": 16,
     "name": "M10 nutsert",
     "detail": "For a 14 mm hole"
    },
    {
     "qty": 6,
     "name": "M8 × 140 bolt",
     "detail": "They clamp the wall between the legs."
    }
   ]
  },
  {
   "name": "Turntable",
   "parts": [
    {
     "qty": 1,
     "name": "goBILDA gear-driven turret",
     "detail": "2.75:1, 105 mm bore",
     "link": "https://www.servocity.com/gear-driven-turret-2-75-1-ratio-105mm-id/"
    },
    {
     "qty": 1,
     "name": "goBILDA 5-turn servo",
     "detail": "2000-0025-0502. It turns the deck.",
     "link": "https://www.servocity.com/2000-series-5-turn-dual-mode-servo-25-2-torque/"
    },
    {
     "qty": 1,
     "name": "goBILDA compact ServoBlock",
     "detail": "It holds the servo.",
     "link": "https://www.servocity.com/compact-servoblock-27mm-width-for-standard-size-h25t-spline-servo-hub-shaft/"
    },
    {
     "qty": 4,
     "name": "goRAIL post, 216 mm",
     "detail": "1109-0024-0216",
     "link": "https://www.servocity.com/gobilda-gorail/#gorail"
    },
    {
     "qty": 1,
     "name": "FEETECH FS90 servo",
     "detail": "It unlocks the deck.",
     "link": "https://www.pololu.com/product/2818"
    },
    {
     "qty": 4,
     "name": "M5 × 10 thumbscrew",
     "detail": "One for each quadrant"
    }
   ]
  },
  {
   "name": "Sensors",
   "parts": [
    {
     "qty": 1,
     "name": "Arducam B0495 USB camera",
     "detail": "Colour, with a global shutter. It films every run from above.",
     "link": "https://www.arducam.com/arducam-2-3mp-ar0234-color-global-shutter-usb-3-0-camera-module-with-enclosure.html"
    },
    {
     "qty": 1,
     "name": "goRAIL camera post, 912 mm",
     "detail": "It stands still while the deck turns.",
     "link": "https://www.servocity.com/gobilda-gorail/#gorail"
    },
    {
     "qty": 1,
     "name": "USB 3 cable, right-angle USB-C to USB-A, 2 m",
     "detail": "It runs from the camera down the post to the Raspberry Pi."
    },
    {
     "qty": 10,
     "name": "Light beam",
     "detail": "Adafruit 2167. One after each belt, four in the front chute and one in each side chute.",
     "link": "https://www.adafruit.com/product/2167"
    },
    {
     "qty": 3,
     "name": "M5Stack Unit NFC",
     "detail": "It reads each object's tag.",
     "link": "https://www.digikey.com/en/products/detail/m5stack-technology-co-ltd/U216/29427558"
    },
    {
     "qty": 50,
     "name": "Flat NFC tag, 12 × 19 mm",
     "detail": "NTAG213. Every object takes two.",
     "link": "https://shopnfc.com/en/nfc-stickers/32-12mm-micro-ntag213-stickers.html"
    },
    {
     "qty": 10,
     "name": "Glass capsule NFC tag, 2 × 12 mm",
     "detail": "NTAG216. The tapped block takes one, and the short screw takes two."
    },
    {
     "qty": 1,
     "name": "Lever switch",
     "detail": "Pololu 1402. It shows that the deck is locked.",
     "link": "https://www.pololu.com/product/1402"
    }
   ]
  },
  {
   "name": "Control",
   "parts": [
    {
     "qty": 1,
     "name": "M5Stack StamPLC",
     "detail": "The controller. It runs the belts, the turntable and the sensors.",
     "link": "https://www.digikey.com/en/products/detail/m5stack-technology-co-ltd/K141/26459381"
    },
    {
     "qty": 1,
     "name": "M5Stack Unit 8Servos2-I2C",
     "detail": "It drives the belts' controllers and the servos.",
     "link": "https://docs.m5stack.com/en/unit/Unit_8Servos2-I2C"
    },
    {
     "qty": 1,
     "name": "M5Stack Unit PaHub v2.1",
     "detail": "One port for each tag reader",
     "link": "https://docs.m5stack.com/en/unit/Unit_PaHub_v2.1"
    },
    {
     "qty": 1,
     "name": "M5Stack Unit PbHub v1.1",
     "detail": "It connects the belt sensors and the status light.",
     "link": "https://docs.m5stack.com/en/unit/Unit_PbHub_v1.1"
    },
    {
     "qty": 13,
     "name": "Grove cable",
     "detail": "M5Stack. Two of 0.2 m, three of 0.5 m, one of 1 m and seven of 2 m. Two of them are cut.",
     "link": "https://www.digikey.com/en/products/detail/m5stack-technology-co-ltd/A034-E/16370064"
    },
    {
     "qty": 1,
     "name": "Status light",
     "detail": "M5Stack Unit NeoHEX. It shows ready, moving and fault.",
     "link": "https://www.digikey.com/en/products/detail/m5stack-technology-co-ltd/A045-B/16679754"
    },
    {
     "qty": 1,
     "name": "Raspberry Pi 5",
     "detail": "It runs the experiment and keeps the video.",
     "link": "https://www.raspberrypi.com/products/raspberry-pi-5/"
    },
    {
     "qty": 1,
     "name": "7-inch touch screen",
     "detail": "Raspberry Pi Touch Display 2",
     "link": "https://www.raspberrypi.com/products/touch-display-2/"
    },
    {
     "qty": 1,
     "name": "Emergency stop button",
     "detail": "Latching, 22 mm hole, one closed and one open contact. It works with a 24 V relay.",
     "link": "https://a.co/d/06LlECZF"
    },
    {
     "qty": 5,
     "name": "WAGO connector, ten levers",
     "detail": "221-420, with a 221-549 carrier for each. They share out the power and the grounds.",
     "link": "https://www.wago.com/us/wire-splicing-connectors/mounting-carrier-with-strain-relief/p/221-549"
    },
    {
     "qty": 1,
     "name": "DIN rail, 35 mm wide",
     "detail": "240 mm long"
    },
    {
     "qty": 1,
     "name": "Raspberry Pi power supply",
     "detail": "27 W, USB-C",
     "link": "https://www.raspberrypi.com/products/27w-power-supply/"
    },
    {
     "qty": 1,
     "name": "24 V power supply",
     "detail": "Sealed desktop supply of about 150 W"
    }
   ]
  },
  {
   "name": "Printed and cut",
   "parts": [
    {
     "qty": 8,
     "name": "Conveyor stand",
     "detail": "PETG. Each conveyor takes one low stand and one high stand."
    },
    {
     "qty": 4,
     "name": "Corner foot and scoop",
     "detail": "PETG, for a 256 mm print bed"
    },
    {
     "qty": 4,
     "name": "Belt sensor bracket and wheel",
     "detail": "PETG"
    },
    {
     "qty": 1,
     "name": "Covered chute",
     "detail": "PETG, in four pieces"
    },
    {
     "qty": 2,
     "name": "Side chute",
     "detail": "PETG, in five pieces each"
    },
    {
     "qty": 4,
     "name": "Task quadrant",
     "detail": "PETG, for a 256 mm print bed"
    },
    {
     "qty": 1,
     "name": "Clear fence",
     "detail": "6 mm cast acrylic, for a 400 × 300 mm laser bed"
    },
    {
     "qty": 1,
     "name": "Clear inner wall",
     "detail": "3 mm cast acrylic, in four pieces"
    },
    {
     "qty": 1,
     "name": "Control box",
     "detail": "Six 6 mm panels on ten printed parts"
    }
   ]
  }
 ],
 "published": {
  "levels": [
   {
    "id": "as-is",
    "name": "As it is",
    "summary": "The standard machine runs it. Its fixture bolts to the turntable, and it can reach past the edge."
   },
   {
    "id": "small",
    "name": "Small change",
    "summary": "It needs an option that bolts on."
   },
   {
    "id": "flat-top",
    "name": "Flat top",
    "summary": "It needs a table. The flat top covers the belts, and any robot can work on it."
   },
   {
    "id": "stand-in",
    "name": "Stand-in object",
    "summary": "The real thing doesn't fit or could do damage, such as a washing machine or water, so something else takes its place."
   },
   {
    "id": "rework",
    "name": "Major work",
    "summary": "It needs a kind of hardware that we don't have."
   },
   {
    "id": "open",
    "name": "Not settled",
    "summary": "One test or one measurement decides where it belongs."
   }
  ],
  "changes": [
   {
    "id": "wide-chutes",
    "name": "A wider front chute",
    "level": "small",
    "summary": "It passes parts up to 75 × 75 × 66 mm, and it comes with the standard machine.",
    "state": "In CAD"
   },
   {
    "id": "roll-tray",
    "name": "A hold for round parts",
    "level": "small",
    "summary": "A tray, a collar or low ridges on the belt. It keeps round parts from rolling on the slope.",
    "state": "To test on the loop"
   },
   {
    "id": "flat-top",
    "name": "The flat top",
    "level": "flat-top",
    "summary": "A flat top covers the belts, and a hatch lets the robot lift a part up from below. A policy trained somewhere else may also want that place's look, such as the white walls and arm places of I2RT's YAM cell, or DROID's cameras.",
    "state": "In CAD"
   },
   {
    "id": "stand-in",
    "name": "Something in its place",
    "level": "stand-in",
    "summary": "A small model of an appliance, or dry beads in place of water.",
    "state": "An idea"
   }
  ],
  "resets": [
   {
    "id": "digital",
    "name": "Digital",
    "summary": "The machine clears a button or a counter and sets a new goal. Nothing moves."
   },
   {
    "id": "driven",
    "name": "Driven",
    "summary": "A motor or a spring moves the task back, such as a dial or a drawer."
   },
   {
    "id": "recycled",
    "name": "Recycled",
    "summary": "The part falls through the task and rides the belts back to the robot."
   },
   {
    "id": "self",
    "name": "Self",
    "summary": "Your robot runs a script between trials and puts the scene back. It costs no hardware, and it spends your robot's time."
   },
   {
    "id": "confederate",
    "name": "Confederate",
    "summary": "A second robot, or a person, puts the scene back. It can work during your robot's next trial, and it costs another robot or somebody's time."
   }
  ],
  "limits": [
   {
    "what": "On the turntable",
    "size": "A fixture fits when every corner stays within 310 mm of the middle, such as 430 × 210 mm in front of the mast. The plate is only the mount, and it can be any share of the 390 mm circle.",
    "source": "Our CAD, with the flat top and without it."
   },
   {
    "what": "On the flat top",
    "size": "1290 × 595 mm in front of the mast, and 406 mm more behind it when no wall stands there",
    "source": "Our CAD."
   },
   {
    "what": "Through the chute",
    "size": "75 × 75 × 66 mm",
    "source": "Our CAD."
   },
   {
    "what": "Liquids",
    "size": "None",
    "source": "Belts, motors and wiring lie under the table"
   }
  ],
  "grades": [
   {
    "id": "A+",
    "name": "It goes further",
    "summary": "A whole card earns an A, and MÖBIUS has tasks of its own that take the same skill further."
   },
   {
    "id": "A",
    "name": "It resets itself",
    "summary": "MÖBIUS puts the scene back by itself, so it can run all night."
   },
   {
    "id": "B",
    "name": "MÖBIUS helps",
    "summary": "The turntable holds its fixture and brings the next one. A robot or a person still puts the parts back."
   },
   {
    "id": "C",
    "name": "Any table would do",
    "summary": "It runs on MÖBIUS, and it would run as well on any flat table."
   },
   {
    "id": "D",
    "name": "Hard to repeat",
    "summary": "Two trials never start alike, as with cloth, cables or a heap."
   },
   {
    "id": "F",
    "name": "Not suited",
    "summary": "Liquids, loose food, or something that each trial uses up."
   }
  ],
  "lifts": {
   "belts": "the floor under the parts opens, so they ride the belts back",
   "eject": "a motor in the fixture pushes the part back out",
   "belts-small": "the floor under the parts opens, and each part fits the chute",
   "motor": "a motor in the fixture moves it back",
   "swap": "a second robot resets a copy of the scene behind the turntable",
   "beads": "dry beads take the water's place"
  },
  "cards": [
   {
    "name": "NIST Assembly Task Board 1",
    "kind": "Small-parts assembly, on a real board",
    "by": [],
    "link": "https://www.nist.gov/el/intelligent-systems-division-73500/robotic-grasping-and-manipulation-assembly/assembly",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 15,
    "graded": "2026-12-15",
    "how": "measured",
    "counted": "The 20 parts on NIST's score sheet",
    "basis": "We measured NIST's own 3D models. The board is 384 mm square, so it sits on the flat top in one piece. For the turntable, we split it into smaller fixtures, with openings beside them for parts that drop.",
    "says": "NIST scores taking each part off as well as putting it on, so the two take turns. Most of its parts are small, so one that drops rides the belts back.",
    "more": [
     "gears",
     "screw-through",
     "assemble"
    ],
    "adds": "MÖBIUS adds gears on a loose shaft, screws that drop through, and two parts that screw together.",
    "group": [
     {
      "items": [
       "M8 nut",
       "M12 nut",
       "M16 nut",
       "DSUB connector",
       "Waterproof connector",
       "4 × 4 mm bar",
       "8 × 7 mm bar",
       "12 × 8 mm bar",
       "16 × 10 mm bar"
      ],
      "needs": [],
      "reset": [
       "recycled"
      ],
      "fixture": true,
      "why": "NIST scores putting this part on and taking it off, so the two trials take turns. A part that falls into an opening beside its fixture rides the belts back.",
      "level": "as-is",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "USB connector",
       "RJ45 connector"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The plug has a cable, so it stays off the belts. The robot pulls it out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Small gear",
       "Medium gear",
       "Large gear",
       "4 mm rod",
       "8 mm rod",
       "12 mm rod",
       "16 mm rod",
       "BNC connector"
      ],
      "needs": [],
      "reset": [],
      "why": "A round part can roll on the sloped belts. A run on the four-belt loop decides it.",
      "level": "open"
     },
     {
      "items": [
       "M4 nut"
      ],
      "needs": [],
      "reset": [],
      "why": "The nut is 3 mm thick and can stop at a corner. A run on the four-belt loop decides it.",
      "level": "open"
     }
    ],
    "id": "nist-atb1",
    "grade": "A+",
    "letters": {
     "A": 9,
     "B": 2,
     "C": 0,
     "D": 0,
     "F": 0
    },
    "ups": [],
    "after": "A+",
    "mark": [],
    "total": 20,
    "counts": {
     "as-is": {
      "likely": 11,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 9,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 9,
     "self": 2,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 0,
     "stand-in": 0
    }
   },
   {
    "name": "BusyBox",
    "kind": "Buttons, switches, sliders, wires and a knob, on a real box",
    "by": [],
    "link": "https://microsoft.github.io/BusyBox",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 18,
    "graded": "2026-12-15",
    "how": "published",
    "counted": "The eight kinds of instruction in the paper",
    "basis": "The box is made of six 100 mm tiles. The whole box fits on the turntable when it reaches past the plate's edge.",
    "says": "Every control reads itself, and the next trial asks for a new setting. Nothing has to be put back.",
    "more": [
     "set-a-dial",
     "knob-release",
     "knob-hold"
    ],
    "adds": "MÖBIUS adds a dial that turns itself to a new start, a knob that releases a part, and a sprung knob that one arm holds open for the other.",
    "group": [
     {
      "items": [
       "Push a button",
       "Move a slider",
       "Turn the knob",
       "Flip a switch"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The box reads its own controls. The next trial asks for another setting, so nobody has to put them back.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Pull a wire out",
       "Plug a wire in"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The box reads its own wires, and the next trial asks for the other state.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Move the arms"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "Nothing on the box changes.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Move the box"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "digital"
      ],
      "why": "The whole box slides on a table, and the next trial asks for another place.",
      "level": "flat-top",
      "dearest": "digital",
      "grade": "A"
     }
    ],
    "id": "busybox",
    "grade": "A+",
    "letters": {
     "A": 8,
     "B": 0,
     "C": 0,
     "D": 0,
     "F": 0
    },
    "ups": [],
    "after": "A+",
    "mark": [],
    "total": 8,
    "counts": {
     "as-is": {
      "likely": 7,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 1,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 8,
     "driven": 0,
     "recycled": 0,
     "self": 0,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 1,
     "stand-in": 0
    }
   },
   {
    "name": "LeBox",
    "kind": "A switch, a dial, a plunger and a slider that motors put back",
    "by": [],
    "link": "https://arxiv.org/abs/2612.02474",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 20,
    "graded": "2026-12-16",
    "how": "published",
    "counted": "The four tiles of its first board",
    "basis": "The board is 295 × 221 × 75 mm, by the paper. It fits on the turntable when it reaches past the plate's edge. The paper shows a design, and nobody has built it yet.",
    "says": "A small motor in each tile reads the control and turns it back. MÖBIUS can hold the board, and the turntable brings it to the robot.",
    "more": [
     "set-a-dial",
     "knob-release",
     "knob-hold"
    ],
    "adds": "MÖBIUS adds loose parts that come back, a knob that releases a part, and a sprung knob that one arm holds open for the other.",
    "group": [
     {
      "items": [
       "Set the three-position switch",
       "Turn the dial",
       "Push or pull the plunger",
       "Move the slider"
      ],
      "needs": [],
      "reset": [
       "driven"
      ],
      "why": "Each control has its own motor. It scores the trial and then moves the control to the next start.",
      "level": "as-is",
      "dearest": "driven",
      "grade": "A"
     }
    ],
    "id": "lebox",
    "grade": "A+",
    "letters": {
     "A": 4,
     "B": 0,
     "C": 0,
     "D": 0,
     "F": 0
    },
    "ups": [],
    "after": "A+",
    "mark": [],
    "total": 4,
    "counts": {
     "as-is": {
      "likely": 4,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 4,
     "recycled": 0,
     "self": 0,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 0,
     "stand-in": 0
    }
   },
   {
    "name": "LIBERO",
    "kind": "Simulated household tasks for one arm",
    "by": [],
    "link": "https://github.com/Lifelong-Robot-Learning/LIBERO",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 5,
    "graded": "2026-12-15",
    "how": "measured",
    "counted": "All 130 tasks in its five suites",
    "basis": "We worked out the sizes from LIBERO's own collision shapes, and what each task needs from its own task file. tools/pack.py then checked whether all of it fits the turntable.",
    "says": "A motor can shut its drawers and turn its stove off. Its bowls, mugs and groceries run as well on any flat table.",
    "group": [
     {
      "items": [
       "Goal: open the middle drawer of the cabinet",
       "Goal: turn on the stove",
       "Kitchen 10: close the top drawer of the cabinet",
       "Kitchen 1: open the bottom drawer of the cabinet",
       "Kitchen 1: open the top drawer of the cabinet",
       "Kitchen 2: open the top drawer of the cabinet",
       "Kitchen 3: turn on the stove",
       "Kitchen 4: close the bottom drawer of the cabinet",
       "Kitchen 4: close the bottom drawer of the cabinet and open the top drawer",
       "Kitchen 5: close the top drawer of the cabinet",
       "Kitchen 8: turn off the stove",
       "Kitchen 9: turn on the stove"
      ],
      "needs": [],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "The cabinet and the stove bolt to a plate and reach past its edge, with room for an open drawer. A motor puts the drawer or the knob back.",
      "level": "as-is",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Kitchen 6: close the microwave",
       "Kitchen 7: open the microwave"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "The microwave is 345 × 263 mm, and its door needs room to swing. A motor puts the door or the knob back.",
      "level": "flat-top",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Study 1: pick up the book and place it in the back compartment of the caddy",
       "Study 1: pick up the book and place it in the front compartment of the caddy",
       "Study 1: pick up the book and place it in the left compartment of the caddy",
       "Study 1: pick up the book and place it in the right compartment of the caddy",
       "Study 2: pick up the book and place it in the back compartment of the caddy",
       "Study 2: pick up the book and place it in the front compartment of the caddy",
       "Study 2: pick up the book and place it in the left compartment of the caddy",
       "Study 2: pick up the book and place it in the right compartment of the caddy",
       "Study 3: pick up the book and place it in the front compartment of the caddy",
       "Study 3: pick up the book and place it in the left compartment of the caddy",
       "Study 3: pick up the book and place it in the right compartment of the caddy",
       "Study 4: pick up the book in the middle and place it on the cabinet shelf",
       "Goal: put the bowl on the stove",
       "Goal: put the bowl on top of the cabinet",
       "Goal: put the wine bottle on the rack",
       "Goal: put the wine bottle on top of the cabinet",
       "Kitchen 1: put the black bowl on top of the cabinet",
       "Kitchen 3: put the moka pot on the stove",
       "Kitchen 4: put the black bowl on top of the cabinet",
       "Kitchen 4: put the wine bottle on the wine rack",
       "Kitchen 5: put the black bowl on top of the cabinet",
       "Kitchen 9: put the white bowl on top of the cabinet"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "Everything the task needs fits the turntable, packed closer than in LIBERO. The other objects in LIBERO's scene are left out. The robot puts everything back with a script.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Kitchen 3: turn on the stove and put the moka pot on it",
       "Goal: open the top drawer and put the bowl inside",
       "Kitchen 4: put the black bowl in the bottom drawer of the cabinet and close it",
       "Kitchen 10: close the top drawer of the cabinet and put the black bowl on top of it",
       "Kitchen 10: put the black bowl in the top drawer of the cabinet",
       "Kitchen 10: put the butter at the back in the top drawer of the cabinet and close it",
       "Kitchen 10: put the butter at the front in the top drawer of the cabinet and close it",
       "Kitchen 10: put the chocolate pudding in the top drawer of the cabinet and close it",
       "Kitchen 1: open the top drawer of the cabinet and put the bowl in it",
       "Kitchen 4: put the black bowl in the bottom drawer of the cabinet",
       "Kitchen 4: put the wine bottle in the bottom drawer of the cabinet",
       "Kitchen 5: put the black bowl in the top drawer of the cabinet",
       "Kitchen 5: put the ketchup in the top drawer of the cabinet"
      ],
      "needs": [],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "Everything the task needs fits the turntable, packed closer than in LIBERO, with room for an open drawer. The other objects in LIBERO's scene are left out. A motor moves the drawer or the knob, and the robot puts the object back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Spatial: pick up the black bowl in the top drawer of the wooden cabinet and place it on the plate",
       "Spatial: pick up the black bowl on the stove and place it on the plate",
       "Kitchen 8: put both moka pots on the stove",
       "Kitchen 2: put the middle black bowl on top of the cabinet",
       "Kitchen 8: put the right moka pot on the stove"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The stove or the cabinet leaves too little room on the turntable for everything else. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Kitchen 3: put the frying pan on the stove",
       "Kitchen 3: turn on the stove and put the frying pan on it",
       "Kitchen 9: put the frying pan on the cabinet shelf",
       "Kitchen 9: put the frying pan on top of the cabinet",
       "Kitchen 9: put the frying pan under the cabinet shelf",
       "Kitchen 9: turn on the stove and put the frying pan on it"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The frying pan is 356 mm long with its handle. With the stove or the shelf beside it, it doesn't fit the turntable. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Study 1: pick up the yellow and white mug and place it to the right of the caddy",
       "Study 3: pick up the red mug and place it to the right of the caddy",
       "Study 3: pick up the white mug and place it to the right of the caddy"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The caddy is 434 mm wide, and the mug has to stand beside it. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Study 4: pick up the book on the left and place it on top of the shelf",
       "Study 4: pick up the book on the right and place it on the cabinet shelf",
       "Study 4: pick up the book on the right and place it under the cabinet shelf"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The shelf is 352 mm wide, and two books stand in front of it. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Kitchen 6: put the yellow and white mug in the microwave and close it"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "The microwave is 345 × 263 mm, and its door needs room to swing. A motor puts the door or the knob back, and the robot moves the object.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Goal: push the plate to the front of the stove"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The plate has to end in front of the stove, and the two together are 350 mm deep. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Object: pick up the alphabet soup and place it in the basket",
       "Object: pick up the bbq sauce and place it in the basket",
       "Object: pick up the butter and place it in the basket",
       "Object: pick up the chocolate pudding and place it in the basket",
       "Object: pick up the cream cheese and place it in the basket",
       "Object: pick up the ketchup and place it in the basket",
       "Object: pick up the milk and place it in the basket",
       "Object: pick up the orange juice and place it in the basket",
       "Object: pick up the salad dressing and place it in the basket",
       "Object: pick up the tomato sauce and place it in the basket",
       "Living room 1: put both the alphabet soup and the cream cheese box in the basket",
       "Living room 2: put both the alphabet soup and the tomato sauce in the basket",
       "Living room 2: put both the cream cheese box and the butter in the basket",
       "Living room 1: pick up the alphabet soup and put it in the basket",
       "Living room 1: pick up the cream cheese box and put it in the basket",
       "Living room 1: pick up the ketchup and put it in the basket",
       "Living room 1: pick up the tomato sauce and put it in the basket",
       "Living room 2: pick up the alphabet soup and put it in the basket",
       "Living room 2: pick up the butter and put it in the basket",
       "Living room 2: pick up the milk and put it in the basket",
       "Living room 2: pick up the orange juice and put it in the basket",
       "Living room 2: pick up the tomato sauce and put it in the basket",
       "Living room 3: pick up the alphabet soup and put it in the tray",
       "Living room 3: pick up the butter and put it in the tray",
       "Living room 3: pick up the cream cheese and put it in the tray",
       "Living room 3: pick up the ketchup and put it in the tray",
       "Living room 3: pick up the tomato sauce and put it in the tray",
       "Living room 4: pick up the black bowl on the left and put it in the tray",
       "Living room 4: pick up the chocolate pudding and put it in the tray",
       "Living room 4: pick up the salad dressing and put it in the tray",
       "Living room 4: stack the left bowl on the right bowl and place them in the tray",
       "Living room 4: stack the right bowl on the left bowl and place them in the tray",
       "Spatial: pick up the black bowl between the plate and the ramekin and place it on the plate",
       "Spatial: pick up the black bowl from table center and place it on the plate",
       "Spatial: pick up the black bowl next to the cookie box and place it on the plate",
       "Spatial: pick up the black bowl next to the plate and place it on the plate",
       "Spatial: pick up the black bowl next to the ramekin and place it on the plate",
       "Spatial: pick up the black bowl on the cookie box and place it on the plate",
       "Spatial: pick up the black bowl on the ramekin and place it on the plate",
       "Goal: put the bowl on the plate",
       "Goal: put the cream cheese in the bowl",
       "Living room 5: put the white mug on the left plate and put the yellow and white mug on the right plate",
       "Living room 6: put the white mug on the plate and put the chocolate pudding to the right of the plate",
       "Kitchen 1: put the black bowl on the plate",
       "Kitchen 2: put the black bowl at the back on the plate",
       "Kitchen 2: put the black bowl at the front on the plate",
       "Kitchen 2: put the middle black bowl on the plate",
       "Kitchen 2: stack the black bowl at the front on the black bowl in the middle",
       "Kitchen 2: stack the middle black bowl on the back black bowl",
       "Kitchen 5: put the black bowl on the plate",
       "Kitchen 6: put the yellow and white mug to the front of the white mug",
       "Kitchen 7: put the white bowl on the plate",
       "Kitchen 7: put the white bowl to the right of the plate",
       "Living room 5: put the red mug on the left plate",
       "Living room 5: put the red mug on the right plate",
       "Living room 5: put the white mug on the left plate",
       "Living room 5: put the yellow and white mug on the right plate",
       "Living room 6: put the chocolate pudding to the left of the plate",
       "Living room 6: put the chocolate pudding to the right of the plate",
       "Living room 6: put the red mug on the plate",
       "Living room 6: put the white mug on the plate"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "better": {
       "change": "swap",
       "grade": "B"
      },
      "why": "Everything the task needs fits the turntable, packed closer than in LIBERO. The other objects in LIBERO's scene are left out. The robot puts everything back with a script.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Spatial: pick up the black bowl on the wooden cabinet and place it on the plate"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The stove or the cabinet leaves too little room on the turntable for everything else. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     }
    ],
    "id": "libero",
    "grade": "B",
    "letters": {
     "A": 14,
     "B": 54,
     "C": 62,
     "D": 0,
     "F": 0
    },
    "ups": [
     {
      "change": "swap",
      "start": "C",
      "end": "B",
      "count": 61
     }
    ],
    "after": "B",
    "mark": [],
    "total": 130,
    "counts": {
     "as-is": {
      "likely": 108,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 22,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 14,
     "recycled": 0,
     "self": 116,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 22,
     "stand-in": 0
    }
   },
   {
    "name": "RLBench",
    "kind": "Simulated tasks for one arm",
    "by": [],
    "link": "https://github.com/stepjam/RLBench",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 10,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "All 106 tasks in the repository",
    "basis": "We graded these from the tasks' names. RLBench stands every task on one table with one arm.",
    "says": "It has many doors, drawers, plugs and lids. The turntable can bring them all, and a motor or a spring can shut the doors and drawers.",
    "group": [
     {
      "items": [
       "Press switch",
       "Push button",
       "Push buttons"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The machine clears the press and picks the next target.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Lamp on",
       "Lamp off"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The button reads itself, and the next trial asks for the other setting.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Turn tap",
       "Change clock"
      ],
      "needs": [],
      "reset": [
       "driven"
      ],
      "why": "A motor turns the knob back to a new start.",
      "level": "as-is",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Reach target"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The real target floats at a random place in the air. A plate can only offer fixed points to touch.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Turn oven on"
      ],
      "needs": [],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "Only the oven's knob stands on the plate, at full size. A motor turns it back to a new start.",
      "level": "as-is",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Open drawer",
       "Close drawer",
       "Open microwave",
       "Close microwave"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "RLBench puts every task on one table, in front of one arm, and the flat top holds it. A motor or a spring moves it back.",
      "level": "flat-top",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Open door",
       "Close door",
       "Open window",
       "Open fridge",
       "Close fridge",
       "Open oven",
       "Open washing machine",
       "Open grill",
       "Close grill",
       "Toilet seat up",
       "Toilet seat down",
       "Slide cabinet open"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "RLBench puts every task on one table, in front of one arm, and the flat top holds it. A motor or a spring moves it back.",
      "level": "flat-top",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Insert onto square peg"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "The parts are small enough for the turntable, and the robot puts them back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Insert USB in computer",
       "Take USB out of computer",
       "Plug charger in power supply",
       "Unplug charger"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Screw nail"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The screw and its driver fit on the turntable, and the robot turns the screw back out.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Put item in drawer",
       "Take item out of drawer"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Place cups",
       "Remove cups"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Beat the buzz",
       "Move hanger",
       "Place hanger on rack",
       "Open wine bottle",
       "Phone on base",
       "Put knife in knife block",
       "Stack wine",
       "Take off weighing scales",
       "Weighing scales"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Close laptop lid"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "motor",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Close box",
       "Open box",
       "Hang frame on hanger",
       "Take frame off hanger",
       "Put toilet roll on stand",
       "Take toilet roll off stand"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Close jar",
       "Open jar",
       "Put money in safe",
       "Take money out safe"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The turntable can hold the holder, the jar or the safe. The robot puts the scene back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Put plate in colored dish rack",
       "Take plate off colored dish rack"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Light bulb in",
       "Light bulb out"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The turntable can hold the holder, the jar or the safe. The robot puts the scene back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Put shoes in box",
       "Take shoes out of box"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Put bottle in fridge",
       "Get ice from fridge",
       "Empty dishwasher",
       "Slide cabinet open and place cups",
       "Put groceries in cupboard",
       "Put all groceries in cupboard",
       "Take cup out from cabinet",
       "Put books on bookshelf",
       "Stack chairs"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "RLBench puts every task on one table, in front of one arm, and the flat top holds its doors and appliances. A motor or a spring can shut them.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Put tray in oven",
       "Take tray out of oven",
       "Meat on grill",
       "Meat off grill",
       "Put umbrella in umbrella stand",
       "Take umbrella out of umbrella stand"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Place shape in shape sorter"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts the blocks back. With the wider chute, small blocks could ride the belts back instead.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Pick and lift",
       "Pick and lift small",
       "Lift numbered block",
       "Slide block to target"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "The parts are small enough for the turntable, and the robot puts them back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Play jenga"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "why": "The tower's foot fits on the turntable, and the robot rebuilds the tower with a long script.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Change channel",
       "TV on",
       "Empty container",
       "Pick up cup",
       "Stack cups",
       "Put knife on chopping board",
       "Put rubbish in bin",
       "Reach and drag",
       "Scoop with spatula",
       "Set the table",
       "Setup checkers",
       "Setup chess",
       "Solve puzzle",
       "Take lid off saucepan"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Basketball in hoop",
       "Hockey",
       "Hit ball with queue"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "why": "The table holds the task. A second robot or a person brings the ball back.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "C"
     },
     {
      "items": [
       "Stack blocks",
       "Block pyramid"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts the blocks back. With the wider chute, small blocks could ride the belts back instead.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Sweep to dustpan",
       "Wipe desk"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "The mess or the rope lies in a new way every time.",
      "why": "Something has to make the mess again.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     },
     {
      "items": [
       "Straighten rope"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "The mess or the rope lies in a new way every time.",
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Water plants",
       "Pour from cup to cup"
      ],
      "needs": [
       "flat-top",
       "stand-in"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Water could reach the belts and the wiring.",
      "better": {
       "change": "beads",
       "grade": "D"
      },
      "why": "Water could reach the belts and the electronics, so dry beads take its place.",
      "level": "stand-in",
      "dearest": "confederate",
      "grade": "F"
     }
    ],
    "id": "rlbench",
    "grade": "B",
    "letters": {
     "A": 25,
     "B": 52,
     "C": 24,
     "D": 3,
     "F": 2
    },
    "ups": [
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 6
     },
     {
      "change": "beads",
      "start": "F",
      "end": "D",
      "count": 2
     },
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "motor",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "belts-small",
      "start": "B",
      "end": "A",
      "count": 1
     }
    ],
    "after": "B",
    "mark": [],
    "total": 106,
    "counts": {
     "as-is": {
      "likely": 20,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 84,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 2,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 6,
     "driven": 19,
     "recycled": 0,
     "self": 74,
     "confederate": 7
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 86,
     "stand-in": 2
    }
   },
   {
    "name": "AutoMate",
    "kind": "Assembly of 100 plug-and-socket pairs, simulated and real",
    "by": [
     "eject"
    ],
    "link": "https://bingjietang718.github.io/automate/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 12,
    "graded": "2026-12-15",
    "how": "published",
    "counted": "All 100 pairs, by the numbers in the authors' dataset",
    "basis": "The authors scaled every pair so that its longest edge is 100 mm. So the plug and the socket each fit a 100 mm square, and tools/pack.py checked that both fit the turntable.",
    "says": "The turntable brings each new pair in its socket, so a run can mix pairs that are hard in different ways.",
    "group": [
     {
      "items": [
       "Pair 00004",
       "Pair 00007",
       "Pair 00014",
       "Pair 00015",
       "Pair 00016",
       "Pair 00021",
       "Pair 00028",
       "Pair 00030",
       "Pair 00032",
       "Pair 00042",
       "Pair 00062",
       "Pair 00074",
       "Pair 00077",
       "Pair 00078",
       "Pair 00081",
       "Pair 00083",
       "Pair 00103",
       "Pair 00110",
       "Pair 00117",
       "Pair 00133",
       "Pair 00138",
       "Pair 00141",
       "Pair 00143",
       "Pair 00163",
       "Pair 00175",
       "Pair 00186",
       "Pair 00187",
       "Pair 00190",
       "Pair 00192",
       "Pair 00210",
       "Pair 00211",
       "Pair 00213",
       "Pair 00255",
       "Pair 00256",
       "Pair 00271",
       "Pair 00293",
       "Pair 00296",
       "Pair 00301",
       "Pair 00308",
       "Pair 00318",
       "Pair 00319",
       "Pair 00320",
       "Pair 00329",
       "Pair 00340",
       "Pair 00345",
       "Pair 00346",
       "Pair 00360",
       "Pair 00388",
       "Pair 00410",
       "Pair 00417",
       "Pair 00422",
       "Pair 00426",
       "Pair 00437",
       "Pair 00444",
       "Pair 00446",
       "Pair 00470",
       "Pair 00471",
       "Pair 00480",
       "Pair 00486",
       "Pair 00499",
       "Pair 00506",
       "Pair 00514",
       "Pair 00537",
       "Pair 00553",
       "Pair 00559",
       "Pair 00581",
       "Pair 00597",
       "Pair 00614",
       "Pair 00615",
       "Pair 00638",
       "Pair 00648",
       "Pair 00649",
       "Pair 00652",
       "Pair 00659",
       "Pair 00681",
       "Pair 00686",
       "Pair 00700",
       "Pair 00703",
       "Pair 00726",
       "Pair 00731",
       "Pair 00741",
       "Pair 00755",
       "Pair 00768",
       "Pair 00783",
       "Pair 00831",
       "Pair 00855",
       "Pair 00860",
       "Pair 00863",
       "Pair 01026",
       "Pair 01029",
       "Pair 01036",
       "Pair 01041",
       "Pair 01053",
       "Pair 01079",
       "Pair 01092",
       "Pair 01102",
       "Pair 01125",
       "Pair 01129",
       "Pair 01132",
       "Pair 01136"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "No part is longer than 100 mm, so the turntable holds the socket with the plug beside it. The robot pulls the plug out again, and the authors' code already records that move.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     }
    ],
    "id": "automate",
    "grade": "B",
    "letters": {
     "A": 0,
     "B": 100,
     "C": 0,
     "D": 0,
     "F": 0
    },
    "ups": [
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 100
     }
    ],
    "after": "A",
    "mark": [],
    "total": 100,
    "counts": {
     "as-is": {
      "likely": 100,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 100,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 0,
     "stand-in": 0
    }
   },
   {
    "name": "FMB",
    "kind": "Insertion and assembly, on a real robot",
    "by": [
     "eject"
    ],
    "link": "https://functional-manipulation-benchmark.github.io/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 14,
    "graded": "2026-12-15",
    "how": "measured",
    "counted": "Six tasks: one for each size of peg, and one for each assembly",
    "basis": "We measured the pegs and their boards from the published files. The assemblies' sizes are not published.",
    "says": "The turntable holds its boards, and the robot pulls the pegs out again.",
    "more": [
     "sprung-lid",
     "maze"
    ],
    "adds": "MÖBIUS adds lids to hold open and mazes to steer a peg through.",
    "group": [
     {
      "items": [
       "Insert the small pegs",
       "Insert the medium pegs",
       "Insert the large pegs"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "The board is 230 mm square. It bolts to a plate and reaches past its edge, with the pegs beside it. The robot pulls each peg out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Assembly 1",
       "Assembly 2",
       "Assembly 3"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The table holds these boards. The robot takes the blocks apart again in reverse order.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     }
    ],
    "id": "fmb",
    "grade": "B",
    "letters": {
     "A": 0,
     "B": 6,
     "C": 0,
     "D": 0,
     "F": 0
    },
    "ups": [
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 3
     }
    ],
    "after": "A+",
    "mark": [],
    "total": 6,
    "counts": {
     "as-is": {
      "likely": 3,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 3,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 6,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 3,
     "stand-in": 0
    }
   },
   {
    "name": "DuoBench",
    "kind": "Two-arm tasks, simulated and real",
    "by": [],
    "link": "https://duobench.github.io/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 16,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "All 11 tasks",
    "basis": "The pages give no sizes, so we used typical ones. We measured only the peg and its board, from the published files.",
    "says": "Its doors, chest, gate and maze gain from the turntable, and its cubes could ride the belts.",
    "group": [
     {
      "items": [
       "Transfer-Reorient"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "The board is 150 mm square and the peg is 100 mm long. The robot pulls the peg out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Spring-Door"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "The microwave stands on the table. A spring shuts its door, and the robot takes the box out again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Join-Blocks",
       "Transfer-Gate"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table for the bowls, beams, blocks, gate and pot. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Ball-Maze"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The ball stays in its board, so the robot can tilt it back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Hinge-Chest"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "A spring shuts the lid, and the robot takes the cube out.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Block-Balance",
       "Carry-Pot"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table for the bowls, beams, blocks, gate and pot. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Bin-Sort"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table for the bowls, beams, blocks, gate and pot. The robot puts everything back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Transfer-Cube"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "It needs a table for the cube and the bowl. With the wider chute, the cube could ride the belts back instead.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Pour-Marbles"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "The marbles land somewhere new every time.",
      "why": "The table holds the task. A second robot or a person picks up the marbles.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     }
    ],
    "id": "duobench",
    "grade": "B",
    "letters": {
     "A": 0,
     "B": 6,
     "C": 4,
     "D": 1,
     "F": 0
    },
    "ups": [
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 2
     },
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "belts-small",
      "start": "B",
      "end": "A",
      "count": 1
     }
    ],
    "after": "B",
    "mark": [],
    "total": 11,
    "counts": {
     "as-is": {
      "likely": 1,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 10,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 10,
     "confederate": 1
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 10,
     "stand-in": 0
    }
   },
   {
    "name": "ContactBench",
    "kind": "Tools, keys, plugs and doors, real and simulated",
    "by": [],
    "link": "https://jingyi-xiang.github.io/contactbench",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 17,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "All 36 tasks",
    "basis": "The authors give few sizes. Where the authors give no size, we used the size of a typical one.",
    "says": "Its locks, plugs, screws and doors are fixtures that the turntable can bring. Its screw and nut tasks come in pairs that undo each other.",
    "group": [
     {
      "items": [
       "Turn a dial to a target"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The next trial asks for another angle.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Tighten a screw with an Allen key",
       "Loosen a screw with an Allen key",
       "Tighten a screw with a screwdriver",
       "Loosen a screw with a screwdriver",
       "Tighten a nut with a wrench",
       "Loosen a nut with a wrench"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The release has both directions, so the robot's next trial undoes this one. After a failed trial, somebody puts the scene back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Insert a key into a lock",
       "Plug in a charger",
       "Plug in Ethernet",
       "Plug in USB"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "The parts are small enough for the turntable, and the robot takes them out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Thread a nut onto a screw"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The parts are small enough for the turntable, and the robot takes them out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Install a light bulb"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The bulb is 50 to 70 mm across, and its socket fits on the turntable. The robot unscrews it again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Retrieve one card from a deck",
       "Place a card into a holder"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The cards and their holder fit on the turntable, and the robot puts the card back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Hang an object on a hook"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The authors start every object inside a 150 mm square. They don't give the sizes of the bins, doors and utensils, and the table is sure to hold them.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Turn a key to unlock a door",
       "Turn a doorknob to open a door",
       "Turn a door handle to open a door",
       "Unlock and open a door"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "motor",
       "grade": "A"
      },
      "why": "The authors start every object inside a 150 mm square. They don't give the sizes of the bins, doors and utensils, and the table is sure to hold them.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Add keys to a keyring"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "why": "The parts are small enough for the turntable, and the robot takes them out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Grasp one key from a keychain",
       "Retrieve one fastener from a bin",
       "Pick up an object from a platform",
       "Repose an object in the hand",
       "Change the grasp on a tool"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "why": "The robot puts the object back where it was.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Retrieve one utensil from a bin",
       "Collect utensils",
       "Place a utensil into a bin",
       "Sort utensils",
       "Retrieve the top cup from a stack",
       "Stack cups",
       "Put a cap on a bottle",
       "Collect fasteners",
       "Sort fasteners",
       "Assemble a toy block"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The authors start every object inside a 150 mm square. They don't give the sizes of the bins, doors and utensils, and the table is sure to hold them.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     }
    ],
    "id": "contactbench",
    "grade": "B",
    "letters": {
     "A": 1,
     "B": 19,
     "C": 16,
     "D": 0,
     "F": 0
    },
    "ups": [
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 4
     },
     {
      "change": "motor",
      "start": "B",
      "end": "A",
      "count": 4
     }
    ],
    "after": "B",
    "mark": [],
    "total": 36,
    "counts": {
     "as-is": {
      "likely": 21,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 15,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 1,
     "driven": 0,
     "recycled": 0,
     "self": 35,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 15,
     "stand-in": 0
    }
   },
   {
    "name": "ABC",
    "kind": "Policy, dataset and simulator",
    "by": [
     "belts"
    ],
    "link": "https://abc.bot/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 1,
    "graded": "2026-12-15",
    "how": "published",
    "counted": "20 scenes from ABC's simulator. Jenga and the sorting toy are scenes with no published task, and the rest are tasks",
    "basis": "We compared each scene's objects and fixtures with what the machine can hold. tools/pack.py checked what fits the turntable, for the tasks whose sizes are in ABC's scene files. The mugs, plates, tower blocks and markers are typical sizes.",
    "says": "Most of its tasks move loose objects on a table. The ones with small parts gain the most, because the belts can bring small parts back.",
    "ran": "ABC's own policy already works on MÖBIUS's flat top in simulation. It put every bottle in the bin in 36 of 40 trials, with no training on MÖBIUS.",
    "also": "The policy trained on two more simulated tasks, sweeping up paper and hanging mugs. It can barely do them in either scene: 1 or 2 trials worked in each.",
    "group": [
     {
      "items": [
       "Pick from a conveyor"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "It draws from 27 kinds of food, and 9 of them are too big for our belts. It runs with the other 18, and the robot puts them back on the belt.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Hang a mug on a rack"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The robot can put the mug back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Load plates into a dish rack"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "fixture": true,
      "why": "The plates and the rack need a table. The rack can also ride the turntable, which then swaps a full one for an empty one.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "B"
     },
     {
      "items": [
       "Put markers in a drawer"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "A motor opens the drawer again, and the robot takes the markers out.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Fill a sorting toy"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "The objects need a table, and the robot puts them back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Search through drawers"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "The cabinet is 228 × 309 mm, and its drawers come out 216 mm. It fits the turntable by itself, but not with the bin for the found cube. A motor shuts the drawers. The 30 mm cube could ride the belts, but the robot still has to hide it in a drawer again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Jenga"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "why": "The tower's foot is about 75 mm across and fits on the turntable. The robot rebuilds it with a long script.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Spell with letter blocks"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "All 26 blocks are 30 mm cubes and fit the turntable, packed closer than on ABC's table. The belts can carry them, and they would ride back mixed up. Today the robot mixes them up again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Put plastic bottles in a bin"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "swap",
       "grade": "B"
      },
      "why": "The bottles are up to 169 mm long, too long for the chute. The robot takes them out of the bin again with a script, or a second robot does it behind the turntable.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Turn a mug right side up"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The robot can put the mug back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Chess"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The board is 464 mm across, and the mast stands in the turntable's middle.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Count objects into a box"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "The box is 252 × 316 mm and fits the turntable by itself, but the objects don't fit beside it. The robot empties it again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Put one object beside another",
       "Pick an object out of clutter"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The objects need a table, and the robot puts them back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Build a wood block tower"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The objects need a table, and the robot puts them back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Balance a ball on a tray"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "why": "The table holds the task. A second robot or a person picks up the beads and the ball.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "C"
     },
     {
      "items": [
       "Sort LEGO bricks",
       "Sort nuts and bolts"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "The bins fit the turntable side by side, but the loose parts don't fit beside them: up to 27 bricks, or up to 40 nuts and bolts. Every part is 55 mm or less, so the belts can carry it. Today the robot empties the bins again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Sweep paper scraps off the table"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "Scraps and beads land somewhere new every time.",
      "why": "It needs a flat table, and something has to scatter the paper again.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     },
     {
      "items": [
       "Pour beads"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "Scraps and beads land somewhere new every time.",
      "why": "The table holds the task. A second robot or a person picks up the beads and the ball.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     }
    ],
    "mark": [
     {
      "item": "Put plastic bottles in a bin",
      "level": "simulated",
      "environment": "A MuJoCo model of the flat top, in experiments/abc-bottles",
      "policy": "ABC's released policy (abc_dit_xl_200k), with no training on MÖBIUS",
      "trials": 40,
      "successes": 36,
      "date": "2026-12-15",
      "home_trials": 20,
      "home_successes": 18,
      "see": "experiments/abc-bottles",
      "note": "Each trial had 2 or 3 bottles here, and 2 to 6 in ABC's scene."
     },
     {
      "item": "Turn a mug right side up",
      "level": "simulated",
      "environment": "ABC's own simulator, with MÖBIUS's flat top in place of ABC's table",
      "policy": "ABC's released policy (abc_dit_xl_200k), with no training on MÖBIUS",
      "trials": 40,
      "successes": 20,
      "date": "2026-12-15",
      "home_trials": 20,
      "home_successes": 11,
      "see": "experiments/abc-other-tasks",
      "note": "On MÖBIUS, 16 still count after the gripper lets go of the last mug."
     },
     {
      "item": "Load plates into a dish rack",
      "level": "simulated",
      "environment": "ABC's own simulator, with MÖBIUS's flat top in place of ABC's table",
      "policy": "ABC's released policy (abc_dit_xl_200k), with no training on MÖBIUS",
      "trials": 40,
      "successes": 23,
      "date": "2026-12-15",
      "home_trials": 20,
      "home_successes": 13,
      "see": "experiments/abc-other-tasks",
      "note": "On MÖBIUS, 17 still count two seconds after the arms are taken away."
     }
    ],
    "id": "abc",
    "grade": "C",
    "letters": {
     "A": 0,
     "B": 6,
     "C": 12,
     "D": 2,
     "F": 0
    },
    "ups": [
     {
      "change": "belts",
      "start": "C",
      "end": "A",
      "count": 4
     },
     {
      "change": "belts",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "swap",
      "start": "C",
      "end": "B",
      "count": 1
     }
    ],
    "after": "B",
    "total": 20,
    "counts": {
     "as-is": {
      "likely": 3,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 17,
      "simulated": 3,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 16,
     "confederate": 4
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 17,
     "stand-in": 0
    }
   },
   {
    "name": "MolmoAct2",
    "kind": "Policy and dataset, on two YAM arms",
    "by": [],
    "link": "https://huggingface.co/datasets/allenai/MolmoAct2-BimanualYAM-Dataset",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 2,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "The 16 different tasks in the released dataset, and the eight in the paper's tests",
    "basis": "The dataset's own list has 34 entries. We joined the repeats, such as the same block task with three, four or five blocks. The authors give no sizes.",
    "says": "Most of its tasks run on any flat table. The cloth, the cables and the food are hard to start the same way twice, or don't suit MÖBIUS at all.",
    "group": [
     {
      "items": [
       "Plug a charger into a phone"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Test: hang tools"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Test: store test tubes"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Spell a word with blocks",
       "Line blocks up",
       "Form a circle of blocks",
       "Build a tower of blocks",
       "Lift blocks",
       "Rotate blocks",
       "Flip blocks"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "The blocks spread over a whole table, and the robot can mix them up again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Pack a container",
       "Stack plates on a tray",
       "Scan a barcode"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Test: stack cups",
       "Test: store candy",
       "Test: store toys",
       "Test: shelf cups",
       "Test: prepare a pipette"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Fold clothes",
       "Fold a cloth",
       "Untangle cables"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Cloth and cables never lie the same way twice, so two trials don't start alike.",
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Sort waste and load a dishwasher rack"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Waste and dirty dishes bring liquids and food, and the machine has belts and wiring underneath.",
      "why": "It uses many objects and a rack, so a second robot is quicker. The turntable can swap a full rack for an empty one.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "F"
     },
     {
      "items": [
       "Test: make popcorn"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Each trial uses up a bag of popcorn.",
      "why": "A person has to bring new popcorn for each trial.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "F"
     },
     {
      "items": [
       "Scoop food and weigh it"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Loose food spills into the belts.",
      "why": "The table holds the scale and the bowls. A person or a second robot puts the food back.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "F"
     }
    ],
    "id": "molmoact2",
    "grade": "C",
    "letters": {
     "A": 0,
     "B": 3,
     "C": 15,
     "D": 3,
     "F": 3
    },
    "ups": [
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 7
     },
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 2
     }
    ],
    "after": "C",
    "mark": [],
    "total": 24,
    "counts": {
     "as-is": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 24,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 21,
     "confederate": 3
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 24,
     "stand-in": 0
    }
   },
   {
    "name": "RoboDojo",
    "kind": "Benchmark for two arms, real and simulated",
    "by": [],
    "link": "https://arxiv.org/abs/2607.04434",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 3,
    "graded": "2026-12-15",
    "how": "published",
    "counted": "All 18 real tasks and all 42 simulated ones",
    "basis": "The paper's appendix describes every task, and it gives no object sizes, so those are typical ones. Its real table is white and 1.2 m square, inside a frame with black curtains. One lab also recorded ten of the tasks on two YAM arms.",
    "says": "Its buttons and its xylophone reset themselves. Most of the rest moves loose objects on a table, and its block tasks could ride the belts.",
    "group": [
     {
      "items": [
       "Simulated: press by number"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The buttons count the presses, and a small display shows the next numbers.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Simulated: play the xylophone"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "digital"
      ],
      "why": "Nothing has to go back. The next trial asks for another tune.",
      "level": "flat-top",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Real: connect a charger",
       "Simulated: plug in a charger"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "The power strip bolts to the turntable and reaches past the plate's edge. The robot pulls the plug out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Real: store objects in a safe",
       "Real: hang mugs"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Real: insert tubes"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Simulated: hang mugs"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Simulated: play with a stacking toy"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Simulated: insert tubes"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Simulated: deposit a coin"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table, and the robot takes the card or the coin out again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Simulated: pass a card and slot it in"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "They need a table, and the robot takes the card or the coin out again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Real: cap a pen"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "why": "The pen and its cap fit on the turntable, and the robot pulls the cap off again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Real: make bread",
       "Real: fill a pen holder",
       "Real: put objects into a basket",
       "Real: stack bowls",
       "Real: stand up bottles",
       "Real: classify objects",
       "Real: pack a backpack"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Real: cover blocks",
       "Real: stack and cover blocks"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Real: make food",
       "Real: take LEGO apart"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "why": "Putting the scene back takes longer than the task, so a second robot or a person does it.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "C"
     },
     {
      "items": [
       "Simulated: stack bowls",
       "Simulated: push the T",
       "Simulated: pack objects into a box",
       "Simulated: make toast",
       "Simulated: sort nesting dolls by size",
       "Simulated: store a laptop and headphones",
       "Simulated: pick up anything",
       "Simulated: classify objects by language",
       "Simulated: store tools in a toolbox",
       "Simulated: swap the T",
       "Simulated: classify objects",
       "Simulated: fill a pen holder",
       "Simulated: fill an egg holder",
       "Simulated: organize a table"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Simulated: arrange the largest number",
       "Simulated: stack blocks",
       "Simulated: align blocks",
       "Simulated: solve an equation",
       "Simulated: stack blocks by language",
       "Simulated: cover blocks",
       "Simulated: swap blocks",
       "Simulated: build a tower"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Simulated: fasten screws"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "Three screws and three nuts spread over a table. The robot takes them apart again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Simulated: imitate a sorting sequence"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "why": "A robot across the table does the task first while yours watches, and it can put the scene back too.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "C"
     },
     {
      "items": [
       "Simulated: play tic-tac-toe",
       "Simulated: make a kong"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The game has an opponent, so a second robot or a person has to play. Your robot clears the board.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Simulated: put bottles into a bin"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The bin stands beside their table. Ours would have to stand on the top.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Real: sweep blocks"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "What is swept or poured lands somewhere new every time.",
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Real: pack and pour fruit"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "What is swept or poured lands somewhere new every time.",
      "why": "Putting the scene back takes longer than the task, so a second robot or a person does it.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     },
     {
      "items": [
       "Simulated: sweep blocks"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "What is swept or poured lands somewhere new every time.",
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Simulated: fold clothes"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Cloth and cables never lie the same way twice, so two trials don't start alike.",
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Simulated: pour by language",
       "Simulated: pour balls into a vase"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "What is swept or poured lands somewhere new every time.",
      "why": "The table holds the task. A second robot or a person puts back what was poured.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     },
     {
      "items": [
       "Simulated: pour a drink into a cup"
      ],
      "needs": [
       "flat-top",
       "stand-in"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Water could reach the belts and the wiring.",
      "better": {
       "change": "beads",
       "grade": "D"
      },
      "why": "Water could reach the belts and the electronics, so dry beads take its place.",
      "level": "stand-in",
      "dearest": "confederate",
      "grade": "F"
     },
     {
      "items": [
       "Simulated: pick from a conveyor by image",
       "Simulated: match and pick from a conveyor"
      ],
      "needs": [],
      "reset": [],
      "why": "Our belts suit this well. The paper doesn't give the objects' sizes.",
      "level": "open"
     }
    ],
    "id": "robodojo",
    "grade": "C",
    "letters": {
     "A": 2,
     "B": 10,
     "C": 39,
     "D": 6,
     "F": 1
    },
    "ups": [
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 10
     },
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 5
     },
     {
      "change": "belts-small",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "beads",
      "start": "F",
      "end": "D",
      "count": 1
     }
    ],
    "after": "C",
    "mark": [],
    "total": 60,
    "counts": {
     "as-is": {
      "likely": 4,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 53,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 1,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 2,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 2,
     "driven": 0,
     "recycled": 0,
     "self": 49,
     "confederate": 7
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 54,
     "stand-in": 1
    }
   },
   {
    "name": "RoboColosseum",
    "kind": "Public leaderboard, on four real robots",
    "by": [],
    "link": "https://huggingface.co/datasets/RoboColosseum/RoboColosseum-25K",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 4,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "The 20 tasks in its fine-tune track. Its open track uses a new prompt each time, so it has no list to grade",
    "basis": "We read each YAM task's own description, and we graded the rest from their names. About 10,500 of its open trials ran on two YAM arms.",
    "says": "The drawers, doors and racks gain from a turntable. The rest runs on any flat table.",
    "group": [
     {
      "items": [
       "Franka: open the drawer"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "A motor shuts the drawer. It needs a Franka on a wing and DROID's cameras.",
      "level": "flat-top",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "YAM: put the cup into the drawer",
       "YAM: take the bowl out of the microwave"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "A motor or a spring moves the drawer or the door, and the robot puts the bowl back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Franka: close the laptop"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "motor",
       "grade": "A"
      },
      "why": "They need the flat top, with a Franka on a wing and DROID's cameras in place of the YAM parts.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "SO-101: cube in a drawer"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need the flat top, with the small SO-101 arm on it.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "G1: hang up keys"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "A humanoid stands at the table's long side.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "G1: put a plate into a rack"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "fixture": true,
      "why": "The turntable can swap a full rack for an empty one, if the rack and its plates are small.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "B"
     },
     {
      "items": [
       "YAM: stack the cups",
       "YAM: clear the table onto a tray"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Franka: mug on a coaster",
       "Franka: put the marker away"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need the flat top, with a Franka on a wing and DROID's cameras in place of the YAM parts.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "SO-101: take the screwdriver out of its box",
       "SO-101: stack white bowls",
       "SO-101: stand a bottle up"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need the flat top, with the small SO-101 arm on it.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "SO-101: stack cubes"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need the flat top, with the small SO-101 arm on it.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "YAM: sweep with a dustpan and brush"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "The waste lands somewhere new every time.",
      "why": "Something has to scatter the waste again.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     },
     {
      "items": [
       "Franka: towel in a basket"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Cloth and cables never lie the same way twice, so two trials don't start alike.",
      "why": "They need the flat top, with a Franka on a wing and DROID's cameras in place of the YAM parts.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "G1: fold a towel"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Cloth and cables never lie the same way twice, so two trials don't start alike.",
      "why": "A humanoid stands at the table's long side.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "G1: load a washing machine"
      ],
      "needs": [
       "stand-in"
      ],
      "reset": [
       "self"
      ],
      "start": "Cloth and cables never lie the same way twice, so two trials don't start alike.",
      "why": "The real machine is too big. A small model with a round door keeps the motion.",
      "level": "stand-in",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "G1: carry a box"
      ],
      "needs": [],
      "reset": [],
      "why": "It depends on whether the robot has to walk, which the page doesn't say.",
      "level": "open"
     }
    ],
    "id": "robocolosseum",
    "grade": "C",
    "letters": {
     "A": 1,
     "B": 6,
     "C": 8,
     "D": 4,
     "F": 0
    },
    "ups": [
     {
      "change": "motor",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 1
     }
    ],
    "after": "C",
    "mark": [],
    "total": 20,
    "counts": {
     "as-is": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 18,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 1,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 1,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 1,
     "recycled": 0,
     "self": 16,
     "confederate": 2
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 18,
     "stand-in": 1
    }
   },
   {
    "name": "FineART",
    "kind": "Dataset, on two ALOHA-style arms",
    "by": [],
    "link": "https://huggingface.co/datasets/lerobot/FineART",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 6,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "All 151 tasks in the dataset's own list",
    "basis": "The authors give no sizes. The names are theirs, and a few tasks are there twice with a different spelling.",
    "says": "Most of its tasks sort and place household objects on a table. A fifth of them are cloth, cables or other soft things.",
    "group": [
     {
      "items": [
       "Insert USB",
       "Insert battery",
       "Plug in charger",
       "Plug in charger adapters"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "We took these to need one socket or one battery holder, which fits on the turntable. The authors don't say. The robot takes the part out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Plug in charger cables"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "We took these to need one socket or one battery holder, which fits on the turntable. The authors don't say. The robot takes the part out again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Hang tools onto peg board"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They are pick, place and sort tasks with bins, baskets and trays. The robot empties them again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Screw lightbulb"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They are pick, place and sort tasks with bins, baskets and trays. The robot empties them again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Organize office supplies on shelf",
       "Pick and place cans onto a shelf",
       "Pick and place flowers into a vace then onto a shelf",
       "Pick and place medicine bottles onto shelf by color",
       "Place and stack bowls onto a shelf",
       "Place and stack plates onto a shelf",
       "Place canned beverage on shelf",
       "Shelf spices",
       "Stack baskets on shelf by color",
       "Stack canned seafood by type on shelf",
       "Stack caps on shelf",
       "Stack cereal on shelf",
       "Stack small to large cups/mugs on shelf",
       "Stock candles and holders on shelf",
       "Stock candles and vases on shelf",
       "Stock candles on shelf",
       "Stock shelves",
       "Sort vases onto shelf"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The shelf stands on the table, and the robot takes everything down again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Arrange a breakfast setting",
       "Build produce basket",
       "Clean tablet",
       "Nest bowls inside each other",
       "Nest bowls inside each other by size order",
       "Nest measuring cups in basket",
       "Organize candy in baskets",
       "Pack items into zip bag",
       "Pack school essentials",
       "Pick & Place First Aid Supplies",
       "Pick & Place Food Item",
       "Pick & Place Fruit",
       "Pick & Place Garden tools in Gardening bag",
       "Pick & Place Kitchen Items",
       "Pick & Place Kitchen Sink Supplies",
       "Pick & Place Makeup Brushes",
       "Pick & Place Makeup Supplies",
       "Pick & Place Markers",
       "Pick & Place Medicine items",
       "Pick & Place Mini bowls",
       "Pick & Place Mini shaped plates",
       "Pick & Place Office Desk Supplies",
       "Pick & Place Office items",
       "Pick & Place Paint Supplies",
       "Pick & Place School Supplies",
       "Pick & Place Sports Items",
       "Pick & Place Tea",
       "Pick & Place Toothbrushes",
       "Pick & Place Toys",
       "Pick & Place Travel size toiletries",
       "Pick & Place USB Port",
       "Pick & Place Utensil",
       "Pick & Place candle stick holders",
       "Pick & Place donuts",
       "Pick & Place food coloring",
       "Pick & Place toothbrushing station",
       "Pick & place jewel cases by type",
       "Pick & place medical supplies in basket/bin",
       "Pick & place school supplies into a supply box",
       "Pick & place silicon tubes, Sealant and Lysol wipes",
       "Pick and place Granola Bars by type",
       "Pick and place Stapler, Stapler remover, tape",
       "Pick and place Stevia / Truvia into bins",
       "Pick and place items into bin",
       "Pick and place medicine bottles into bin by pill shape (circle, oval)",
       "Pick and place office supplies into organizer",
       "Pick and place pill bottles into a basket",
       "Pick and place plate/cup/fork/spoon on tray",
       "Pick and place trash into bin",
       "Pick and placing Produce into tupperware",
       "Place coffee mugs",
       "Put items in baskets/containers",
       "Set table place",
       "Set up tray",
       "Sort Halloween decoration",
       "Sort Items/Unsort Items",
       "Sort Maruchan noodles",
       "Sort adapters and digital timers",
       "Sort candy",
       "Sort candy by brand, put in halloween buckets",
       "Sort charging adapters and watches",
       "Sort crayons",
       "Sort crayons/erasers/pens/pencils in bins",
       "Sort dishes",
       "Sort flowers into vase by color",
       "Sort items",
       "Sort pens & pencils",
       "Sort popcorn bags into baskets",
       "Sort produce into baskets",
       "Sort silicone sealant tubes",
       "Sort silverware",
       "Sort silverware by color (type)",
       "Sort soda cans",
       "Sort spices by type",
       "Sort spring keychains",
       "Sort spring keychains into baskets",
       "Stack caps by color",
       "Stack plastic plates",
       "Unpack backpack",
       "Unpack boxes",
       "Prefit tool cases"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They are pick, place and sort tasks with bins, baskets and trays. The robot empties them again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Pick & Place Dice",
       "Pick & Place Nail Polish",
       "Pick and place caps into container",
       "Sort & place blocks by color",
       "Sort batteries",
       "Sort blocks",
       "Sort blocks by size",
       "Sort caps",
       "Sort game pieces by color"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They are pick, place and sort tasks with bins, baskets and trays. The robot empties them again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Pick and place slides into bin",
       "Pick and place slides into the shelf"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Pick and place slippers onto the shelf"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Soft things never lie the same way twice, so two trials don't start alike.",
      "why": "The shelf stands on the table, and the robot takes everything down again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Apply microfiber cloth",
       "Fold Laundry from Bin",
       "Fold kitchen towel into neat rectangle",
       "Fold laundry",
       "Fold microfiber towels",
       "Fold towel",
       "Hang clothes",
       "Pick & Place Cloths",
       "Roll bandage",
       "Roll microfiber towels into tight, uniform cylinder then place into a basket",
       "Roll napkin",
       "Roll towel",
       "Roll towel into tight, uniform cylinder",
       "Sort clothes",
       "Sort microfiber towel by color & place in baskets",
       "Sort towels by color in basket",
       "Unhang clothes"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Soft things never lie the same way twice, so two trials don't start alike.",
      "why": "Cloth needs a flat table. The robot shakes it out again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Coil cords",
       "Coiling cords",
       "Organize cables in duct",
       "Pack medical supplies into shirt",
       "Pick & Place hat",
       "Pick and place USB-C Cables",
       "Pick and place rubber bands into bin",
       "Sort HDMI cables",
       "Sort cables",
       "Sort cables into bins",
       "Sort rubber bands",
       "Sort rubber bands into baskets"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Soft things never lie the same way twice, so two trials don't start alike.",
      "why": "They are pick, place and sort tasks with bins, baskets and trays. The robot empties them again.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Organize paper"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "start": "Soft things never lie the same way twice, so two trials don't start alike.",
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "D"
     },
     {
      "items": [
       "Wrap mug",
       "Place trash/remove bag and relplace"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Each trial uses something up.",
      "why": "Each trial uses something up, so a person brings more.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "F"
     },
     {
      "items": [
       "Ziptie cables"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Each trial uses something up.",
      "why": "Each trial uses something up, so a person brings more.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "F"
     }
    ],
    "id": "fineart",
    "grade": "C",
    "letters": {
     "A": 0,
     "B": 7,
     "C": 110,
     "D": 31,
     "F": 3
    },
    "ups": [
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 9
     },
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 5
     }
    ],
    "after": "C",
    "mark": [],
    "total": 151,
    "counts": {
     "as-is": {
      "likely": 5,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 146,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 148,
     "confederate": 3
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 146,
     "stand-in": 0
    }
   },
   {
    "name": "DROID",
    "kind": "Dataset and robot station, with one Franka arm",
    "by": [],
    "link": "https://droid-dataset.github.io/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 7,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "The six tasks in DROID's own tests, and the six in PolaRiS, which tests policies on the same station. DROID's 76,000 recordings have no fixed list",
    "basis": "The paper gives no sizes. Its robot is one Franka on a rolling desk, with two cameras on tripods and one on the wrist. MÖBIUS would need a Franka on a wing and those cameras.",
    "says": "It is a robot station more than a set of tasks. Most of what it was tested on runs on any flat table.",
    "group": [
     {
      "items": [
       "Close a waffle maker"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "motor",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Toast something in an oven",
       "Clean up a desk"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "A motor opens the oven or the drawer again, and the robot takes the object out.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Place chips on a plate",
       "Put an apple in a pot"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "PolaRiS: put food in a bowl",
       "PolaRiS: scrub a pan",
       "PolaRiS: put a latte cup on a cutting board",
       "PolaRiS: put scissors in a container",
       "PolaRiS: put tape in a container"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "PolaRiS: stack blocks on a tray"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts-small",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Cook lentils"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "unsuited": "Loose food spills into the belts.",
      "why": "The table holds the stove and the pan. A person or a second robot puts the lentils back.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "F"
     }
    ],
    "id": "droid",
    "grade": "C",
    "letters": {
     "A": 0,
     "B": 3,
     "C": 8,
     "D": 0,
     "F": 1
    },
    "ups": [
     {
      "change": "motor",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "belts-small",
      "start": "C",
      "end": "A",
      "count": 1
     }
    ],
    "after": "C",
    "mark": [],
    "total": 12,
    "counts": {
     "as-is": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 12,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 11,
     "confederate": 1
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 12,
     "stand-in": 0
    }
   },
   {
    "name": "Robomimic",
    "kind": "Learning from demonstrations, simulated and real",
    "by": [
     "eject",
     "belts"
    ],
    "link": "https://robomimic.github.io/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 8,
    "graded": "2026-12-15",
    "how": "published",
    "counted": "All five tasks. Lift, Can and Tool Hang also have real versions",
    "basis": "The sizes come from the models and the code of its simulator, robosuite, and tools/pack.py checked what fits the turntable. The real versions of Can and Tool Hang may differ.",
    "says": "Two of its five tasks have a fixture that the turntable can bring.",
    "group": [
     {
      "items": [
       "Square"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "eject",
       "grade": "A"
      },
      "why": "The nut is 123 × 88 mm and its post is 32 mm square. The stand is 140 × 120 mm, and the frame is 360 mm long in the real version. Each task fits the turntable, packed closer than on its own table. The robot takes the parts off again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Tool Hang"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "The nut is 123 × 88 mm and its post is 32 mm square. The stand is 140 × 120 mm, and the frame is 360 mm long in the real version. Each task fits the turntable, packed closer than on its own table. The robot takes the parts off again.",
      "level": "as-is",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Lift"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "The cube is about 40 mm, so it fits on the turntable, and the robot sets it down in a new place.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Can"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "Each of the two bins is 420 × 520 mm. The robot puts the can back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Transport"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "Two arms pass a hammer between two shelves. The robots carry it back and close the box.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     }
    ],
    "id": "robomimic",
    "grade": "C",
    "letters": {
     "A": 0,
     "B": 2,
     "C": 3,
     "D": 0,
     "F": 0
    },
    "ups": [
     {
      "change": "eject",
      "start": "B",
      "end": "A",
      "count": 1
     },
     {
      "change": "belts",
      "start": "C",
      "end": "A",
      "count": 1
     }
    ],
    "after": "B",
    "mark": [],
    "total": 5,
    "counts": {
     "as-is": {
      "likely": 3,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 2,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 5,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 2,
     "stand-in": 0
    }
   },
   {
    "name": "RoboTwin 2.0",
    "kind": "Simulated tasks for two arms",
    "by": [],
    "link": "https://robotwin-platform.github.io/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 9,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "All 50 tasks in the repository",
    "basis": "We graded these from the tasks' names and typical sizes. Five tasks use plain blocks whose sizes are in the code, and tools/pack.py checked those.",
    "says": "Its bells and switches reset themselves, and its block tasks could ride the belts. The rest runs on any flat table.",
    "group": [
     {
      "items": [
       "Click alarmclock",
       "Click bell",
       "Turn switch",
       "Press stapler"
      ],
      "needs": [],
      "reset": [
       "digital"
      ],
      "why": "The object stays where it is, and the machine counts each press.",
      "level": "as-is",
      "dearest": "digital",
      "grade": "A"
     },
     {
      "items": [
       "Open microwave"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven"
      ],
      "fixture": true,
      "why": "A motor or a spring shuts the door.",
      "level": "flat-top",
      "dearest": "driven",
      "grade": "A"
     },
     {
      "items": [
       "Put object cabinet"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "driven",
       "self"
      ],
      "fixture": true,
      "why": "A motor shuts the drawer, and the robot takes the object out.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Hanging mug"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Open laptop"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "fixture": true,
      "better": {
       "change": "motor",
       "grade": "A"
      },
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "B"
     },
     {
      "items": [
       "Stack blocks two",
       "Stack blocks three",
       "Blocks ranking by color"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "The blocks are 36 to 66 mm, and the one that changes hands is 60 × 60 × 200 mm. They fit the turntable, packed closer than on RoboTwin's table. The robot moves them back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Handover block"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "why": "The blocks are 36 to 66 mm, and the one that changes hands is 60 × 60 × 200 mm. They fit the turntable, packed closer than on RoboTwin's table. The robot moves them back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Blocks ranking size"
      ],
      "needs": [],
      "reset": [
       "self"
      ],
      "better": {
       "change": "belts",
       "grade": "A"
      },
      "why": "The blocks are 36 to 66 mm, and the one that changes hands is 60 × 60 × 200 mm. They fit the turntable, packed closer than on RoboTwin's table. The robot moves them back.",
      "level": "as-is",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Adjust bottle",
       "Beat block hammer",
       "Grab roller",
       "Handover mic",
       "Lift pot",
       "Move can pot",
       "Move pillbottle pad",
       "Move stapler pad",
       "Pick diverse bottles",
       "Pick dual bottles",
       "Place A to B left",
       "Place A to B right",
       "Place bread basket",
       "Place bread skillet",
       "Place burger fries",
       "Place can basket",
       "Place cans plasticbox",
       "Place container plate",
       "Place dual shoes",
       "Place empty cup",
       "Place fan",
       "Place mouse pad",
       "Place object basket",
       "Place object scale",
       "Place object stand",
       "Place phone stand",
       "Place shoe",
       "Put bottles dustbin",
       "Rotate qrcode",
       "Scan object",
       "Shake bottle",
       "Shake bottle horizontally",
       "Stack bowls three",
       "Stack bowls two",
       "Stamp seal"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They need a table, and the robot puts everything back with a script.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Move playingcard away"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "It needs a table, and the robot puts the cards back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Dump bin bigbin"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "What is dumped lands somewhere new every time.",
      "why": "Somebody has to fill the small bin again.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     }
    ],
    "id": "robotwin",
    "grade": "C",
    "letters": {
     "A": 5,
     "B": 3,
     "C": 41,
     "D": 1,
     "F": 0
    },
    "ups": [
     {
      "change": "belts",
      "start": "C",
      "end": "A",
      "count": 4
     },
     {
      "change": "motor",
      "start": "B",
      "end": "A",
      "count": 1
     }
    ],
    "after": "C",
    "mark": [],
    "total": 50,
    "counts": {
     "as-is": {
      "likely": 9,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 41,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 4,
     "driven": 1,
     "recycled": 0,
     "self": 44,
     "confederate": 1
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 41,
     "stand-in": 0
    }
   },
   {
    "name": "RoboCasa",
    "kind": "Simulated kitchen and object set",
    "by": [],
    "link": "https://github.com/robocasa/robocasa",
    "unit": [
     "object type",
     "object types"
    ],
    "order": 11,
    "graded": "2026-12-15",
    "how": "measured",
    "counted": "The 131 object types in RoboCasa's two public packs",
    "basis": "We measured 1,566 models, every one in the packs that RoboCasa's own list names, and used the middle size of each type. RoboCasa lists 67 more types that it hasn't released. This card asks a different question from the others: whether the belts can bring each object back.",
    "says": "It is a set of objects. An A means that the belts bring the object back, and a C means that it stays on the table.",
    "group": [
     {
      "items": [
       "Ice cube",
       "Sugar cube"
      ],
      "needs": [],
      "reset": [
       "recycled"
      ],
      "why": "They fit the chute.",
      "level": "as-is",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "Pickle slice"
      ],
      "needs": [],
      "reset": [
       "recycled"
      ],
      "why": "It is 6 × 20 × 51 mm, so it fits the chute.",
      "level": "as-is",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "Marshmallow"
      ],
      "needs": [
       "roll-tray"
      ],
      "reset": [
       "recycled"
      ],
      "why": "It fits the chute. A tray or a collar on the belt keeps it from rolling on the slope.",
      "level": "small",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "Cookie dough ball",
       "Egg",
       "Kiwi",
       "Tangerine",
       "Tomato"
      ],
      "needs": [
       "roll-tray"
      ],
      "reset": [
       "recycled"
      ],
      "why": "They fit the chute. A tray or a collar on the belt keeps them from rolling on the slope.",
      "level": "small",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "Mushroom",
       "Apple",
       "Orange"
      ],
      "needs": [
       "roll-tray"
      ],
      "reset": [
       "recycled"
      ],
      "why": "Most of RoboCasa's models of these fit the chute, and a few of the largest don't. A tray or a collar on the belt keeps them from rolling on the slope.",
      "level": "small",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "Jam",
       "Peach"
      ],
      "needs": [
       "roll-tray"
      ],
      "reset": [
       "recycled"
      ],
      "why": "Every one of RoboCasa's models of these fits the chute. A tray or a collar on the belt keeps them from rolling on the slope.",
      "level": "small",
      "dearest": "recycled",
      "grade": "A"
     },
     {
      "items": [
       "Lime"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "Two of RoboCasa's four limes are too big for the chute. The table holds them, and the robot puts them back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Aluminum foil",
       "Bagel",
       "Bagged food",
       "Baguette",
       "Banana",
       "Beer",
       "Bottled drink",
       "Bottled water",
       "Boxed food",
       "Bread",
       "Broccoli",
       "Candle",
       "Carrot",
       "Cereal",
       "Cheese grater",
       "Chips",
       "Cinnamon",
       "Corn",
       "Cucumber",
       "Cup",
       "Digital scale",
       "Dish brush",
       "Donut",
       "Eggplant",
       "Fish",
       "Fork",
       "Glass cup",
       "Hot dog",
       "Hotdog bun",
       "Ice cube tray",
       "Juice",
       "Kebab skewer",
       "Ketchup",
       "Ladle",
       "Mayonnaise",
       "Measuring cup",
       "Milk",
       "Mug",
       "Mustard",
       "Oil and vinegar bottle",
       "Oven tray",
       "Paprika",
       "Peeler",
       "Pizza",
       "Pizza cutter",
       "Plate",
       "Rolling pin",
       "Sandwich bread",
       "Soap dispenser",
       "Spatula",
       "Spoon",
       "Spray",
       "Steak",
       "Strainer",
       "Straw",
       "Syrup bottle",
       "Tongs",
       "Tupperware",
       "Turkey slice",
       "Waffle",
       "Water bottle",
       "Whisk",
       "Wine",
       "Wooden spoon"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They are too big for every chute, so they stay on the top and the robot puts them back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Bowl",
       "Colander",
       "Pot",
       "Pan",
       "Saucepan",
       "Pitcher",
       "Jug",
       "Teapot",
       "Blender jug",
       "Tray",
       "Basket"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They are wide, but the fingers can close on a rim or a handle. The robot puts them back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Yogurt",
       "Cupcake",
       "Cake",
       "Avocado",
       "Bell pepper",
       "Canned food",
       "Garlic",
       "Mango",
       "Onion",
       "Squash"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They are 77 to 91 mm long, too long for the chute. The table holds them, and the robot puts them back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Flour bag",
       "Honey bottle",
       "Jar",
       "Lettuce",
       "Pancake",
       "Reamer",
       "Chocolate",
       "Cutting board",
       "Knife",
       "Placemat",
       "Scissors",
       "Tomato slice",
       "Bar",
       "Bar soap",
       "Boxed drink",
       "Can",
       "Cheese",
       "Chicken drumstick",
       "Coffee cup",
       "Cream cheese stick",
       "Croissant",
       "Lemon wedge",
       "Pear",
       "Potato",
       "Salt and pepper shaker",
       "Shaker",
       "Shrimp",
       "Sponge",
       "Sweet potato",
       "Turmeric",
       "Lemon"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "They are too long for the chute. The table holds them, and the robot puts them back.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     }
    ],
    "id": "robocasa",
    "grade": "C",
    "letters": {
     "A": 14,
     "B": 0,
     "C": 117,
     "D": 0,
     "F": 0
    },
    "ups": [],
    "after": "C",
    "mark": [],
    "total": 131,
    "counts": {
     "as-is": {
      "likely": 3,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 11,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 117,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 14,
     "self": 117,
     "confederate": 0
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 11,
     "flat-top": 117,
     "stand-in": 0
    }
   },
   {
    "name": "FurnitureBench",
    "kind": "Furniture assembly, real and simulated",
    "by": [],
    "link": "https://clvrai.github.io/furniture-bench/",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 13,
    "graded": "2026-12-15",
    "how": "published",
    "counted": "The eight pieces of furniture, and the one-leg task",
    "basis": "The authors keep every part under 210 mm. They publish the exact sizes only as drawings.",
    "says": "Building takes minutes, and so does taking apart. MÖBIUS adds little until a second robot does that.",
    "group": [
     {
      "items": [
       "One leg"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "self"
      ],
      "why": "The robot screws the leg in, and then it can unscrew it. Our own screw task has the same 540° turn and runs on the standard machine.",
      "level": "flat-top",
      "dearest": "self",
      "grade": "C"
     },
     {
      "items": [
       "Lamp",
       "Square table",
       "Desk",
       "Drawer",
       "Cabinet",
       "Round table",
       "Stool",
       "Chair"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "why": "The parts need a table to lie on. Taking one apart is as long as building it, so a second robot does that.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "C"
     }
    ],
    "id": "furniturebench",
    "grade": "C",
    "letters": {
     "A": 0,
     "B": 0,
     "C": 9,
     "D": 0,
     "F": 0
    },
    "ups": [],
    "after": "C",
    "mark": [],
    "total": 9,
    "counts": {
     "as-is": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 9,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 1,
     "confederate": 8
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 9,
     "stand-in": 0
    }
   },
   {
    "name": "Mechanical Search",
    "kind": "Finding an object in a heap, simulated and real",
    "by": [],
    "link": "https://ai.stanford.edu/mech-search/multistep",
    "unit": [
     "task",
     "tasks"
    ],
    "order": 19,
    "graded": "2026-12-15",
    "how": "names",
    "counted": "The three heap sizes in the paper",
    "basis": "The paper gives no sizes for its 75 household objects or its bin, so we used typical ones.",
    "says": "The task needs a fresh heap every time, and no two heaps are alike.",
    "group": [
     {
      "items": [
       "A heap of 10 objects",
       "A heap of 15 objects",
       "A heap of 20 objects"
      ],
      "needs": [
       "flat-top"
      ],
      "reset": [
       "confederate"
      ],
      "start": "Each trial needs a new heap, and no two heaps are alike.",
      "why": "The bin needs a table, and something has to pour the objects into a new heap. Our own search tasks use smaller objects that ride the belts.",
      "level": "flat-top",
      "dearest": "confederate",
      "grade": "D"
     }
    ],
    "id": "mechanical-search",
    "grade": "D",
    "letters": {
     "A": 0,
     "B": 0,
     "C": 0,
     "D": 3,
     "F": 0
    },
    "ups": [],
    "after": "D",
    "mark": [],
    "total": 3,
    "counts": {
     "as-is": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "small": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "flat-top": {
      "likely": 3,
      "simulated": 0,
      "tested": 0
     },
     "stand-in": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "rework": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     },
     "open": {
      "likely": 0,
      "simulated": 0,
      "tested": 0
     }
    },
    "resets": {
     "digital": 0,
     "driven": 0,
     "recycled": 0,
     "self": 0,
     "confederate": 3
    },
    "needs": {
     "wide-chutes": 0,
     "roll-tray": 0,
     "flat-top": 3,
     "stand-in": 0
    }
   }
  ]
 }
};
