# Handoff — 2026-12-27 (Session 566)

## Next action

Close `SNAG-SVC-012`: a check that lands in Alfred's backend restart opens two false criticals on the desk. *(For: session)*

## Scheduled action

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
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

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

## Session 554: PostgreSQL by its local socket

Opened on the Next action, estate message
`54bc8ed6-6add-4d11-be14-2e2a25cbfe1c`, now recorded done.

- **`cd0fcb5`** moves `config.yaml`, its defaults and the tests that
  write the URL themselves. A test refuses a return to TCP, because a
  live test on it would only skip once the `trust` lines are out.
- **The open question, answered**: the push's blinded half did not hide a
  socket. A probe connected as `gaddi` from inside its network namespace.
- **Fork**: `/run/postgresql` joins the folders the blind covers.
  Rejected: leaving the tests on TCP, for the reason above.
- **Merged as pull request #114 (`a034823`), live at 11:09:00.** The
  daemon's connection, opened that second, has no client address, which
  means the socket. STATUS.md's opening block is re-measured for it.
- **Not witnessed**: a login under the `peer` rule, which the `trust`
  lines still answer ahead of. estate-manager ran that on a scratch
  cluster. The lines are its to have taken out, once every reader has
  moved; nothing here waits on it.
- Session 537's entry left this file; git keeps it.

## Session 553: the advice names a failed run whose state was reset

Opened on the Next action, `SNAG-SVC-009`, now closed.

- **`fe7b2d4` and `1d741e0`**: the timer check stores why a reset run
  failed, and `/api/services/actions` lists a `timer_failed` row for it.
- **Fork**: the check's own sentence is stored and read. Rejected:
  carrying the exit fields to the advice code, which would judge the run
  a second time; and reading `reason`, which another verdict overwrites.
- **If a poll fails or a row predates this**, the key is absent and the
  route is silent, as before; the next poll, five minutes on, writes it.
- **Logged**: estate message `54bc8ed6-6add-4d11-be14-2e2a25cbfe1c`, the
  move to PostgreSQL's local socket, now the Next action.
- **Our `c5b61541-b27f-42da-be7d-38a2b3c940d2` was closed** with the
  answer: the `trust` lines were initdb's defaults and the owner ruled
  them out. The same task carries it.
- **Merged as pull request #112 (`8126758`), live at 09:57:02.** No
  timer is in that state now, so the live route has not shown the row;
  the throwaway timer is the witness. STATUS.md's opening block is
  re-measured for the deploy.
- Session 536's entry left this file; git keeps it.

## Session 552: a skipped test can no longer sit out both push halves

Opened on the Next action. Tests and the push gate; no service code.

- **`e2f02c1`** closes `SNAG-TEST-023`. The class was 113 tests in 26
  files, not only database ones; all carry `box` now, and
  `tests/blind_skips.py` refuses the next one at push.
- **Fork**: whatever the blinded half skips is run again outside it, and
  must skip there for the same reason. Rejected: matching the skip's
  wording, or a list of allowed skips, which someone has to keep.
- **Fork**: the tests keep their skips, so a full run still passes with
  PostgreSQL or the estate down. The cost: a push made then runs the box
  half without them.
- **A push now depends on more of the box**: one that changes code goes
  red when the estate on :8400 stops serving a key these tests read. A
  push of Markdown alone still skips the box half.
- **A false record corrected**: `tasks.md` rested Session 376's choice on
  the empty-database build running at each push. It had not since
  2026-10-24; it does now.
- **The next action** is the only open P3 snag with no disposition. The
  owner was offered it three times after the freeze and did not pick it.
- **Merged as pull request #110 (`2d5ca17`), live at 09:09:34**, which
  restarted the daemon because `pyproject.toml` changed. STATUS.md's
  opening block is re-measured for it and for the eight open alerts.
- **Seen, not worked**: the one `critical` alert is estate-manager's
  daily audit, whose `vram` check timed out on a journal read. Nothing
  was filed; the alert is the notice, and it closes on a clean run.
- Session 535's entry left this file; git keeps it.

## Session 551: the spec's example password is a placeholder

Opened on the Next action, the last line of estate message
`4f123a60-c110-4cef-b486-86c169a74bf6`. Docs only.

- **`5b0b707`** writes `<password>` in `SYSADMIN-SERVICE-SPEC.md:98`.
- **No real role uses the old word.** The cluster has no `sysadmin` role,
  and `gaddi`, which the service connects as, has a stored password that
  does not match it. `config.yaml` has named `gaddi` since its first
  commit, and no SQL file, script or session transcript on this box
  creates a `sysadmin` role. A role made by hand and since dropped would
  leave no trace; it could not be used now either.
- **Fork**: compared against the stored verifier, printing only yes or
  no, not by trying a login, whose answer would not have settled it.
- **Fork**: a placeholder, not the live address. The spec is the original
  design and differs from the box in more than this line.
- **Filed at estate-manager**, a second concern about the cluster's
  settings: `c5b61541-b27f-42da-be7d-38a2b3c940d2`. Nothing here waits
  on it.
- Session 534's entry left this file; git keeps it.

## Session 550: five unused scripts retired

Opened on the Next action, the owner's ruling in estate message
`bcd6326c-0042-4af7-bd67-da09614bc179`.

- **`b3adbd8` and `9239fea`** delete the five; git keeps them. The first
  also rewords the warning in `load_services` that told a reader to run
  `migrate_registry.py`, and the test pins the new words.
- **Fork**: the hint names both causes of an empty registry, no manifests
  and a wrong `projects_root`, not the first alone; this box has its
  manifests, so a wrong root is the likelier one here.
- **Mentions left as they are**: the roadmap archives and
  `docs/review/bug-review.md`, which record what was run. A docstring in
  estate-manager's `audit/checks/consumers.py` cites
  `migrate_registry.py` as a measurement of 2026-08-17; it runs nothing.
- `docs/ARCHITECTURE.md` also listed the worktrees script, which the
  message had not named.
- estate-auditor closed `e69cb4bd-50c6-4077-b791-870a2aba9be2`, this
  repository's note of the changed hashes: its live records carry the new
  ones (their `3ff5faf`). Nothing is owed here.
- **Merged as pull request #107 (`ab9df5a`), live at 22:45:15**, which
  restarted the daemon. STATUS.md's opening block is re-measured for it,
  and for the disk rows: `/` fell under its 80 % line that day.
- Session 533's entry left this file; git keeps it.
