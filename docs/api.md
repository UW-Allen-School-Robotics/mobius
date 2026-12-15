# The MÖBIUS API

**This is a draft, version 0.1, to discuss.** Nothing here runs yet. Names and defaults can still change.

The API lets your code run an experiment, watch it live and read the results. MÖBIUS serves it on your lab's network from its Raspberry Pi.

| You want to | Use |
|---|---|
| Run an experiment | [Runs](#run-an-experiment) |
| Give your robot its next trial | [The robot's loop](#the-robots-loop) |
| Know when it is safe to reach in | [Ready, moving and fault](#ready-moving-and-fault) |
| See what is happening now | [Live events](#live-events) |
| Get the overhead camera | [Cameras](#cameras) |
| Get the success count | [Results](#results) |
| Let the robot turn the table | [The table](turntable-api.md) |
| Enroll your parts, count them and disenroll them | [Parts](parts-api.md) |

## Connect

```python
import mobius

cell = mobius.connect("mobius.local", key="...")
print(cell.status())
```

Every Python call is also a plain web request, so any language works. The address is `http://mobius.local/api/v1`, and answers are JSON.

```sh
curl -H "Authorization: Bearer $MOBIUS_KEY" http://mobius.local/api/v1/status
```

```json
{ "signal": "ready", "state": "running", "run": "2027-02-03-001", "trial": 42,
  "table": { "front": "fmb-quadrant", "locked": true },
  "belts": { "A": "slow", "2": "slow", "3": "slow", "4": "slow" },
  "fault": null }
```

`state` describes the run: `idle`, `running`, `paused` or `ended`. `signal` describes the machine, and the next section explains it.

**There are two keys.** The experiment key can do everything. The robot key can ask for trials and use what the experiment allows.

## Ready, moving and fault

MÖBIUS always sends one of three signals. A light on the machine shows the same one.

![Three signals, and the light that shows them](img/api-signals.png)

| Signal | What it means | What your robot does |
|---|---|---|
| `ready` | The table is locked, and every sensor is working. | It may reach in. |
| `moving` | The table is about to turn, or is turning. | It keeps its hands away. |
| `fault` | Something needs a person. The belts and the table have stopped. | It stops and waits. |

```python
for s in cell.signals():
    if s == "ready":  robot.resume()
    else:             robot.hold_clear()
```

- **`moving` comes before the motion.** MÖBIUS sends it 2 seconds before the table turns.
- **The table waits for your robot.** It turns only after the robot asks for its next trial or calls `turn_to()`. Either call says that the hands are
  clear.
- **The signal repeats every second.** A robot that hears nothing for 3 seconds should treat it as a fault, because the network or MÖBIUS has stopped.
- **The belts have their own status.** They can run while the signal is `ready`, because some tests pick from a moving belt.

These signals help your robot and its people work smoothly. They are not a safety system, and the red button still is.

### Fault messages

Every fault says what happened, where, and what to do.

```json
{ "n": 1077, "run": "2027-02-03-001", "trial": 43, "time": "2027-02-03T14:07:40.120Z",
  "kind": "fault", "data": { "code": "jam_belt", "where": "corner_2", "object": "round-peg",
  "say": "A part stopped at the end of belt 2.", "do": "Clear the part, then press resume.", "trial": "void" } }
```

| Code | What happened | What it does to the trial |
|---|---|---|
| `stuck_in_hole` | A part stayed in the hole | Counts as the robot's failure |
| `jam_belt`, `jam_chute` | A part stopped on a belt or in the chute | Void, and it runs again |
| `table_not_locked` | The table turned and didn't lock | Void |
| `sensor_lost` | A gate, a reader or the camera stopped answering | Void |
| `controller_lost` | The Pi and the controller lost each other | Void |
| `red_button` | Someone pressed the red button | Void |

A `fault_cleared` event follows when a person has fixed it. `GET /faults` lists the open ones.

**A `warning` doesn't stop the belts.** One example is a reader that missed two tags in a row. It gives you time to look before it becomes a fault. Some
warnings about parts make the run wait after the current trial.

**MÖBIUS counts its parts.** It tells you when one goes missing, and when something is on the belts that shouldn't be there. [The parts page](parts-api.md) has every message.

**MÖBIUS can also message you.** Add a web address to the experiment file, and every fault goes there, for example to your lab's chat:

```toml
[notify]
webhook = "https://chat.example.org/hooks/robot-lab"
on = ["fault", "parts", "ended"]
```

## Run an experiment

Describe the experiment in one file, so another lab can repeat it.

```toml
# experiment.toml
schema = "mobius-experiment/1"
name = "Peg insertion, policy A"
by = "Your lab"
runs_on = "real"
use_test = "peg"                  # a test on the scoreboard, or write your own under [test]
seed = 7

[robot]
name = "Two YAM arms"
policy = "policy-a"
version = "3f9c2d1"
trained_on_this_test = false
# then one [[robot.arm]] for each arm and one [[robot.camera]] for each camera
```

[The experiment file](experiment-format.md) explains every part, including your own tests and the position of each arm and camera.

```python
run = cell.start("experiment.toml")
run.wait()
print(run.score())
```

**The tabletop is an option, and every task works without it.** The file says whether it is fitted, and the log records it. Two runs compare fairly only
when their setups match.

| Call | Request | What it does |
|---|---|---|
| `cell.start(file)` | `POST /runs` | Checks the setup and starts. It refuses if a quadrant or a tagged object is missing, and says which. |
| `run.pause()`, `run.resume()` | `POST /runs/{id}/pause` | Stops after the current trial, and goes on |
| `run.stop()` | `POST /runs/{id}/stop` | Ends the run. The trials so far stay in the log. |
| `cell.runs()` | `GET /runs` | Lists every run on this MÖBIUS |

**The red button is not in the API.** It cuts motor power by itself. Code can stop a run, and only a person can clear the button or a jam.

## The robot's loop

```python
cell = mobius.connect("mobius.local", key=ROBOT_KEY)

while trial := cell.next_trial():            # waits for the table to lock, and ends with None
    policy.reset(trial.task, trial.object)
    while trial.running:                     # turns False when MÖBIUS scores the trial or time runs out
        robot.step(policy.act(robot.observe()))
    print(trial.outcome)
```

```json
{ "trial": 42, "task": "fmb-insertion", "quadrant": "fmb-quadrant",
  "object": "hexagon-peg", "hole": "middle", "time_limit_s": 60,
  "instruction": "Put the hexagon peg through its hole." }
```

- **`trial.done()`** says that the robot believes it has finished. MÖBIUS then closes the trial and scores it.
- **`trial.give_up("reason")`** ends a trial early, and it counts as a failure.
- **MÖBIUS decides the outcome.** A robot can't report its own success.

## Live events

MÖBIUS sends an event each time something happens. Read them as they come, or ask for the ones you missed.

```python
for e in cell.events(kinds=["gate", "tag", "trial_ended"]):
    print(e.time, e.kind, e.data)
```

The stream is a WebSocket at `/events`. Each event has a number, so `/events?after=1041` picks up where you left off.

![One trial, as the API reports it](img/api-trial.png)

| Event | When it comes | What it carries |
|---|---|---|
| `trial_started` | The table is locked and the trial is open | Task, quadrant, object |
| `gate` | A part passes a light beam | Which gate, and when the beam broke and cleared |
| `tag` | A reader reads a part | Which reader, the part and the object |
| `part_enrolled`, `part_disenrolled` | A part joins or leaves the pool | The part, and the reason if it leaves |
| `trial_ended` | MÖBIUS scores the trial | Outcome, duration, hole, object, and the successes and trials so far |
| `signal` | The machine becomes ready, starts moving or stops on a fault | `ready`, `moving` or `fault` |
| `table` | The table unlocks, turns or locks | The quadrant in front |
| `belts` | The loop changes speed or stops | The new speed in mm/s, and who asked |
| `asked` | The robot asks about a part | The object, and the facts that it got |
| `scanned` | The robot holds an object against its own reader to say that it has it | The part and the object |
| `fault`, `fault_cleared`, `warning` | Something needs a person, has been fixed, or needs a look | The code, the place, the part if known, and what to do |
| `question`, `answered` | MÖBIUS asks a person before it goes on, and someone answers | [The question, the answers it takes](parts-api.md#you-can-answer-from-your-phone), and who answered |
| `state` | The run starts, pauses, stops or ends | The new state, and who asked |

```json
{ "n": 1042, "run": "2027-02-03-001", "trial": 42, "time": "2027-02-03T14:05:09.412Z",
  "kind": "gate", "data": { "gate": "hole_middle", "side": "front", "blocked_ms": 41 } }
{ "n": 1043, "run": "2027-02-03-001", "trial": 42, "time": "2027-02-03T14:05:09.986Z",
  "kind": "tag", "data": { "reader": "chute", "side": "front", "part": "hexagon-peg-02", "object": "hexagon-peg" } }
```

**The gates and readers:**

| Name | Where it is |
|---|---|
| `hole_left`, `hole_middle`, `hole_right` | Under the three holes of the quadrant in front |
| `chute` | Past the chute's tag reader |
| `corner_A`, `corner_2`, `corner_3`, `corner_4` | At the end of each belt |
| Reader `chute` | Under the chute's floor |
| Reader `corner_3` | Between belts 3 and 4, so it names the parts on their way to the robot |

`side` is `front` or `back`. A MÖBIUS with one robot has only a front.

## Cameras

```python
cam = cell.camera("overhead")
frame = cam.latest()                # frame.image is an array, frame.time is when it was taken
for frame in cam.stream(fps=10):
    ...
```

| Call | Request | What you get |
|---|---|---|
| `cell.cameras()` | `GET /cameras` | Each camera's name, size, rate, lens numbers and place |
| `cam.latest()` | `GET /cameras/overhead/frame.jpg` | The newest picture, with its time in the header |
| `cam.stream()` | `GET /cameras/overhead/stream` | Live video, as a run of JPEG pictures that any browser can show |
| `trial.video()` | `GET /runs/{id}/trials/{n}/video.mp4` | The recording of one trial |

- **The default is 1920 × 1080 at 30 pictures a second.** We will set the final number after we measure the Pi.
- **Each camera comes with its calibration:** the lens numbers, and its place in the MÖBIUS frame. Your code can turn a pixel into a place on the
  belt.
- **A second camera,** named `overhead_back`, joins when a second robot works from the other side.

## Results

```python
score = run.score()
print(score.successes, score.trials, score.rate, score.range95)
for t in run.trials(outcome="wrong_hole"):
    t.video().save(f"{t.number}.mp4")
run.download("results/")            # the log, the video, the experiment file and the plates' fit checks
```

```json
{ "trials": 400, "successes": 268, "rate": 0.67, "range95": [0.62, 0.71],
  "unconfirmed": 3, "void": 2,
  "by_task": { "fmb-insertion": { "trials": 201, "successes": 121 } },
  "by_object": { "hexagon-peg": { "trials": 68, "successes": 37 } },
  "median_time_s": 21.4 }
```

The numbers above are invented, to show the shape. The score works while a run is going, so you can watch the count live. Each `trial_ended` event also
carries the count so far.

| Outcome | What MÖBIUS saw | Success? |
|---|---|---|
| `success` | The right gate, then the right object's tag | Yes |
| `wrong_hole` | The right object through another hole | No |
| `wrong_object` | Another object's tag | No |
| `missed` | The robot said `done()`, or the part came back on the belts, and no part had passed a hole | No |
| `timeout` | The time limit came first, and the part wasn't left in a hole | No |
| `gave_up` | The robot ended the trial | No |
| `unconfirmed` | A part passed a hole, and no reader read its tag | Not until a person checks the video |
| `stuck` | The robot left the part in a hole | No |
| `void` | MÖBIUS itself failed, such as a jam on a belt | The trial doesn't count, and it runs again |

**A trial closes in two steps.** When the robot calls `done()` or the time runs out, MÖBIUS waits 2 seconds, so a part that is still falling counts.
Then the robot has 5 seconds to take back or let go of a part that it still holds. A part left in the hole after that makes the outcome `stuck` and raises
a fault.

`trial_ended` also carries `steps_done` and `steps`, so a failed trial still shows how far the robot got. [The leaderboard](leaderboard.md) uses it.

### Tasks with a scan

Some tasks put many objects in front of the robot, such as a packed cabinet. One object in the chute can't show whether the robot chose it. So the robot scans
each object that it means to deliver. It holds the object against its own reader, the reader quadrant or the reader insert, and then drops it into the chute.

| What MÖBIUS saw | How it counts |
|---|---|
| A scan, and then the same object's tag in the chute | `delivered` |
| An object in the chute with no scan before it in this trial | `fallen` |

| Task | What the result shows |
|---|---|
| Pack | `density`, which is the volume of the objects inside divided by the space inside, and `fallen` |
| Find | Whether the named object was `delivered`, and `fallen` |
| Unpack | `delivered` out of all the objects, and `fallen` |

```json
{ "task": "cabinet-find", "outcome": "success", "delivered": 1, "fallen": 2, "wanted": "square-block-04" }
```

- **A scan gives no answer.** The robot learns facts about the object only if `may_use` has `ask`.
- **A scanned object that isn't the named one** makes the outcome `wrong_object` once it goes down the chute.
- **`fallen` never hides.** The result shows it beside the outcome, so a robot that finds its object by emptying the shelf doesn't look as good as one that reaches past the others.
- **A packing list sets the start.** It holds each object's shape, size and place, and the object to find. The same seed gives the same list, so every lab packs the same cabinet.
- **You scan each object as you pack it,** in the list's order. That ties each tag to its place on the list.

The example's numbers are invented. The cabinet is in CAD, and nobody has built one.

**The log is one file with one event on each line.** It holds every event above, so anyone can work out the score again. It also records the
experiment file, the API's version and everything the robot used.

## What may the robot use?

**The sensors keep the score, so the experiment says what the robot may see.** `may_use` decides it. Every robot gets the ready, moving and fault
signals, whatever the setting.

| Setting | What the robot gets |
|---|---|
| `task` | The task, the object and the instruction. This is the default. |
| `camera` | The overhead camera as well. It is off unless the experiment asks for it. |
| `events` | Gates and tags as they happen, so the robot knows which object is coming. It doesn't get the part's number. |
| `table` | Calls that [turn the table](turntable-api.md) |
| `belts` | Calls that change the belts' speed or stop them |
| `ask` | Facts about the part that it holds against the robot's own reader |

The log keeps the setting beside the score, and two runs compare fairly only when it matches. Your experiment key always sees everything, so you can
watch the camera during any run.

## Let the robot control the belts

MÖBIUS normally runs the belts by itself. An experiment can hand them to the robot with `may_use = ["task", "belts"]`.

```python
belts = cell.belts
belts.speed(25)            # slow the loop to 25 mm/s while a part comes close
belts.stop()               # stop it for the pick
pick(trial.object)
belts.speed(50)            # run again
```

| Call | Request | What it does |
|---|---|---|
| `belts.state()` | `GET /belts` | Gives the speed of the loop now, and the speed it is heading for |
| `belts.speed(mm_s)` | `POST /belts` | Sets the speed of the whole loop |
| `belts.stop()` | `POST /belts` | Stops the loop. It is the same as a speed of 0. |

- **All four belts change together.** If one belt stopped alone, the parts behind it would pile up at its corner.
- **The experiment file sets the top speed.** The loop starts at `rest_mm_s`, and the robot can ask for anything from 0 up to that.
- **The slower robot wins.** With a robot on each side, the loop runs at the lower of the two speeds.
- **MÖBIUS can still stop the belts.** A fault, a pause or the red button comes first, and the answer is then 409 with the reason.
- **The log keeps every change.** A `belts` event holds the new speed and who asked for it.

A policy that stops the belts for every pick has an easier task, so `may_use` is part of the test's code.

## Let the robot ask about a part

Two parts can look the same and still belong in different places. An NFC reader on the turntable or in the optional tabletop lets the robot find out, if the experiment allows it with
`may_use = ["task", "ask"]`. The robot holds the part against the reader and asks.

```python
facts = cell.reader.ask()          # None if no part is at the reader
if facts:
    place(part, facts["goes_to"])
```

```json
{ "goes_to": "lid-quadrant", "handle_with": "care" }
```

- **The experiment file says what each part is.** It lists the facts for every tagged part, and the robot gets only those.
- **The robot never sees the tag's own number,** so it can't learn the answers by heart from one run to the next.
- **Asking costs time.** The trial's clock keeps running, and the log holds an `asked` event for every question.

This sets how much the robot knows. It can be told everything, it can ask, or it can get the task alone. The reader is in design, and nobody has tested it yet.

## When something goes wrong

| Case | What happens |
|---|---|
| Your program loses the connection | The trial goes on until its time limit. Connect again and ask for the events you missed. |
| A part jams | The signal becomes `fault`, the light flashes red and the belts stop. A person clears it and presses resume on MÖBIUS. |
| A call isn't allowed | The answer is 403, with the setting that would allow it. |
| A call comes at the wrong time | The answer is 409, with the reason, such as `deck_is_moving`. |

**One clock times everything.** Every event and picture carries MÖBIUS's own time. `GET /time` gives that clock, so you can line up your robot's
log.

## Planned later

- **A ROS 2 bridge,** once the basics work. Cameras, signals and events map well to topics, and the bridge can sit on top of this API.
- **Part positions from the camera.** Nobody has written the software that finds parts in the picture. It would add a `parts` call.

## Still to decide

1. **The time limit.** The draft uses 60 seconds for each trial.
2. **How early `moving` comes.** The draft uses 2 seconds.
3. **How long a trial takes to close.** The draft uses 2 seconds for a falling part and 5 for one that the robot still holds.
4. **How late a part may be** before it counts as missing. [The parts page](parts-api.md#still-to-decide) uses one and a half laps of the belts.
