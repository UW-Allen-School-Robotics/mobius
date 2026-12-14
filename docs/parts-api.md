# Parts: enroll, count, disenroll

**This is a draft, version 0.1, to discuss.** Nothing here runs yet. It belongs to [the MÖBIUS API](api.md).

A MÖBIUS runs for hours with nobody beside it. So it has to know which parts it owns, notice when one goes missing, and tell a person.

![Enroll, census, disenroll, and the printed number](img/api-parts.png)

## Three names

| Name | Example | What it means |
|---|---|---|
| Object | `round-peg` | A design in the catalog, with the fingerprint of its exact shape |
| Part | `round-peg-07` | One printed copy of that design. The number is printed on it. |
| Tag | `04A2243B5C6180` | An NFC tag's own number, from its factory. Most parts hold two, so one of them usually faces a reader. |

**Enrolling ties the three together.** After that, people, the log and the messages all say `round-peg-07`, and nobody has to handle a tag's number.

## A part's life

| State | What it means | What happens if it turns up on a belt |
|---|---|---|
| `ready` | It is enrolled and fit to use | MÖBIUS expects it if it belongs to this run, and tells you if it doesn't |
| `lost` | It went missing, and nobody has found it yet | It becomes `ready` again, and MÖBIUS tells you |
| `disenrolled` | A person took it out of the pool | MÖBIUS asks you to take it off |

## Enroll a part

```python
part = cell.parts.enroll("round-peg", number=7, reader="corner_3")
print(part.id, part.tags)          # round-peg-07 ['04A2243B5C6180', '04B91F3B5C6181']
```

1. **Say what it is:** the design, and the number printed on the part.
2. **Hold it on the reader** and turn it slowly. The call waits until it has read every tag that the design lists.
3. **MÖBIUS writes the record,** and the part is `ready`.

```json
{ "id": "round-peg-07", "object": "round-peg", "number": 7, "state": "ready",
  "shape": "5b0c7e19a2d4", "tags": ["04A2243B5C6180", "04B91F3B5C6181"],
  "enrolled": "2027-02-01T10:12:00Z", "note": "PETG, batch 3",
  "passes": 0, "trials": 0, "successes": 0 }
```

MÖBIUS refuses in four cases, and the answer says why:

| Case | Answer |
|---|---|
| The number is already in use, or belonged to a disenrolled part | `number_taken` |
| A tag belongs to another part | `tag_taken`, with that part's name |
| It read fewer tags than the design lists within 30 seconds | `tags_missing`, with the number that it read |
| A run is going, and it isn't paused | `run_is_going` |

**The record keeps the shape's fingerprint.** If the design changes later, MÖBIUS knows that this part is the old shape. A run that needs the new shape then
refuses to start with it.

**A tag can't tell MÖBIUS the part's shape.** The person who enrolls it says what it is, so check the design and the number before you confirm.

## Count the parts

The census compares the parts that should be on the belts with the parts that MÖBIUS sees. It needs two sensors that already sit together at corner 3:

- **The tag reader gives names.** Every part on the belts passes it once in each lap.
- **The light beam gives a count.** It sees a part even when no tag reads.

```python
c = cell.census()
print(c.expected, c.seen, c.missing, c.strays)
```

```json
{ "lap": 212, "expected": 6, "seen": 5,
  "missing": [ { "part": "round-peg-07", "laps": 1.6, "last_seen": "corner_3", "time": "2027-02-03T14:06:58Z" } ],
  "strays": [] }
```

- **It counts in laps, not seconds.** One lap is about 2.1 m of belt. The belts may slow down or stop for a pick, and the census waits with them.
- **A part in the robot's hand isn't missing.** The count leaves out the trial's own part until the trial closes.
- **Every run starts with a census.** The belts go round one and a half times, and the run starts only when the right parts are there and nothing else is. The log
  then names each part, so the experiment file only has to say how many of each object it needs.

## What MÖBIUS tells you

| Code | What it saw | What it usually means | What the run does |
|---|---|---|---|
| `part_unread` | A part is one and a half laps late, and the count is right | Its tags face away, or one has failed | Goes on. After 3 laps it pauses. |
| `part_missing` | A part is one and a half laps late, and the count is one short | It fell off, it is stuck, or the robot still holds it | Pauses after this trial, and asks you |
| `part_stray` | Something is on the belt that doesn't belong to this run | See the next table | Pauses after this trial |
| `part_suspect` | One of a part's tags hasn't read for 50 laps, or the part fails far more often than its twins | It may be chipped or worn | Goes on |
| `part_found` | A lost part is back | Someone put it back, or it came loose | Nothing |

A stray comes with one of four reasons:

| Reason | What to do |
|---|---|
| `unknown` | Nobody has enrolled it. Enroll it, or take it off. |
| `disenrolled` | It is out of the pool. Take it off. |
| `other_run` | It is enrolled, and this run doesn't use it. Take it off. |
| `no_tag` | Something passes the beam in every lap, and no tag ever reads. Take it off and look at it. |

**A jam is still a fault.** If a beam stays blocked, the belts stop at once, as [the main page](api.md#fault-messages) says. The census finds what a beam
can't, such as a part on the floor.

**Dropping a part is the robot's mistake.** If the trial's own part goes missing, the trial keeps its result, and only then does the run pause. A void trial
would reward a robot that throws a part away.

**This also watches a robot that drives.** A mobile robot can pick a part on one side, drive round and do its task on the other. A success puts the part
back on the belts, and so does a drop onto them, and the reader then names it again. If the trial closes and the part doesn't come back, the robot most likely dropped it on the way. `part_missing` then tells you to
look along the route.

**`part_suspect` compares twins.** MÖBIUS compares a part only with other copies of the same shape, in the same task, and only after 20 trials each. The design is the same, so a
clear difference points to the copy.

### It reaches you

Every message names the part, says where it was last seen, and tells you what to do. It also carries a picture from the overhead camera.

```json
{ "n": 2210, "run": "2027-02-03-001", "trial": 57, "time": "2027-02-03T14:07:44.010Z",
  "kind": "warning", "data": { "code": "part_missing", "part": "round-peg-07", "object": "round-peg",
  "last_seen": "corner_3", "laps": 1.6, "picture": "/runs/2027-02-03-001/pictures/2210.jpg",
  "say": "Round peg 07 hasn't come back.",
  "do": "Look on the floor by the robot and in its hand, then under the turntable. Put it back on a belt." } }
```

Read these from the event stream, or let MÖBIUS send them to your lab's chat:

```toml
[notify]
webhook = "https://chat.example.org/hooks/robot-lab"
on = ["fault", "parts", "ended"]
```

### You can answer from your phone

A missing part doesn't have to end the night. MÖBIUS pauses after the trial, sends you a question with a picture, and goes on when you say so.

```json
{ "n": 2211, "run": "2027-02-03-001", "trial": 57, "time": "2027-02-03T14:07:44.020Z",
  "kind": "question", "data": { "id": "q-31", "about": "part_missing", "part": "round-peg-07",
  "say": "Round peg 07 is missing. One other round peg is still on the belts. Go on without it?",
  "answers": ["go_on", "wait", "end"], "picture": "/runs/2027-02-03-001/pictures/2211.jpg" } }
```

| Answer | What happens |
|---|---|
| `go_on` | MÖBIUS marks the part as `lost` and goes on with the copies that are left |
| `wait` | The run stays paused until someone comes to the machine |
| `end` | The run ends, and its trials so far stay in the log |

You can answer in your lab's chat, on the touchscreen or in code:

```python
for q in cell.questions():
    print(q.say)
    q.answer("go_on", by="your name")
```

**MÖBIUS checks the machine again before it goes on.** Your OK works only when all of these are true:

- The belts are clear, and no fault is open.
- Nobody has touched the machine since the pause. Once someone taps the touchscreen, only the touchscreen can start the run again.
- The question is still the newest one, so an old message can't start anything.

**Some things still need a person in the room.** Nobody can clear a jam, a stray part or the red button from a phone.

**The log keeps every answer,** with who gave it and when. Trials with a part missing are marked `short`. They don't count on the scoreboard, because the test says how many parts
ride the belts.

The experiment file sets what happens when nobody answers:

```toml
[census]
when_missing = "ask"       # or "go_on", which doesn't ask, or "wait", for a person at the machine
if_no_answer = "wait"      # or "go_on" or "end"
after_min = 30             # how long MÖBIUS waits for an answer
```

A run can only go on while at least one copy of the missing object is left.

**MÖBIUS calls out, and nothing calls in.** It opens the connection to your chat itself, so your lab doesn't have to open its network. Only the people on the lab's list can answer.

## Disenroll a part

Do this when a part is damaged or worn, so it leaves the working pool.

```python
cell.parts.disenroll("round-peg-07", reason="damaged", note="chipped edge")
```

- **Reasons** are `damaged`, `worn`, `tag_failed` and `other`.
- **MÖBIUS never forgets it.** The number and the tags stay tied to that part. If someone puts it back on a belt by mistake, MÖBIUS recognises it.
- **The number isn't used again,** so an old log always points to the right part.
- **`cell.parts.restore("round-peg-07")`** undoes a mistake.
- **During a run,** MÖBIUS pauses after the trial and asks for another copy. Enroll one or take a `ready` one, and the run goes on. The log keeps the swap.

## A number that people can see

Each part has its two-digit number printed into its top end. The numbers are in CAD for all eight objects, and nobody has printed one yet.

- **It is small and has the part's own colour.** The digits are 4 mm tall and 0.4 mm deep. A person can read them when they tilt the part to the light.
- **A line under the number shows which way is up,** so nobody reads 06 as 90.
- **It should be hard for a robot to see.** For the overhead camera, the number would be only about 8 pixels tall, with no change of colour. A wrist camera comes closer, so a test
  has to show what it can read.
- **It doesn't change the fit,** because it goes into the end and not into the sides.
- **Train and test with different copies** if you want to be sure that a policy doesn't learn the numbers.

Every copy needs its own number, so its print file differs in that one place. The catalog's files stay plain, so the test codes don't change.

## Every call

| Call | Request | What it does |
|---|---|---|
| `cell.parts.enroll(object, number, reader)` | `POST /parts` | Ties a design, a number and the tags together |
| `cell.parts.list(state="ready")` | `GET /parts` | Lists the parts |
| `cell.parts.get("round-peg-07")` | `GET /parts/round-peg-07` | Gives one part's record |
| `cell.parts.at("corner_3")` | `GET /readers/corner_3/part` | Says which part is on a reader. Use it when you find one on the floor. |
| `cell.parts.disenroll(id, reason)` | `POST /parts/{id}/disenroll` | Takes a part out of the pool |
| `cell.parts.restore(id)` | `POST /parts/{id}/restore` | Puts it back |
| `cell.parts.lost(id)` | `POST /parts/{id}/lost` | Says that nobody can find it. The run can then go on with another copy. |
| `cell.census()` | `GET /census` | Compares the parts expected with the parts seen |
| `cell.questions()`, `q.answer(...)` | `GET /questions`, `POST /questions/{id}` | Lists what MÖBIUS is asking, and answers it |

**Only the experiment key can use these.** The robot can't enroll or disenroll a part, and it never learns a part's number or its tags. With `may_use = ["task", "events"]`, it learns
only the object, such as `round-peg`.

**The list of parts belongs to the MÖBIUS,** and it stays from one run to the next. Each run's log keeps its own copy.

## Still to decide

1. **How late is missing?** The draft says one and a half laps. A test with real tags should set it, because it depends on how often a reader misses a part.
2. **Parts that touch.** The beam counts two touching parts as one. The test has to show whether both tags still read.
3. **What happens when nobody answers.** The draft keeps the run paused after 30 minutes.
4. **Which chat comes first.** The message and the answer need a small connector for each chat service.
5. **Finished pieces.** In the assembly task, two parts ride as one. The census then has to expect both tags and one count.
