# Handoff — 2026-12-08 (Session 499)

## Next action

Sweep the box tests for any that ask `:8500` about behaviour only a branch has, the Session 496 row in tasks.md, and mark each to skip until its merge. *(For: session)*

## Scheduled action

- 2027-01-04: ask the owner whether the sweep-witness pick held up
  (`docs/conventions/option-trial.md`, the first row).
- 2027-01-07: ask the owner whether the first pick after the freeze
  held up (`docs/conventions/option-trial.md`, the second row).
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 499: the boot rows accounted for

The handoff's Next action. On branch `session-499-boot-rows` cut from
`main` at `ba4613e`.

- **The premise had moved**: both rows the task named had closed on
  their own (dotfiles' at 06:45, Alfred's at 06:52 UTC). The claims
  check was red on a third, `venture-pipeline degraded`, opened 06:50.
  **Fork**: written as boot transients in an unmarked paragraph under
  the idle-nudge one, not named in the marked sentence, which holds
  only open rows. Rejected naming the venture row there: its past
  episodes closed about an hour after opening, so the block would have
  read red again within the hour.
- **Causes, measured**: Alfred's pre-start `alembic upgrade head`
  refused at 06:35:09 (`Connect call failed … 5432`), PostgreSQL
  listened at 06:35:14, the restart at 06:35:15 came up; the same title
  followed each of the last 12 boots. All five live updaters failed
  their boot fetch on DNS at 06:35:08; only dotfiles' exits 1 (also at
  the 2026-12-07 boot, with no row then). The venture row is
  `dedupe_overdue`: the last dedupe ran at 20:33, before the 21:08
  shutdown; it followed 5 of the last 12 boots.
- **Filed** at Alfred, `6fd235af-d29e-4d2b-a092-94410841584a` (their
  `wait-for-deps` already guards two of their timers, not the backend),
  and at dotfiles, `72c77c82-6ddc-45a5-b66c-f71f1b55b89b`. Not filed:
  the venture heartbeat, which reports what it was built to report.
  The Alfred filing's detail says the title opened 40 times since
  2026-08-12; `sysadmin.alerts` holds 37. Not refiled: the boot count
  it rests on, 12 of 12, is right.

## Session 498: the deploy check reads the live folder

The handoff's Next action. On branch `session-498-deploy-claim-live`
cut from `main` at `4dfd2d5`.

- **The preflight's deploy line** (`check_deploy` in
  `sysadmin/ops_claims.py`) sweeps the folder `sysadmin.service` names
  as its `WorkingDirectory`, read off `systemctl show`, not the work
  folder. It reads `unknown` when the unit names no absolute folder.
  A work-folder module in the daemon's import graph that is newer than
  the start is named in the detail as waiting on the merge.
- **Fork**: the folder comes from the unit, not from `.project.yaml`'s
  `live_folder` or a constant. Rejected those because
  `install-live.sh`'s rollback points the unit back at the work folder,
  and the claim should follow it.
- **Driven** at a touched work-folder `sysadmin/main.py`: `main`'s code
  said "kill -TERM 2325", the branch says ok and names the file as
  waiting on the merge; the mtime was restored. Mutating the root back
  to the work folder reds 4 of the 9 new tests.
- **Left**: the box-test half of the old row (none known; not swept for)
  and the schema claim, which reads the work folder's Alembic head and
  belongs to the open migration row. Both are rows under Session 496.
- **Not this session's**: the Alerts paragraph reads 3 rows where the
  box holds 5 after the 06:34:59 boot. That is the Next action, and a
  row under Session 498 in tasks.md.
- **SNAG-SYSD-013 opened** as the fix's limit: the work-folder line is
  keyed on mtime, so after a branch hop it can name a merged module as
  waiting on the merge. It never moves the verdict.
- **The merge restarts the daemon**: it changes `sysadmin/`, so
  `live-update` sends TERM within 15 minutes and the Deploy paragraph's
  start time goes stale. A follow-up pull request records the new one.
- **Merged**: pull request #29 as `2eaecf9` (commits `7703e14`,
  `f7aa764`, `6247bb4`, `d2a659d`), CI green. `live-update`, started by
  hand, restarted the daemon at 06:59:37 GMT onto it.

## Session 497, second part: the freeze lifted

The owner's word after the first part's close: "feature freeze can be
lifted if theres stuff we can do". On branch `session-497-freeze-lifted`.

- **Read as a full lift**, opening v2: `CLAUDE.md`'s freeze section,
  the manifest's `freeze.until` (2026-12-07, the day v2 opened, as the
  estate's contract words it) and `ideas.md`'s v2 heading say so. The
  2027-02-01 reading of audit J's items stands.
- **His first pick, finishing the live-folder move**, put unmarked with
  the lean placed at random (agree; `docs/conventions/leans/`). His
  reason: "Finish what's started".
- **`live_folder` declared** in `.project.yaml`: the estate's `ports`
  audit counts a port as ours only when its holder works in our tree or
  that folder, and 8500's has worked in the live folder since 17:28. The
  last audit ran at 07:55, so nothing was flagged yet.
- **SNAG-SYSD-012 closed**: `live-update`'s line is `BEHIND` and names
  both causes.
- **Left**: migration ordering (the row under Session 496 says why).
- **The tray and the failure replay moved to the live folder**, pull
  request #27, merged by the owner as `9578103`.
  On his yes the box went first: tray extra synced into the live venv,
  both user units installed, the tray restarted from the live folder at
  20:14 GMT. No `install-live.sh` run is owed after the merge: the first
  run after it executes the old script, which syncs nothing new, but the
  venv and units it would bring are already in place.
  Fork: the tray restarts on the daemon's whole path set plus
  `sysadmin_tray/`, not on a list of what it imports, which would rot.

## Session 497: item 4's first page closed, the counts moved

The handoff's Next action. On branch `session-497-item4-close` cut from
`main` at `e0a946d`. Docs only.

- **Alert `a0a47ffa` closed at 18:16:30 UTC**, 22 h 14 min after run
  `077085a1` ended, not at the 18:31 pull predicted: the live timer
  restarted the daemon at 18:15:30 after pull request #24 merged, and
  the estate judge's first run after a start closed it. Session 484's
  *Walk* row is ticked.
- **STATUS.md's Alerts count is 3, not 5**: the estate-auditor-progress
  row had closed at 12:30:40 and both manifest rows at 12:36:37, before
  Session 496 wrote 7. The two paragraphs explaining those rows are
  gone; the Deploy paragraph names the 18:15:30 restart. The claims
  check reads all green.
- **Session 483's sweep limb answered by the code, not the box**: no
  sweep ran while the failed instance was loaded (the box was down
  from 22:20), but `discover_units` reads unit files and skips
  templates, so an instance can never be listed. The row stays open,
  narrowed to the double-page case. Rejected: ticking it whole, which
  would drop that case unobserved.

## Session 496: the daemon runs from the live folder

The owner's request: act on estate message
`40d9956f-73f3-49cf-a703-0fcd173f932f` (estate-auditor: audit I's
ruling, question 23 kept, the sudo step his). On branch
`session-496-live-folder` cut from `main` at `9c9320d`.

- **Built on home-manager's pattern**: `scripts/live-update` (moves
  `~/.local/share/sysadmin-assistant-live` to `origin/main`, restarts
  the daemon by TERM to its MainPID only for code, config or venv
  inputs, and only while `/etc`'s unit names the live folder),
  `scripts/install-live.sh`, and the user oneshot and 15-minute timer
  `sysadmin-assistant-live.{service,timer}`. `sysadmin.service` and
  `sysadmin-failed.service` name the live folder.
- **The venv fork**: the lock names estate-lib by a path relative to
  the work folder, which does not resolve from the live folder, so the
  sync leaves estate-lib out and installs the estate's `lib` and
  `service` editable. Rejected: an absolute path in `pyproject.toml`
  (Alfred's way), which changes the lock and CI's link step for a
  problem only the live folder has. Pinned to Python 3.12; a bare sync
  picked 3.14.
- **The order was forced**: the push-time drift check compares `/etc`
  with the branch's `systemd/`, so the owner installed the units before
  the push. The daemon has run the live folder since **17:28:25**
  (cwd, venv and `/api/health` checked; no error in the journal).
  Other branches' pushes fail that check until the pull request merges.
- **Not moved** (rows under Session 496 in tasks.md): the tray and the
  failure replay, migrations, and two readers that take the work
  folder for what runs.
- **Merged and installed**: the owner merged pull request #23 as
  `49147fc` at 17:52 UTC; `scripts/install-live.sh` moved the live
  folder onto it and enabled `sysadmin-assistant-live.timer`, declared
  in `services.yaml` the same day. The estate message is closed.

## Session 495: estate message 90dc0b76 closed, nothing changed

The owner's request: act on estate message
`90dc0b76-b7e5-4f6e-b887-60e417964f9b` (estate-manager, flagged
`no_action`: the brief's filing recipe now names the optional
`no_action` key, for a message that asks the receiver nothing). On
branch `session-495-no-action-close` cut from `main` at `95bc976`.

- **Closed now rather than left for the weekly sweep**, as Sessions 483
  and 484 had left it: the owner asked for it acted on.
- **CLAUDE.md's filing section left as it is** (the fork): it is a
  pointer to the brief, whose headline is all it keeps, and the message
  says the restated recipe stays true. Rejected: adding the key there,
  a second copy of the brief's rule.
- **HANDOFF.md trimmed** from 526 lines to under the estate's 500 by
  deleting Sessions 478–480, which git keeps.

## Session 494: the library's worktree rule, and SNAG-TEST-025 closed

The owner's request: act on estate message
`526f9623-df28-4b2a-b6d3-78c8d2a3e835` (estate-manager: `estate.registry`
discovery now skips a linked git worktree). On branch
`session-494-worktree-discovery` cut from `main` at `de7c38e`. The Next
action above is untouched; it is not due until 18:31 UTC.

- **Driven** in the scratchpad: a repository with a manifest and a
  linked worktree beside it. A strict `load_registry` found 1 and
  refused 0; with `is_linked_worktree` patched off it raised
  `DuplicateProjectIdError`, `SNAG-TEST-025`'s symptom. So the push
  test, which imports the live folder's library, no longer reds on a
  worktree. **`SNAG-TEST-025` closed.**
- **Daemon not restarted** (the fork): it started 11:35:37 GMT with the
  old library. Rejected: a restart now, which costs about five minutes
  of the sysadmin agent looking dead for no reading that changes, since
  no linked worktree stands under `~/projects` (swept at depth 4) and a
  strict load reads 48 found, 0 refused. It takes the rule at its next
  start; until then a new worktree would refuse its project there.
- **Stated limit**: a worktree of a bare repository is still counted,
  the library's choice; none exists.
- **Close note on `2438f7db-bc4d-4bd9-a7ce-16107b0d202c`**
  (planning-manager): logged in their handoff (`14717fd`, pull request
  28). They want no `<4>` prefix and no `log:` block: a parity
  difference is often drift, and an alert on it would be noise. It
  names where they logged it, so no task here changes.
- Removed Session 492's task block, ticked by Session 493.

## Session 493: planning-manager-pings-timer declared

The Next action Session 492 left, on branch `session-493-pings-timer`
cut from `main` at `bcde9f9`.

- **Precondition read first**: the worktree `planning-manager-digest`
  was gone by 12:18 (estate-manager's close note), and a fresh
  `load_registry` at the daemon's depth read `refused` 0 of 48.
- **Declared** in `services.yaml` beside `home-manager-live-timer`, in
  the shape planning-manager suggested (`4f08b3a4`): `kind: timer`,
  user scope, `controllable: false`. **No `log:` block**: the job logs
  through `logging.basicConfig` to stderr, so its WARNING lines (a
  parity difference) reach the journal at PRIORITY=6, and the `-p`
  read a `warning` filter makes would store none. Rejected: a `log:`
  block at `info`, which would store every tick's INFO line for a
  signal the entry cannot tell apart. So this entry sees exit 1
  (Alfred unreadable) and never a parity difference; planning-manager
  told for information, `2438f7db-bc4d-4bd9-a7ce-16107b0d202c`.
- **Live by SIGHUP, not restart**: `POST /api/sysadmin/reload` answered
  401 (no token here), so `kill -HUP` on the daemon (it runs as
  `gaddi`). At 12:28:55 `registry_loaded` read `refused` 0 of 48, and
  `configuration_reloaded` added the entry, 59 services. The daemon's
  start is unchanged, 11:35:37. The first poll, 12:30:37, read the
  entry `ok`: last run 12:27:00, exit 0, next 12:32:00.
- **The two `Project manifest … refused` rows are still open**; the
  judge's next pull should close them. STATUS.md's Alerts paragraph
  still names them, correctly until then.
- **`SNAG-TEST-025` gained a line**: `services.yaml` now names
  planning-manager, so a worktree of it reds the push on an id the test
  depends on.
- **Close note on `e7c73aa4-740d-4294-865f-ba6d07b8d7fe`**
  (estate-manager): logged as their Session 614 task, keeping a git
  worktree out of `estate.registry` discovery; they will say when the
  library changes, since this daemon holds it until a restart. It names
  where they logged it, so no task here changes.
- **Sessions 476 and 477 deleted** from HANDOFF.md to keep it under 500
  lines; they are in git at `bcde9f9`.
- **tasks.md**: removed the three rows earlier commits had ticked
  (Sessions 490, 480 and 459's) and the two sections left empty.

## Session 492: STATUS.md's Alerts paragraph re-measured

The Next action Session 491 left, on branch `session-492-status-alerts`
cut from `main` at `eeb8d79` after pull request #18 merged.

- **Rewritten in place**: the Deploy and Alerts paragraphs, the
  critical-row paragraph (the 2026-11-16 broker account went, two
  critical rows are open now), the disk figure and the idle-nudge
  paragraph. `check-ops-claims.sh` reads `ok` on all 13 claims: 7 rows,
  7 named. The four test files that read STATUS.md pass, 666.
- **Written before the 18:31 UTC close, not after** (the row said
  after): the estate-auditor row's close date is unknown whichever way,
  so "done once" could not hold. Rejected: waiting, which would leave
  the block wrong for seven hours and still drift. The 18:31 reading
  now carries the 7-to-6 edit (Scheduled action).
- **Restarted the daemon at 11:35:37** (`kill -TERM`, standing ruling
  of 2026-10-21) so it serves `main`. The 09:39:51 start ran the
  branch, and `e7d93a9` changed `agent.py`'s docstring after it, so
  the deploy check read a restart owed once the file times were
  honest. My `git switch` to the stale local `main` had rewritten
  twelve files first; I stamped them back, code files at their author
  times. The restarted daemon still reads
  `estate-auditor-progress-timer` `critical` (11:34 and later polls).
- **Found at the restart, filed, not worked**: the registry refused 2
  of 47 repositories, `planning-manager` and its worktree
  `planning-manager-digest` (made 11:34 by a planning-manager session),
  for one project id; estate-lib's `discovery.py` counts any `.git`
  entry, a worktree's file included, as a repository. The judge opened
  two `warning` rows for it at 11:36:37; they close when the worktree
  goes. Filed at estate-manager,
  `e7c73aa4-740d-4294-865f-ba6d07b8d7fe`.
- **The first push was refused** on
  `test_every_service_that_names_a_project_resolves`, which loads the
  live registry strictly and so meets the same duplicate id; opened
  `SNAG-TEST-025` (P4), and told the planning-manager session holding
  the worktree, for information. It answered that the worktree went
  at 11:43:28 after its pull request merged; the second push passed.
- **Logged** planning-manager's `4f08b3a4-6f16-46ef-848c-f35f90717fe3`
  (declare `planning-manager-pings-timer`) as Session 492's row in
  `tasks.md`, blocked on the refusal above, and closed it.
- **Close notes on messages this repository sent**:
  `18298d32-b1a6-42c1-a36b-892240358029` (go-to-market): fixed in their
  `3b13362`, the unit now waits on `pg_isready` up to 120 s; the missed
  run was redone at 09:56 UTC and exited 0.
  `31cee4cb-de3f-42ec-9f24-711ddc0b1523` (estate-manager): logged as
  their Session 612 task to wait for PostgreSQL, then rerun.
  `91ca27df-9605-4428-a5d3-78b6a22ba77b` (estate-manager): logged on
  their Session 613 row, fixed in their pull request 47 (`883c96d`,
  `upgrade_to_head` waits up to 120 s). These name where the receivers
  logged them, so no task here changes.
- **Sessions 474 and 475 deleted** from HANDOFF.md to keep it under 500
  lines; they are in git at `eeb8d79`.

## Session 491: SNAG-SYSD-011 fixed, the push held by the box half

The Next action Session 490 left. Branch
`session-491-reset-failed-run`: `f37e38b` (code) and `a46f0ae` (docs),
**not pushed**.

- **Fixed**: `_failed_run_reset` in `sysadmin/monitor/agent.py`. A
  timer's triggered unit at rest that exited (`ExecMainCode=1`) with a
  nonzero status not in `SuccessExitStatus` reads `critical`, with a
  `reason`; `last_result` stays systemd's raw `Result`, because the
  advice row prints it as "systemd records Result=…".
- **The cause is witnessed now, and Session 490's lead was wrong.** A
  named `reset-failed` on a unit its timer holds gives the live shape
  (`inactive`, `success`, exit 1/1); a `daemon-reload` alone left the
  unit `failed`. Who reset the four is still unknown. A unit with no
  timer is dropped on the reset and reloads with zeros, so it cannot
  witness this.
- **Rejected**: reading any nonzero `ExecMainStatus`, because a killed
  process stores its signal number there; building for `ExecStart=-`,
  because no declared timer uses one (stated limit in the snag).
- **Live**: restarted at 09:39:51 GMT (standing ruling of 2026-10-21);
  the 09:44:51 poll read the four `critical` and opened alerts
  `030fd5ca`, `1b135fc0`, `c049c3bb` and `501cbb8f`, which close at each
  unit's next good run. The other 20 timers are unchanged.
- **Pushed after the owner reran** estate-manager-sweep and -review at
  10:17 GMT (both exited 0). The second push met two new reds: the
  README's "~4,100 tests" drifted past 15 % (now ~4,800), and the
  sweep's JSON witness, because the sweep `print`s its summary after
  logging it, so its newest record is plain text by design. Put to the
  owner unmarked (`docs/conventions/leans/2026-12-07-sweep-json-witness.md`,
  this repository's first option-trial record); he picked narrowing the
  witness here (`d98b522`). Estate-manager told for information,
  `91ca27df-9605-4428-a5d3-78b6a22ba77b`.
- **The first push was refused** on the two known `SNAG-TEST-024` reds
  (estate-manager-sweep and -review's JSON witnesses); everything else
  passed: 4590 in the blind half, ruff, mypy. Estate message
  `31cee4cb-de3f-42ec-9f24-711ddc0b1523` is still open; the reruns are
  theirs or the owner's. Default meanwhile: the branch waits, and the
  2026-12-14 06:00 runs clear it if nobody reruns sooner.
- **The daemon runs this branch's code, unmerged.** A restart from
  `main` drops the fix: the four would read `ok` again and their alerts
  close as recovered. A session before the merge (tonight's 18:31 UTC
  reading included) branches from `main`, not from this tip, or its
  push carries `f37e38b` into the same red box half. The hashes here
  change at the rebase merge, as earlier entries' did.
- **Pull request #18 stays open for the owner's review**:
  `sysadmin/monitor/systemd.py` is on estate-manager's enforced-path
  list, so no session merges it.
- **Opened `SNAG-SVC-009`** (P3): `/api/services/actions`' timer row
  still keys on `Result` alone.
- **Close note on `478ab8a7-5d46-4b47-9a93-369cadb65a43`**
  (estate-auditor): logged on their task to make the progress run wait
  for Postgres, then rerun the week of 2026-11-30. It names where they
  logged it, so no task here changes.
- **Sessions 472 and 473 deleted** from HANDOFF.md to keep it under 500 lines;
  it is in git at `44c8658`.

## Session 490: the first 06:00 runs read, and four failures masked

The Next action Session 489 left; prose only. Pull request on branch
`session-490-first-0600-runs`.

- **Both runs failed, and we read them `ok`.** The box was off at
  06:00, so `Persistent=true` ran both at boot, 07:54:10 GMT, before
  PostgreSQL came up at 07:54:17; each exited 1. So did
  `estate-manager-review` and `go-to-market-advance`. All four read
  `ok` with `triggered_exit_status: "1"`, because the units' `Result`
  was reset to `success` before our first poll. Likely cause, not
  witnessed: `startplasma-wayland` carries `ResetFailed` and asked for
  a manager reload at 07:54:21. Recorded as `SNAG-SYSD-011` (P2) and a
  task under Session 490; not fixed here, one concern.
- **Session 480's row ticked** with that reading; `unmonitored` is 0.
  The sweep had no tasks.md row (Session 477's check lived only here),
  so its reading is this entry: declared, not `unmonitored`, its run
  failed.
- **The box half is red on two JSON witnesses**, the sweep and the
  review, both on `SNAG-TEST-024`'s misleading wording: the runs
  crashed, the declarations are not stale. Clears at their next good
  run (2026-12-14 06:00, or a manual start by their owner). A code push
  before then meets this red.
- **Filed** at the three owners: estate-auditor
  `478ab8a7-5d46-4b47-9a93-369cadb65a43`, estate-manager
  `31cee4cb-de3f-42ec-9f24-711ddc0b1523`, go-to-market
  `18298d32-b1a6-42c1-a36b-892240358029`. Rerunning is theirs.
- **Session 471 deleted from HANDOFF.md** to keep it under 500 lines;
  it is in git at `c841be7`.
- **Tidied tasks.md**: removed the rows Session 489 ticked, and ticked
  the enforced-path row it marked done but left unboxed.

## Session 489: Session 459's two open rows read and ticked

The Next action Session 488 left; prose only. Pull request on branch
`session-459-rows-read`.

- **The pull-request trial row was answered**: this repository is on
  dotfiles' trial list (`7cf77ef`, 2026-11-27, their ADR-0016), one of
  seven, and sessions merged pull requests #10 to #14 here yesterday.
- **The enforced path list row was answered**: estate-manager's list
  names seven paths here, the live-folder copy matches the work tree,
  and dotfiles' `no-listed-merge.sh` is wired. It departs from this
  repository's recommendation: `services.yaml` and `monitor/agent.py`
  (the `auto_restart` branch) are not on it, so they merge on trust;
  `sysadmin/units/**`, `core/auth.py` and `core/api_token.py` are on
  it. Recorded in the row, not refiled: the list is the owner's.
- **The handoff was 515 lines**, over Rule 2's 500; Sessions 469 and
  470 were deleted, as Session 482 logged the rule now asks. They are
  in git at `674429d`.
- **Moved here from Scheduled action, now due** (06:00 has passed):
  `GET /api/sysadmin/status` should read
  `estate-auditor-progress-timer` `ok` (task under Session 480); and
  `uv run pytest -m box tests/test_services_registry.py -k sweep`
  should pass rather than skip, with `GET /api/units/status` no longer
  listing `estate-manager-sweep` `unmonitored`.

## Session 488: the first real item-4 page walked, three limbs of four

The Next action Session 487 left; prose only. Pull request on branch
`item-4-walk`.

- **It paged once, as built.** Run `077085a1` (imbabots housekeeping)
  ended `failed` at 20:02:23 UTC; alert `a0a47ffa` opened at 20:31:24,
  `critical`, `alert_kind` `scheduled-session`; the bus carried it at
  20:31:25; the 21:31 pull raised nothing. The timer read `ok`, so the
  double page Session 484 feared did not happen for this kind of
  failure: the launcher exited 0 and only the run instance failed.
- **The fault is estate-manager's and visible to them**: their launcher
  held a transaction open while the session ran and PostgreSQL ended
  it (`IdleInTransactionSessionTimeout` on the `branch` update). The
  run's row says so, so nothing was filed.
- **Left**: the close, due 18:31 UTC 2026-12-07 (Scheduled action).
  STATUS.md's alert count (4 against 3) mends itself then, so it was
  not edited.
- Estate message `671e2471` (for information: a new run kind, `timed`)
  is left for estate-manager's weekly sweep, as `90dc0b76` was. Read
  against `judge_session_runs`: it filters on outcome alone and puts
  the kind into the message as a word, so a failed `timed` run pages
  as "A scheduled timed session"; nothing here needs to change.

## Session 487: tasks.md's ticked rows removed

The Next action Session 486 left; prose only. Pull request on branch
`tasks-ticked-rows-removed`.

- **361 ticked rows and the 102 sections they emptied went**, 3,349
  lines to 340. A script cut each `- [x]` row with its continuation
  lines; every `- [ ]` block before and after was extracted and
  compared byte for byte, and they match. The file before it is at
  `51ae4b1`, so the history stays readable there.
- **Kept on purpose**: Session 376's *Reopen when* (a CI PostgreSQL
  service, if a push can come from another machine), recorded nowhere
  else, now naming its two tests itself; Backlog's plain notes and
  lists. **Dropped with their row**: Backlog's two Conformance notes,
  which annotated the health-path row done on 2026-09-27; the half
  they mention is `SNAG-UNITS-003`. Session 378's game-start
  rejection went too; ADR-0016 holds it.
- `ideas.md`'s Alfred-window idea pointed at Session 476's removed
  rows; it now names `51ae4b1`. Older handoff entries that say
  "logged under Session N in tasks.md" are history, left as written.
- **Two concerns stacked, logged under Session 487, not worked**: two
  of Session 459's open rows read as answered (the pull-request trial
  and the enforced path list both exist now); and the first real
  item-4 page opened at 20:31 UTC, which also leaves STATUS.md's
  opening block red on its alert count.
- Also startable: Session 479's scan-check row. Its trigger has
  fired: estate message `669dab03` is closed, and the unit succeeded
  at 21:20 GMT.

## Session 486: STATUS.md's opening block re-measured

The Next action Session 485 left; prose only.

- **Alerts: 3 open rows, all named.** `High disk usage on /` and
  `Project portfolio next action idle` at `warning`, `Project terrible
  next action idle` at `info` (opened 08:21 UTC 2026-12-04). The
  idle-nudge paragraph now lists the two open idle rows, not the four
  of 2026-11-24.
- **The 2026-12-01 21:20:45 restart was a reboot that logged no
  shutdown**: boot −1's journal ends at 21:19:12 mid-schedule, boot 0
  starts 21:20:12, and journald flagged both journal files uncleanly
  shut down. No cause is written, since the journal holds none.
- **The disk prediction came due and missed**: Session 463 said a peak
  near 85 %; `/` reached 87.0 % at 16:45 UTC 2026-12-05 (about 7 GB a
  day, source not measured) and fell to 84.4 % at Sunday's backup
  expiry, 02:00–02:10 UTC 2026-12-06.
- `./scripts/check-ops-claims.sh` reads every claim `ok`.

## Session 485: home-manager's live-folder timer declared

Estate message `9022e2fa` from home-manager (its ADR-0002 installed
`home-manager-live.service`/`.timer` on 2026-12-06). Entry in `8b462eb`.

- **`home-manager-live-timer` is alfred-live-timer's shape**: `kind:
  timer`, user scope, `controllable: false`, no `log:` block, since 4 of
  4 journal records under `home-manager-live` are PRIORITY=6 and a
  `warning` filter would store none of its refusal reasons. The
  frontend's own entry is unchanged, as they said.
- **Live**: SIGHUP reported `added: home-manager-live-timer`, 58
  services; the first poll read it `ok` (17:55:24, `last_result`
  success); `tests/test_services_registry.py` 96 passed, 1 skipped.
- **Estate message `40d9956f`** (estate-auditor, audit I's ruling on the
  daemon's live-folder move) is left open for a later sweep; not this
  session's concern.
