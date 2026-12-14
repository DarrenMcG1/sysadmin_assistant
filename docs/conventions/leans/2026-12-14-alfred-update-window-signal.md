# 2026-12-14: what marks Alfred's update window

Record: Session 525, building the row under Session 524 in `tasks.md`.
Written before asking.

## What the measurement found

- Alfred's `scripts/live-update` (live folder at `85c17f7f`) still
  pauses three timers while a backend change deploys:
  `alfred-evaluate.timer`, `alfred-evaluate-frequent.timer`,
  `alfred-career-mail.timer` (its `ONESHOT_TIMERS`).
- Since 2026-12-05 03:34 (where the user journal starts),
  `alfred-evaluate.timer` was stopped and started 27 times: 3 overnight
  shutdowns and 24 deploy pauses of 2 to 6 s. `alfred-live.service`'s
  journal shows only one of the 24 (2026-12-05 16:00).
- The other 23 are by-hand runs: Alfred's `CLAUDE.md` tells its
  sessions to run the live folder's `scripts/live-update` after a merge
  (their ADR-0055, amended 2026-12-02).
- `sysadmin.alerts` since 2026-12-02: one incident, three criticals
  (`alfred-evaluate-timer`, `alfred-evaluate-frequent-timer`,
  `alfred-career-mail-timer`) at 2026-12-12 15:24:47, resolved 15:29:52.
  It was a by-hand run (Alfred's handoff: "`scripts/live-update` moved
  prod at 15:24"); `alfred-live.service` had finished at 15:15:05.
- So the row's signal, "while `alfred-live.service` is active", would
  have excused 0 of the 1 incident. Session 524's question said "No
  false alert from it yet"; that was wrong by this one.
- Every run, by hand or by the unit, holds an flock on
  `~/.local/state/alfred/live-update.lock` for its whole length;
  `/proc/locks` shows it without taking it.
- estate-manager's `live-update` stops no timers and has no lock, so the
  population is Alfred alone.

## Q1: what marks the update window

Question, as asked: "Alfred's update deploys by hand far more than
through its unit: of 24 timer pauses since 5 Dec, 23 were by-hand
`live-update` runs, and the one false alert (three criticals, 12 Dec
15:24) was one of them. The row says to hold while alfred-live.service
is active, which would have caught none. What should mark the window?"

Options, in the order shown (drawn with `shuf`), each with its
description as shown:

1. **The script's lock file**: "Hold while any live-update run holds
   its lock file (~/.local/state/alfred/live-update.lock), read from
   /proc/locks without taking it. Catches by-hand and unit runs. Leans
   on a file Alfred has not published, so I file at Alfred first."
2. **Re-read before critical**: "No updater at all: on an inactive
   timer, read it again about 15 s later and raise only if still
   inactive. Covers any 2–6 s pause from anyone, but gives no hold on
   the alfred auto-restart, which the row asked for."
3. **Alfred deploys through the unit**: "Ask Alfred to have its
   sessions start alfred-live.service instead of running the script,
   then build the row as written. This build waits on Alfred."
4. **Updater unit only**: "Build the row as written: hold while
   alfred-live.service is active. Would have caught 0 of the 1 false
   alert so far."

Session's lean: 1, the script's lock file. Why: it is the only signal
that was present at the one incident and needs no change in Alfred;
the read is passive, and the timer excuse still escalates to a warning
if a run hangs with the timers stopped, through the existing degraded
streak.
Lean at: 1 of 4 (drawn with shuf).

His pick: 3, Alfred deploys through the unit.
His reason, asked before the lean was told: "One deploy path" (one of
three reasons offered in the dialog; the others were "Keep Alfred's
state private" and "Simplest here").
Result: disagree.

What followed: the ask filed at Alfred the same sitting,
`1900f73d-829e-43e5-bc88-bf541480e60b`. The hold on
`alfred-live.service` was built in the same sitting rather than after
Alfred's answer, because the code does not depend on it: it holds for
deploys through the unit at once and for by-hand ones once Alfred
switches.
