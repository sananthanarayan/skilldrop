# Event planner

Event days that hold together: a run of show where no room or person is booked twice and every changeover has the time it needs, checked by a script and drawn before anyone prints it.

`/plugin install event-planner@skilldrop` · generated from [`main`](https://github.com/sananthanarayan/skilldrop) — do not edit.

## Start here: Get a checked running order from a day's agenda

Paste this into Claude Code:

```text
Build the run of show for our product launch day. The Main hall and Studio B are open 08:30 to 18:00, and each needs 15 minutes between sessions. Keynote with Ana, Main hall, 09:30 to 10:15. Panel with Ana, Raj and Mei, Main hall, 10:15 to 11:00. Pricing workshop with Ana, Studio B, 10:30 to 11:30. Customer demos with Raj, Studio B, 13:00 to 14:30. Check it for clashes and tell me what has to move.
```

- **Before you start:** The day's sessions with rooms, speakers and times
- **Before you start:** Python 3 on the machine, which the checking and drawing script runs on
- **How to tell it worked:** run-of-show replies with a table of time, room, item and who's needed, sorted by time, and says what it moved and why (Ana is in two rooms from 10:30, and the panel starts the minute the keynote ends), after a check that no room or person is booked twice and every changeover has its turnaround.
- **If nothing happens:** If run-of-show does not activate, ask for it by name ("use run-of-show"). If the day can't fit, say which session may move or shorten, and ask again.

## Loops

- `ship-a-draft`

## Skills

- `context-graph`
- `council-review`
- `output-hygiene`
- `run-of-show`

More: https://sananthanarayan.github.io/skilldrop/packs/event-planner/
