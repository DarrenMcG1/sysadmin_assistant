# Handoff — 2026-12-31 (Session 581)

## Next action

Nothing is startable: every open row waits on its trigger, and the dates are under Scheduled action. *(For: none, until 2027-01-04)*

## Scheduled action

- 2027-01-04: read the three weekly reviews written that morning and check
  each ends at its figures, or is one line (`GET /api/sysadmin/review`,
  `/api/logs/review`, `/api/files/review`). The health review is written
  at 05:45, inside the night, so it must not name
  `estate-manager-sessions-timer` as stopped.
- 2027-01-04: ask the owner whether the sweep-witness pick held up
  (`docs/conventions/option-trial.md`, the first row).
- 2027-01-07: ask the owner whether the first pick after the freeze
  held up (`docs/conventions/option-trial.md`, the second row).
- 2027-01-12: ask the owner whether the Steam drop-in pick held up
  (`docs/conventions/option-trial.md`, the third row).
- 2027-01-13: ask the owner whether the journal flood detector pick
  held up (`docs/conventions/option-trial.md`, the fourth row).
- 2027-01-13: ask the owner whether the true duplicate figures pick
  held up (`docs/conventions/option-trial.md`, the fifth row).
- 2027-01-13: ask the owner whether the duplicate group count pick
  held up (`docs/conventions/option-trial.md`, the sixth row).
- 2027-01-14: ask the owner whether the Alfred update window pick
  held up (`docs/conventions/option-trial.md`, the seventh row).
- 2027-01-14: ask the owner whether the Alfred update window signal
  pick held up (`docs/conventions/option-trial.md`, the eighth row).
- 2027-01-14: ask the owner whether the sixth work pick held up
  (`docs/conventions/option-trial.md`, the ninth row).
- 2027-01-14: ask the owner whether the seventh work pick held up
  (`docs/conventions/option-trial.md`, the tenth row).
- 2027-01-15: ask the owner whether the eighth work pick held up
  (`docs/conventions/option-trial.md`, the eleventh row).
- 2027-01-15: ask the owner whether the ninth work pick held up
  (`docs/conventions/option-trial.md`, the twelfth row).
- 2027-01-15: ask the owner whether the tenth work pick held up
  (`docs/conventions/option-trial.md`, the thirteenth row).
- 2027-01-15: ask the owner whether the eleventh work pick held up
  (`docs/conventions/option-trial.md`, the fourteenth row).
- 2027-01-16: ask the owner whether the twelfth work pick held up
  (`docs/conventions/option-trial.md`, the fifteenth row).
- 2027-01-07 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-01-25: ask the owner whether GitHub has answered the request sent
  2026-12-24 (its row in `tasks.md` says what follows either answer).
- 2027-01-25: ask the owner whether the weekly reviews' prose pick held
  up (`docs/conventions/option-trial.md`, the sixteenth row).
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 581: four faults from the every-line audit, fixed

Opened on estate message `54678dc9-180c-445c-8dd9-a8d85e3cf855`, from
estate-auditor: the owner's ruling of 2026-12-31 on its audit BP. Each
fault was made to happen by a failing test first.

- **`0e44724`**: the briefing's Overnight Logs count starts at yesterday's
  06:00, so the 08:00 page covers 26 hours and holds the night.
- **Fork**: always yesterday's hour. Rejected: the audit's suggestion, a
  day further back only when the last boundary is under 12 hours old,
  because an evening pull would lose the night again.
- **`4352653`**: the tray icon shows the worse of services and alerts.
- **`bdb89bd`**: the old-downloads step names the Trash mode, and says
  emptying the Trash deletes everything in it. The scan leaves out build
  folders git tracks and anything under `fvm`: 36 listed became 21, the
  total still 40.1 GB. The advice says to check each folder.
- **Limit**: `ImbaBots/build`, the exported game, is still on that list,
  because git ignores it. "Check each" is all that covers it.
- **If git fails part-way**, the folder is left off the list and the scan
  goes on; a test holds it.
- **`SNAG-AUDIT-001`**: the other 65 faults and 22 of the bug review's, in
  one entry that points at the audit's list.
- **Announced** to planning-manager, alfred and estate-manager, thread
  `d223d374-36c4-4142-a3ee-ff87af07d09a`: no key changed, only the span.
- **Alfred closed our message** `3bfe5e48-750f-4783-9e00-e1890bc7ccc8`: it
  notes the Telegram check's removal, nothing owed.
- **Load**: the morning figure and the icon now mean what they say; one
  snag entry added, read only when a session works in that code.
- **Merged as pull request #161 (`3817c28`), live at 21:43:19 UTC.** Read
  there: the log count starts at 30 December 06:00, both advice lines read
  as fixed, and the scan of 21:47 lists 21 folders, none of the 15 wrong
  ones. The icon was not seen red: no critical alert is open.
- **Next action**: unchanged, none. This work moved no aim.
- Session 565's entry left this file; git keeps it.

## Session 580: Alfred's Telegram bot is no longer watched

Opened on estate message `e195fcce-9706-45fd-83b8-7751aba27ada`, from
alfred: the bot goes off on 2027-01-09 (their ADR-0323), and the check
would have alerted when it stopped.

- **`bff232a`, `19ec86c`**: the `alfred-telegram` entry in
  `services.yaml` is gone, and with it `tests/test_alfred_telegram_wiring.py`,
  which required the entry while the bot's token file exists. The file
  still exists until the day.
- **Fork**: removed now, as asked. Rejected: `monitor: false` until the
  day, an entry somebody would have to remember to delete.
- **Accepted by Alfred**: a bot fault before 9 January is reported by
  nothing.
- **Kept**: `read_through`, which `alfred-bus` still uses.
- **Load**: one check fewer, and nothing to remember on the day.
- **Merged as pull request #159 (`1348463`), live at 17:41:40 UTC**: 61
  services watched where there were 62. Alfred was told in message
  `3bfe5e48-750f-4783-9e00-e1890bc7ccc8`.
- **Next action**: unchanged, none. This work moved no aim.
- Session 564's entry left this file; git keeps it.

## Session 579: three small faults noted, none fixed

Opened on estate message `71b5cf34-b26d-4e56-97c4-a830534662d9`, from
estate-auditor: the owner's ruling of 2026-12-31 to put three faults on
the snag list and fix none now. Each was made to happen first.

- **`SNAG-SVC-016`**: a reboot after a daily or weekly job fails closes
  its alert as recovered. Driven on a real throwaway timer; the boot was
  stood in for by unloading and reloading its units.
- **`SNAG-SYSD-014`**: the live update counts a tray that crashed and was
  given up on as restarted.
- **`SNAG-SYSD-015`**: a live-update retry restarts the daemon again when
  only another step failed.
- **The drives are not kept as tests**: a test that passes while a fault
  stands would have to be turned round by its fix. Each entry says how it
  was driven.
- **`tasks.md`**: Session 578's finished section is removed, under the
  estate's rule announced today (thread
  `6364bfd7-87a8-46ac-a913-cc23421e719b`). Session 496's stays, because
  `CLAUDE.md` points at it.
- **Next action**: unchanged, none. All 35 open snags are marked decided,
  delegated or blocked. This work moved no aim.
- Session 563's entry left this file; git keeps it.

## Session 578: the failed-timer advice stays up while the job runs again

Opened on the Next action, `SNAG-SVC-015`, now closed.

- **`2449592`, `d59ebc5`**: the check stores a pointer,
  `failed_run_seen_at`, to the poll that saw a run fail. The advice row
  now follows it, so it stays up while the next run is under way and says
  the job is running again.
- **Fork**: the check's pointer. Rejected: having the advice work out for
  itself which poll saw a finished run, a second copy of the check's rule.
- **If it stops part-way**, nothing is lost: the route stores nothing and
  reads the stored checks afresh.
- **Driven** through the database: a failure stored, the check's pointer
  read back, the row served. Three mutations each went red. No declared
  timer has met it live yet.
- **Limit**: a poll that cannot read the stored checks stores no pointer,
  so the row goes until the next poll.
- **Load**: nothing added to remember; the row naming the journal command
  is there whenever the alert is.
- **Merged as pull request #156 (`952e2d7`), live at 09:23:04 UTC.**
- **Next action**: none. The 32 open snags are marked decided, delegated
  or blocked; the tasks left wait on a trigger, and the ideas on the
  owner's reading of 2027-02-01. This work moved no aim.
- Session 562's entry left this file; git keeps it.

## Session 577: a failed timer keeps its alert while it runs again

Opened on the Next action, `SNAG-SVC-014`, now closed.

- **`56bfe58`, `b3611d5`**: while a timer's job is running, the check
  keeps the verdict of its last finished run, read from the stored
  checks. The reply watch, failing on a closed Proton Bridge, is one
  alert and not one per run.
- **Fork**: the stored checks. Rejected: a verdict held in memory, which a
  daemon restart during a run would lose and read as a recovery; and
  resolving only after two `ok` polls, which a 15-minute run outlasts.
- **If it stops part-way**: the next poll reads the same stored row. A
  failed read is `error`, which neither closes the alert nor pages.
- **Driven** on a real throwaway timer that sleeps 4 s and exits 1. The
  reply watch itself has not failed this way yet.
- **Found, not fixed**: `SNAG-SVC-015`. The advice route judges the newest
  check for itself, so its row still goes during each run.
- **Estate message `a6896b45-0713-4209-8e75-a5b179e17f31`** from
  go-to-market said its change was live early and the comment could be
  reworded. Session 576 had done that in `ffcc409`; recorded done.
- **Load**: takes repeat pages for one fault off the owner; adds nothing.
- **Merged as pull request #154 (`90400d2`), live at 21:56:23 UTC.**
- **Next action**: the new snag, small and ready to start. It moves no aim.
- Session 561's entry left this file; git keeps it.

## Session 576: the reply watch fails after 24 hours unchecked

Opened on estate message `7ad34e9e-6d80-448a-8b60-ec9c96221a2a` from
go-to-market, now done.

- **`ffcc409`**: the comment on `go-to-market-watch-replies-timer` in
  `services.yaml` says a closed Proton Bridge is no failure for 24 hours,
  and exits 1 after that. It no longer claims a desktop notification.
- **Sooner than the message said**: it expected the merge about
  2027-01-12. The owner's account merged go-to-market's pull request #12
  at 21:04:14 UTC on 2026-12-30, and the job ran at 21:04:24, exit 0, and
  recorded a check for both ideas.
- **Fork**: the rule is stated. Rejected: a bare pointer to the unit's
  own comment, which would never go stale but leaves a reader of a red
  row without the reason.
- **Found, not fixed**: `SNAG-SVC-014`. While a failing run waits for
  Bridge, the check reads `ok`, so one fault can page every two hours.
- **Load**: nothing added to remember. The snag, until it is fixed, adds
  repeat pages if Bridge stays closed for a day.
- **Merged as pull request #152 (`e8adbb3`), live at 21:11:44 UTC.**
- **Next action**: the snag, the only open row a session can start.
- Session 560's entry left this file; git keeps it.

## Session 575: two comments stop naming a retired GPU profile

Opened on estate message `5a6e2f92-7c63-45bf-9d57-e0dd636b0b4d`: the
estate's weekly project review takes no GPU lease any more, so its
`estate-review` profile is gone. It asked nothing and named two comments.

- **`eb65036`**: both gave that profile as the example of a lease that
  stops nothing. They now describe the case, an empty `stop` list.
- **Fork**: no example. Rejected: naming `imbabots-concepts`, which
  declares an empty list today and could be retired the same way.
- **Left as they are**: the profile's name in settled snags, the archive
  and the movement log, which record what was true on their dates.
- **No behaviour changed**, so there is no run to stop part-way.
- **Load**: nothing added to remember, and nothing taken off.
- **Merged as pull request #150 (`4343669`), live at 08:19:19 UTC.** The
  message is closed, not recorded done: the estate refuses a done on one
  marked for information.
- **Alfred closed `1675f94c-40a7-4558-9bf2-5d39c2031105`**, Session 569's
  notice of the reviews' new openings, with nothing to change: its
  2026-12-28 digest stored all three with them.
- **Next action**: none, as Session 574 found; no row has been added.
- Session 559's entry left this file; git keeps it.

## Session 574: a full USB stick never pages the phone

Opened on the Next action, Session 572's row, now ticked. **Decided: it
should not.**

- **Why**: `critical` is the rung published for the phone, for what stops
  the box. A full stick stops nothing here.
- **`1c81735`**: a drive under `/run/media` stays at `warning` however
  full it gets. `/`, `/efi` and anything mounted elsewhere still page.
- **Fork**: capped at `warning`. Rejected: no alert at all, because a copy
  nobody is watching can fill a drive too.
- **Fork**: the mount path. Rejected: the kernel's removable flag, which
  is 0 on many USB SSDs and needs a second read.
- **If a run stops part-way**, nothing is lost: the check stores no state
  and judges afresh every five minutes.
- **Load**: it takes a false page off the phone and adds nothing to
  remember. A stick over 80 % still raises one desktop warning.
- **Merged as pull request #148 (`37c1e29`), live at 10:36:02 UTC.** The
  live folder's code, driven at 92.8 %, gave `warning` for the stick and
  `critical` for `/`. No real stick has been filled since.
- **Next action**: none. All 32 open snags are marked decided, delegated
  or blocked, and the tasks and ideas left wait on a trigger or on the
  owner's reading of 2027-02-01.
- Session 558's entry left this file; git keeps it.

## Session 573: dotfiles' new hourly timer is watched

Opened on the Next action, Session 572's row, now ticked.

- **`2317a70`**: `dotfiles-vault-timer` in `services.yaml`, in
  `dotfiles-memory-timer`'s shape. A failed run opens a `critical`.
- **Fork**: no `log:` block. Rejected: a `warning` filter on its journal,
  which would store nothing, as every line is written at priority 6.
- **This file and `services.yaml` are public**: dotfiles asked that the
  timer be described only as copying a chosen list of documents, one way,
  on this machine.
- **Load**: it takes off noticing that the copy has stopped, and adds
  nothing to remember.
- **Driven** through the daemon's own check: the live timer read `ok`, a
  forged failed run `critical`. No real failure has been seen.
- **Merged as pull request #146 (`623615f`), live at 00:21:00 UTC.** The
  daemon's check at 00:26:00 read it `ok`. Estate message
  `e5245a56-d461-4e71-9686-461373f3e094` is recorded done.
- **The USB stick's `critical` closed on its own** at 00:14 UTC, the stick
  no longer mounted.
- **Next action**: picked by the session, the one open row that can start
  now. Nothing in the roadmap files waits on the owner today.
- Session 557's entry left this file; git keeps it.

## Session 572: an idle nudge rises with the estate

Opened on the Next action, Session 438's row. **Decided: it must rise.**

- **Why**: the estate means `info` at 7 days as the quiet step and
  `warning` at 14 as the first that speaks. The judge refused every rise
  on an open row, so a project was heard only if its row happened to open
  late: 13 of 35 quiet rows stood past 14 days unsaid, 8 opened loud.
- **`b57b766`, `ca28fc9`**: a rise closes the quiet row and raises a loud
  one. `58dfcb8` holds the reasoning (`docs/design/estate.md`).
- **Fork**: nudge rows only. Rejected: every row this judge owns, because
  a port's quiet rating comes from a sweep up to six hours old and can
  wobble, and each rise would notify.
- **Fork**: the rise. Rejected: leaving it and calling the estate's rating
  the record, which keeps the oldest stalled work the quietest.
- **If a run fails part-way**, both writes roll back together and the next
  hourly run tries again.
- **Load**: it takes off noticing that a stated next step has stalled. It
  adds a notification at 14 days and one a day until the step moves, five
  projects at most. To hear less, lengthen the estate's gap.
- **Merged as pull request #144 (`c8d0e1d`), live at 23:59:32 UTC on
  2026-12-28.** The first run, at 00:00:32, closed venture-assistant's
  `info` row and opened `warning`. The desktop toast was not watched.
- **Close notes read**: alfred, nothing to do on
  `b08adfd9-8127-4b2a-aaed-091b231bf4f6`; estate-manager logged
  `d3fdd6d2-6545-497d-b20e-19d1263082c0` as its own Session 708 task, to
  retire the `sysadmin-review` profile.
- **Logged**: estate message `e5245a56-d461-4e71-9686-461373f3e094`, now
  the Next action. A USB stick raising `critical` is a row in `tasks.md`.
- Sessions 555 and 556 left this file; git keeps them.

## Session 571: a daytime timer is not stopped at night

Opened on the Next action, `SNAG-SVC-013`, now closed.

- **`303c343`, `5bfb923`**: the timer check stores systemd's next run as a
  UTC instant, and the advice calls a timer late only once that has passed.
- **`20465dd`**: a stopped timer now opens the weekly health review. The
  snag asked for that to be decided again; no alert says it.
- **Fork**: a second read of the timer. Rejected: one read in the new
  rendering, which would count as a false run on every timer, and parsing
  the stored local clock, ambiguous when the clocks go back.
- **Fork**: the reader already in the code. Rejected: a new function in
  `sysadmin/monitor/systemd.py`, written first and removed. It was not
  needed, and that file is on the enforced list, so it would have waited
  on the owner's merge.
- **If the second read fails**, the key is absent and the old rule speaks
  until the next check, five minutes on.
- **Load**: it takes one false line a night off the advice, and adds a
  line to the Monday review only when a timer has stopped.
- **Driven**: 30 days of stored checks replayed on 26 timers gave 1,823
  false readings under the old rule and none under the new.
- **Merged as pull request #142 (`a853dca`), live at 11:05:57 UTC.** The
  live route has not been read at night yet; 2027-01-04's reading is that.
- **Next action**: picked by the session. No open snag is owed work, and
  that row has a live case. Nothing in the roadmap files waits on the
  owner today.
- Session 554's entry left this file; git keeps it.

## Session 570: the weekly reviews end at their figures

Opened on the Next action, the owner's pick, which was to drop the model's
prose. No reason given; the session had leaned the same way.

- **`1f4a904`**: the model client, its prompts, the word limit, the GPU
  lease and their settings are deleted, about 6,000 lines with their tests.
  `gpu_pci_slot` is a top-level key now, because the resource collector and
  the VRAM check still read it.
- **What decided it in the evidence**: that morning's health prose said no
  new faults over figures that said 14.
- **Fork**: `llm_used` and `model_used` stay on the tables and responses,
  false and null on new reviews. Rejected: a migration to drop them, since
  37 stored log and health reviews carry them and two contracts would move.
- **Fork**: the old digest's "Recommended" lines went too. The pick was a
  page that ends at its figures, and the opening already names what matters.
- **Closed with it**: `SNAG-GPU-003`, `SNAG-LOG-012` and `SNAG-SYSD-009`,
  whose cause was the model. **Opened**: `SNAG-DOCS-036`, three sentences
  in two files that wait on the owner's merge.
- **Load**: it takes two paragraphs a week, one of them wrong, off the
  owner's reading, and adds nothing to remember.
- **Driven** against the live tables with nothing stored: all three pages end
  at their figures. The stored reviews are this morning's, with prose, until
  Monday 2027-01-04.
- **The scheduled reading of the first reviews in the new shape is done**:
  health and logs opened with `Needs you:`, disk was one line.
- **Told**: estate-manager, whose `sysadmin-review` profile has no requester
  left (`d3fdd6d2-6545-497d-b20e-19d1263082c0`), and Alfred
  (`b08adfd9-8127-4b2a-aaed-091b231bf4f6`).
- **Merged as pull request #140 (`83b176a`), live at 10:38:42 UTC.**
- **Next action**: picked by the session, the newest open snag. Nothing in
  the roadmap files waits on the owner today.
- Session 553's entry left this file; git keeps it.

## Session 569: the weekly reviews open with what needs the owner

Opened on the Next action, planning-manager's message
`a01cc129-cc1f-4475-8771-007ce4d1f7a1`, now done.

- **`8e5a790`, `8177d68`, `b4bf714`**: the log, disk and health reviews open
  with `Needs you:` lines. A week with none is stored as one line and the
  model is not asked. A week that mostly went unread is not called quiet.
- **What counts**: errors, new or growing (logs); alerts open now and
  services graded failing (health); a threshold crossed or close (disk).
- **Fork**: those rules, not Tier 2's `risk` and `unreliable` rungs, which
  every stored week held, so no week would ever have been quiet.
- **Fork**: the model is no longer asked what to look at first. Driven live
  it ranked three warnings above the errors the page opened with.
- **Load**: it takes finding the point of three pages off the owner's mind
  and adds nothing to remember.
- **Driven** live on all three with nothing stored: disk was a quiet week,
  logs had three lines, health three. The health review's own prose was not
  seen under its new prompt, because the card was busy both times.
- **Merged as pull request #138 (`a0179c1`), live at 23:40:06 UTC.** Alfred,
  which shows the text, was told in `1675f94c-40a7-4558-9bf2-5d39c2031105`.
- **The deploy opened one warning**, `Estate scan could not reach sources`:
  the estate's 23:40 scan met the daemon restarting. Its 23:50 scan was
  clean, so the row should close at the next check, and STATUS.md's count
  of 4 leaves it out.
- **Found, not worked**: `SNAG-SVC-013`, a daytime timer read as stopped
  every night.
- **Waiting on the owner**: whether the model's prose stays, a row in
  `tasks.md`. Default meanwhile: it stays.
- Session 552's entry left this file; git keeps it.

## Session 568: two estate messages logged

Opened on the Next action, estate-auditor's message. Docs only.

- **`24f9d189-64e9-4638-80d6-44f34e0a0d85`** (estate-auditor) is on the
  2027-02-01 row in `tasks.md`: six ideas it thinks droppable. Five were
  already on that row from audit J; the sixth is the housekeeping left
  from the `~/projects` reorganisation. No idea was dropped or edited.
- **`a01cc129-cc1f-4475-8771-007ce4d1f7a1`** (planning-manager, new
  tonight) is a row of its own: shorter weekly reviews. Not designed or
  started.
- **Fork**: both logged in one sweep. Rejected: leaving the second for
  another session, which would open on nothing but logging it.
- **Next action**: picked by the session, the new row, because the owner's
  own words are behind it. Nothing in the roadmap files waits on the owner
  today.
- Session 551's entry left this file; git keeps it.

## Session 567: an Alfred restart is one alert, not three

Opened on the Next action, `SNAG-SVC-012`, now closed.

- **`81df9b0`**: `alfred-bus` and `alfred-telegram` declare
  `read_through: alfred`. While the backend's URL gives no 200 their check
  records `error`, "not read", and only the `alfred` entry alerts.
- **Fork**: that, not `updated_by` on the two entries, which covers a deploy
  and leaves a real backend outage as three rows.
- **Fork**: `error`, not `skipped`, under which the sweep would close a bus
  fault nobody saw clear.
- **Load**: it takes two repeated toasts off a backend outage and adds
  nothing to remember; a new entry sharing a polled URL without the key
  fails a test.
- **Limits**: a 200 slower than five seconds still counts on all three. The
  daemon itself has not yet met a restart.
- **Merged as pull request #135 (`4fc6cdf`), live at 22:51:55 UTC.** The
  first check after it, at 22:56:55, read all three entries `ok`.
- **Next action**: picked by the session. No open snag is owed work and
  nothing in the roadmap files waits on the owner today.
- Session 550's entry left this file; git keeps it.

## Session 566: STATUS.md's opening block matches the box

Opened on the Next action, the row in `tasks.md`, now ticked. Docs only.

- **5 unresolved alerts**, where the block said 7: `llama-server
  degraded`, three idle nudges, and learning-manager's scheduled session
  that ended at 20:00 UTC with a call refused. The last nudge and that
  row opened at 20:16, during the session. `check-ops-claims.sh` exits 0.
- **Fork**: the disk, Steam and failed-session accounts, all of closed
  rows, moved unedited to
  `docs/roadmap/archive/status_opening_block_2026-12-27.md`. Rejected:
  updating them in place, since the block is for what is true now.
- **`llama-server degraded` has been open six days**, where no earlier
  one lasted much over a day: 1.0 GiB of `alfred-inference.service`'s
  VRAM is still in system memory. It still answers. Not restarted, because
  the unit is Alfred's; a restart or the next boot is the check's remedy.
- **Still not logged**: estate-auditor's message
  `24f9d189-64e9-4638-80d6-44f34e0a0d85`, left for a sweep.
- **Next action**: picked by the session, the newest open snag and one
  that puts false criticals in front of the owner.
- Session 549's entry left this file; git keeps it.

## Scheduled housekeeping run, 2026-12-27

Started by estate-manager's launcher without the owner, on
`scheduled/2026-12-27-6928b63d`; brought the standard set up to date
with the tree. Docs only; the Next action above is unchanged, its snag
still open and no code for it in the tree.

- **The launcher's venv passes as built**, which closes the row the run
  of 2026-12-19 opened: Python 3.12.12, nothing installed by hand, and
  the `not box` half gave 4,742 passed and 2 skipped of 4,744. ruff and
  mypy are clean. The box half was not run: every file is Markdown.
- **Run in six parts at once**, by test file, each through
  `scripts/pytest-without-the-box.sh`: 3 min 48 s, nearly all of it
  `tests/test_snag_claims.py`.
- **Found, not worked**: `SNAG-TEST-028`. That file passes only whole
  and in order, because a fixture in it drops modules SQLAlchemy still
  remembers; two attempts to split it went red for that reason alone.
- **Corrected**: Session 525's ticked row removed from `tasks.md`, and
  the two pointers to it in `ideas.md`; that file's contracts path and
  token wording; `CLAUDE.md`'s two generated files, which do not exist,
  and the second reader of the credentials folder; README's environment
  sentence and its measured figures; the route count in `SNAG-API-006`.
- **Left, one row in `tasks.md`**: STATUS.md's opening block says 7
  unresolved alerts where the box has 5. The brief allowed only the six
  standard files.
- **Three closed messages of ours read**, nothing new owed:
  `c5b61541-b27f-42da-be7d-38a2b3c940d2` (the `trust` lines) was answered
  and acted on by Sessions 553 and 554,
  `e69cb4bd-50c6-4077-b791-870a2aba9be2` (the changed hashes) was recorded
  by Session 550, and `32515849-a2c7-40d4-a03a-4b55282809b0` (the setup
  step) is the row closed above. The inbox is empty.
- The run of 2026-12-19's entry left this file; git keeps it.
