# Handoff — 2026-12-28 (Session 571)

## Next action

Decide whether a nudge row must rise with the estate's rating: venture-assistant's is `info` here and `warning` there (`tasks.md`, Session 438's row). *(For: session)*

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

## Session 565: a push takes 2 min 19 s, its slow half run in parallel

Opened on the Next action, the row in `tasks.md`, now ticked.

- **`ed2a602`**: the push's `not box` half runs as eight pytest
  processes inside the one blind, 95 s where one piece took 451 s, both
  measured on a busy box. Its own push took 2 min 19 s, 42 s of it the
  box half, which a docs-only push skips. The new file is `tests/blind_parts.py`.
- **The floor is one test**, 71 s:
  `tests/test_config_defaults.py::TestEveryConfigLeafHasAReader::test_no_declared_leaf_is_unread`.
  More parts would not help; that test would have to be made faster.
- **Fork**: parts of our own. Rejected: `pytest-xdist`, which is not
  installed here, so it needs a download and a new dependency.
- **Fork**: the parts share a queue. Rejected: a fixed plan, which needs
  a list of durations that goes stale.
- **A part that dies, or a test not run exactly once, fails the push.**
  Three mutations of those checks each went red.
- **Order**: every test file passed alone, and
  `tests/test_config_defaults.py` also test by test and reversed.
- **Limits**: GitHub's CI still runs in one piece, and a push no longer
  leaves a `--lf` cache.
- **Not logged**: estate-auditor's message
  `24f9d189-64e9-4638-80d6-44f34e0a0d85`, six ideas it thinks droppable
  at the reading of 2027-02-01. Still open in the inbox for a sweep.
- **Next action**: picked by the session as the one open row that can
  start now; nothing in the roadmap files waits on the owner today.
- Session 548's entry left this file; git keeps it.

## Session 564: the slowest test file can be split

Opened on the Next action, `SNAG-TEST-028`, now closed.

- **`80e782b`**: the unheld-module tests take out and put back one entry
  of `sys.modules`, not the whole of it. Tests only.
- **Fork**: that, not importing the model modules before the copy, which
  would need a list kept in step with every new model.
- **Driven** in the blind half: whole, reversed, three shuffles, and all
  349 tests each in a process of its own. The 55 `box` tests passed
  reversed. The new test went red with the old fixture put back.
- **Not done**: the push still runs the half in one piece, so it is no
  faster yet. That is a change to the gate, with its own ways to fail
  quietly, so it is the Next action and a row in `tasks.md`.
- Session 547's entry left this file; git keeps it.

## Session 563: a rebuild in a deploy no longer pages the phone

Opened on the Next action, `SNAG-SVC-011`, now closed.

- **`334b536`**: a service that does not answer while its updater runs
  reads `degraded`, not `unreachable`. It covers `alfred` as well as
  `alfred-frontend`. A deploy that hangs warns on the third check and
  pages once the updater ends.
- **Still an outage at once**: a service already down before the deploy, a
  unit in `failed` or unreadable, a 5xx, or no updater running.
- **Fork**: excuse it as the timers are. Rejected: reading the service
  again after the updater ends, which would hold every other check for up
  to an hour. The price: a real outage beginning inside a deploy, its unit
  not `failed`, pages at the first check after it.
- **Limit**: the updater ends about 0.1 s before the frontend listens, so
  a check in that gap still pages.
- **Driven** against transient systemd units; the daemon itself has not
  yet met a rebuild.
- **Merged as pull request #130 (`e4ca7c9`), live at 11:15:11 UTC.** The
  first check after it, at 11:20:11, read both Alfred services `ok` and
  opened no alert.
- **Found, not worked**: `SNAG-SVC-012`, two false criticals on the desk
  when a check lands in Alfred's backend restart.
- **Close note read**: Alfred on
  `f66e9938-82eb-4eff-869e-cdd6ba8c80e2`, the `empty_dirs` correction:
  the key is named nowhere in its app code, nothing to change. No task
  waited on it.
- **Next action**: picked by the session because every push waits about
  7 min 40 s on the `not box` half, most of it that one file.
- Session 546's entry left this file; git keeps it.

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

## Session 562: Alfred deploys only through its unit

Opened on the Next action, Session 525's row in `tasks.md`, now ticked.
Docs only.

- **By hand: none.** Since 2026-12-15 20:54 UTC `alfred-live.service`
  paused each of the three timers 40 times (28 since 2026-12-19). The
  only other stops are two shutdowns. Every move of the live folder in
  its git reflog, 99 since 2026-12-19, is in the unit's journal too,
  which also covers deploys that pause no timer.
- **A check in a pause: none.** The 40 pauses came to 171 s, so about
  0.6 of a check was expected; the nearest came 9.6 s after one ended.
- **Fork**: the excuse was driven against real systemd units and the row
  closed. Rejected: keeping it open for a live row, which could take
  weeks and would teach nothing new; if the excuse fails live, a
  `critical` naming an Alfred timer says so.
- **Limit**: the drive called the check from the work folder; the daemon
  itself has still not met a pause.
- **Found, not worked**: `SNAG-SVC-011`, the frontend's rebuild paging
  as an outage, once since 2026-12-15. The old row noted it as seen.
- STATUS.md's deploy line moved to the 19:45:18 restart, Session 561's.
- **Next action**: that snag, picked by the session because it puts a
  false page on the phone; nothing in the roadmap files waits on the
  owner and can start now.
- Session 545's entry left this file; git keeps it.

## Session 561: a crashed launcher is excused only by its own row

Opened on the Next action, `SNAG-SVC-010`, now closed.

- **`3beb7ed`, `5d2a654`**: when the session launcher fails, a run row
  turns its critical down only if it was written between the timer's
  last trigger and the launcher's exit. A row written later says nothing
  about why the launcher failed, so the phone still hears of it.
- **Fork**: read the exit time here. Rejected: asking estate-manager to
  mark the rows its launcher ended, a change in two repositories for a
  fault never seen.
- **Fork**: the exit's whole second counts. Rejected: a strict bound,
  which would page twice when a launcher fails within a second.
- **If the exit time is empty or unread**, the critical stays; the check
  stores nothing, so the next poll starts afresh.
- **Limits**: a row written by another run during the launcher's own few
  seconds still excuses it. The case has never happened, so the witness
  is the tests.
- **Merged by the owner as pull request #126 (`c8c2c40`), live at
  19:45:18 UTC.** The first check after it, at 19:50:18, read the
  launcher's timer `ok` and opened no alert.
- **Next action**: picked by the session as the one open row whose
  second half can be read now; nothing in the roadmap files waits on the
  owner and can start now.
- Session 544's entry left this file; git keeps it.

## Session 560: the snag list opens on what is open

Opened on the Next action, the row at the top of `tasks.md`, now ticked.

- **`e54efcd`**: 152 entries that declare their own closure moved, unedited
  and in the same order, from "Open Issues" to a new "Settled Issues"
  section in `docs/roadmap/snag_list.md`. The 35 open ones stay. Both snag
  readers, this repository's and the estate's, read 237 entries and 35
  open before and after, and every entry's text compared equal.
- **Fork**: one file, a second section. Rejected: an archive file, which
  drops the entries from the estate's snag rows and breaks their links;
  and "Fixed Issues", whose table makes the estate's reader skip bullets.
- **Fork**: the heading says "Settled", not "Closed". Both readers skip a
  section headed with a closing word, and a next action naming a closed
  snag would then be told the id is a typo.
- **Limit**: nothing checks that a session closing a snag moves it. A
  line under "Open Issues" asks for it.
- **Next action**: picked by the session as the one open snag that
  declares no disposition. Its fix reads a launcher's exit time in
  `sysadmin/monitor/systemd.py`, an enforced path.
- Session 543's entry left this file; git keeps it.

## Session 559: the deploy line names only what waits on a merge

Opened on the Next action, `SNAG-SYSD-013`, now closed.

- **`e4e59fe`**: the deploy check names a work-folder file as waiting on
  the merge only when it is newer than the daemon's start and its bytes
  differ from the live folder's copy. The verdict itself never moved.
- **Fork**: bytes against the live folder. Rejected: asking git what
  `main` holds, because the live folder is what the daemon serves.
- **If a file cannot be read**, it counts as different and is named; the
  check stores nothing, so the next run starts afresh.
- **Limits**: a switch to a branch behind `main` still names an older
  file as waiting. A branch edit from before the last start is not named.
- **Merged as pull request #123 (`d4a815d`), live at 23:31:02.** Then
  driven on the box: a switch to `2f4b74d` and back rewrote
  `sysadmin/ops_claims.py` at 23:31:19, and the check named nothing.
- **The first push was lost** with every check passed (exit 141, nothing
  on the remote); the SSH keepalive carried the second.
- **Next action**: about 152 of the 187 entries under "Open Issues" say
  closed or fixed in their headline, a word match, some only in part. The 2026-12-19 housekeeping run left the move for a
  sitting of its own; its row is at the top of `tasks.md`. Nothing in
  the roadmap files waits on the owner and can start now.
- Session 542's entry left this file; git keeps it.

## Session 558: a re-linked settings file is not a disagreement

Opened on the Next action, `SNAG-CFG-009`, now closed.

- **`c1b05aa`**: when the estate's audit and this monitor both declare
  one settings path and it landed on two files, the path moved between
  the reads. The comparison waits for the next audit: nothing is raised,
  and a warning already open stays open.
- **Fork**: compare the declared paths. Rejected: the snag's own option,
  waiting while the file is newer than the audit. The file was rewritten
  at 14:00 that day, so a real disagreement would have waited until the
  next audit; and a link to an old file reports the old file's time.
- **If the daemon stops part-way**, nothing is lost: the comparison is
  made afresh on each hourly run and stores no state.
- **Limit**: one path that resolved differently for the two services at
  every audit would stay unread and never warn. No such case is known.
- **Merged as pull request #121 (`2194cd1`), live at 22:47:06.** The
  first run after it read all eight surfaces and raised nothing. No
  re-link has happened since, so the wait has not been seen live; the
  witness is the tests, on real files and links both ways round.
- **Next action**: picked by the session as a small open snag whose line
  can mislead at any preflight; nothing in the roadmap files waits on
  the owner and can start now.
- Session 541's entry left this file; git keeps it.

## Session 557: the JSON test names a failed run

Opened on the Next action, `SNAG-TEST-024`, now closed.

- **`34de35f`**: when a scheduled job's log is not JSON, the test asks
  systemd how the newest run ended. A failed run is named, with its
  `Result` and exit status; only a run that did not fail blames the
  `format: json` line. Tests only, so the daemon does not restart.
- **Fork**: it stays red on a failed run. Rejected: a skip, because the
  run says nothing about the declaration and a skip goes unread.
- **Fork**: the monitor's own reading of a run, so one whose failed state
  was reset still counts as failed. Rejected: `Result` alone, which the
  2026-12-07 boot showed can read `success` after a failure.
- **Limits**: a unit systemd cannot be asked about still blames the
  declaration. A run that failed after its logging was set up and ended
  in plain text gets the failed-run wording too.
- **Next action**: picked by the session as the smallest open snag that
  puts a false warning in front of the owner; nothing in the roadmap
  files waits on the owner and can start now.
- Session 540's two entries left this file; git keeps them.

## Session 556: the monitor says when it cannot see

Opened on the Next action, estate message
`b947bcd9-0233-405e-9a75-224d6849c96b`, now recorded done.

- **`ea55728`** opens one `warning`, "Monitor cannot read job state",
  when a job's state has gone unread three checks in a row, and closes it
  on the first run that reads every job. The job's own alerts do not move.
- **Fork**: one row naming every unread job. Rejected: a row per job,
  because a dead user bus hides 24 timers at once.
- **Fork**: while the row is open, any unread job keeps it open.
  Rejected: the count deciding both ends, because it is in memory and a
  daemon restart would close a true warning and raise it again.
- **Limits**: a daemon restarted more often than every three checks (15
  minutes) never reaches the count. A web service whose unit cannot be
  read still answers on its URL, so it is not counted.
- **Merged as pull request #118 (`f17249a`), live at 14:19:37.** The
  first run after it stored an empty `unread` list. The warning has not
  been seen live; the witness is the real check driven against a user bus
  made unreachable, where 24 of 24 watched user timers read `error`.
- **The first push was lost** with every check passed: the box was at load
  18 and GitHub dropped the idle connection. A keepalive carried the
  second.
- Session 539's entry left this file; git keeps it.

## Session 555: three more counts taken before the cut

Opened on the Next action, `SNAG-FILES-005`, now closed.

- **`c65f64f`** stores the empty-folder, similar-folder and stale-file
  counts from before their lists are cut. The tray's quick-wins figure
  and the findings blob's `stale_files_count` had the same fault and
  took the same fix.
- **Fork**: a total beside each list, the `SNAG-FILES-004` shape.
  Rejected: returning the lists whole and cutting them at storage, which
  leaves a later reader of the scan to forget the cut.
- **Merged as pull request #116 (`81445ef`), live at 13:20:17.** The first
  scan after it, at 13:24:31 UTC, stored 3,539, 3,813 and 187,975, the
  branch's figures exactly, against 200, 100 and 500.
- **Expect one false jump**: the weekly disk review of 2026-12-28
  compares against a row from before the fix, so it will read about
  3,300 more empty folders and 3,700 more similar groups. The next
  review's baseline is clean. Not suppressed, as for `SNAG-FILES-004`.
- **Alfred was told first**, for information, because its digest passes
  `empty_dirs` through: `f66e9938-82eb-4eff-869e-cdd6ba8c80e2`.
- **Logged**: estate message `b947bcd9-0233-405e-9a75-224d6849c96b`, now
  the Next action.
- Session 538's two entries left this file; git keeps them.
