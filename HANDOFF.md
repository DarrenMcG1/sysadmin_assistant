# Handoff — 2026-12-26 (Session 561)

## Next action

Re-read Alfred's deploys since 2026-12-19: any made by hand, and any health check landing in a pause (Session 525's row in `tasks.md`). *(For: session)*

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
- **Its pull request waits on the owner**, because
  `sysadmin/monitor/systemd.py` is an enforced path. Until it merges the
  daemon runs the old rule. No migration and no config change.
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

## Session 549: the history rewritten from 2026-12-15 on

Opened on the Next action. Docs here; the script is private, outside any
repository.

- **ADR-0017** records the owner's pick and supersedes ADR-0009 §4's
  refusal for this case. **The owner ran it at 20:48**: 86 commits
  rewritten, 26 merged branches deleted, no file at the tip changed, the
  three clones on this box moved. The 27 cited hashes are replaced.
- **An old hash** quoted elsewhere resolves only through `commit-map` in
  the private run folder.
- **Fork**: the script, plan and hash list stay out of this public
  repository, since they say what was removed. Merged branches were
  deleted rather than rewritten.
- **The request to GitHub is sent**, by the owner the same evening:
  through its privacy form and by email to its data protection officer.
  A free account cannot open an ordinary support ticket, as the plan had
  assumed. They may refuse it; `PLAN.md` gives the choices then left.
- **Estate message `bcd6326c-0042-4af7-bd67-da09614bc179` logged**, from
  estate-auditor: five scripts to retire. A row in `tasks.md`, not worked.
- Session 532's entry left this file; git keeps it.

## Session 548: personal details out of the public files

Opened on the Next action. Docs only.

- **`ff2fc80`** does what estate message
  `23104e88-0291-4c02-abea-bc8d6143144c` asked: the details it names are
  out of the five files it lists, and no newer file held any. The
  comment above `stack` in `.project.yaml` says only what the stack is.
- **From now on** a session writes none of them here: the global
  `CLAUDE.md` rule keeps them in the session, and what waits is
  recorded without the reason.
- **Fork**: each line was cut, not blanked with a marker, since a marker
  says what was there. The lean records keep every option, lean and pick.
- No pull request's title, body or comments needed a change. What is
  left is the next row, `a5f77584`.

## Session 547: `certifi` and `starlette` updated, with `fastapi`

Opened on the Next action.

- **`014bfd9`**, pull request #101, live at 10:12:00: `certifi`
  2026.11.20, `starlette` 1.11.2, `fastapi` 0.136.3. osv.dev lists
  nothing against the three. `fastapi` moved because 0.129.0 caps
  `starlette` below 1.0.
- **Fork**: `fastapi` 0.136.3, not the newest, 0.168.4. From 0.137.0
  `app.routes` is a tree, and what walks it here finds 2 of 52 routes.
  No cap in `pyproject.toml`: the push gate already refuses the jump.
  The move is a row in `tasks.md`.
- Driven before and after, in process against the live database: 39 GET
  responses and the OpenAPI schema unchanged, 12 write routes still
  refuse a foreign origin; the event stream read over a socket.
- **The first push was lost**: every gate passed, then exit 141 and
  nothing on GitHub, the connection having closed under a six-minute
  hook. `GIT_SSH_COMMAND='ssh -o ServerAliveInterval=30'` on the push
  carried the second. gaming-rl's training doubles the hook's time.
- **Two estate messages logged, not worked**, both from estate-auditor:
  `23104e88-0291-4c02-abea-bc8d6143144c` (now the Next action) and
  `a5f77584-c919-459a-93a4-44d41173ae7c`, which waits on it.
- Seen, not worked: STATUS.md's Alerts paragraph is behind the box. Five
  "next action idle" rows opened at 09:38 UTC, before the deploy.
- Still open from the exposure audit: the example password in
  `SYSADMIN-SERVICE-SPEC.md`. `SNAG-TEST-023` comes after these.

## Session 546: no test queues for the real GPU

Opened on the Next action.

- **`0923f87`** closes `SNAG-TEST-027`: an autouse fixture in
  `tests/conftest.py` refuses the arbiter's port to every test. The full
  suite may run between 00:00 and 05:55 again, though it was driven with
  a forced night budget, not at that hour.
- **Fork**: one guard for every test, not a stub in each of the two
  files, which the next review's tests would have to remember. Keyed on
  the port, not on exempt file names, so the live drive at a dead port
  still uses the real client.
- **Estate message `4f123a60-c110-4cef-b486-86c169a74bf6` logged**, from
  estate-auditor: `certifi`, `starlette` and the example password in
  `SYSADMIN-SERVICE-SPEC.md`. Two rows in `tasks.md`, now the Next
  action, ahead of `SNAG-TEST-023`.

## Session 545: the vacuous-guard gate passes again

Opened on the Next action, late on 2026-12-23.

- **`8f0a1bd`** closes `SNAG-TEST-026`: the test's findings hold an old
  download too, so its last assert has an item to read.
- **The gate had a second cause by then.** The purge of 2026-12-23
  removed the last stored GPU reset line (its alert opened 00:57 UTC on
  2026-11-23), so `tests/test_critical_signature_live.py` skips, and the
  gate named its six asserts and one comprehension. Each is now declared
  with that reason, as Session 422 did for the journal. Gate after: exit
  0. The next stored reset brings those tests back by themselves.
- **Fork**: a second finding, not dropping the assert: it alone catches
  the duplicate clean named under another item's action (driven).
- **Estate message `32515849-a2c7-40d4-a03a-4b55282809b0` was closed**,
  done: estate-manager's setup step for `estate_service`, their
  `53edafa`, pull request 135, merged 23:29 UTC on 2026-12-23 and in
  their live folder. The row in `tasks.md` stays until a scheduled run
  passes on it.
- **Stacked, recorded, not worked**: `SNAG-TEST-027`. The postflight on
  merged `main`, run after midnight, hung on it, so its gate never
  finished; the gate's exit 0 is from 23:58, on the same code but for
  one comment's wording. Run no full suite here between 00:00 and 05:55
  until it is fixed. `SNAG-TEST-023` was the Next action before it.
- Pull request #98, then the one carrying this entry.

## Scheduled housekeeping run, 2026-12-19

Started by estate-manager's launcher without the owner, on
`scheduled/2026-12-19-3f0e2ee5`; brought the standard set up to date
with the tree. Docs only; the Next action above is unchanged.

- The dated reading for today holds: this clone's venv was built at
  18:00:26 UTC with every extra, `estate` imports from the estate's
  live folder, and `uv sync --all-extras --frozen` exits 0. The
  Scheduled action line is removed. The clone's venv is Python 3.14.7,
  where the work and live folders are 3.12.12, matching `ci.yml`'s
  `UV_PYTHON`, so that row's trigger has not fired.
- `1900f73d-829e-43e5-bc88-bf541480e60b` (ours, asking Alfred to
  deploy through `alfred-live.service`): Alfred's done note of
  2026-12-15 20:54 UTC says it is built (their `af1a5da1`). The row
  under Session 525 records the first half of its reading, 12 pauses
  against 12 stops, and stays open for a poll inside a pause.
- The start notice listed 49 closed messages of ours; the newest closed
  2026-12-14, and the notes spot-checked (`1242c2d2`, `33a638a3`,
  `6fd235af`, `72c77c82`) were recorded by Sessions 500, 520 and 524's
  handoff entries, which git keeps. Nothing new to tick.
- `8223d8b2` and `91fc535c`, called still open below, were closed
  2026-12-16 by a sysadmin-assistant session with notes and no commit
  here; `7719000d` (the session record's kind gains `batch`, estate
  ADR-0272) arrived 2026-12-17 and was closed 2026-12-18 the same way:
  `judge_session_runs` never filters on kind. The inbox is empty.
- Also corrected: Session 539's ticked row removed; the Session 430 row
  and two freeze clauses in `tasks.md` follow the lift of 2026-12-07;
  five backlog lines marked overtaken by ADR-0005 or half done;
  `ideas.md`'s Alfred line; README's deploy paragraph names the live
  folder; `CLAUDE.md` lists ADR-0012 to ADR-0016.
- The push stage: ruff and mypy clean; the not-box half failed 7 on
  the launcher's 3.14 venv and passed (4,689) once rebuilt on 3.12.12
  with the work folder's `estate_service` `.pth`. New row at the top
  of `tasks.md`; the box half is skipped, every file being Markdown.
- Pull request #90 (this standard-set update) merged as `c0e4d46`.
  The week's summary, #91, is open with CI red: `docs/README.md` must
  name `docs/weekly/`, and the brief allowed the week's file alone.
  Row at the top of `tasks.md`.
- Left, decided: about 50 snags marked CLOSED still sit under Open
  Issues in `snag_list.md`. Moving them is a large diff that the snag
  guards read, so it is a sitting of its own, not this run's.
