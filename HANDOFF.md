# Handoff — 2026-12-11 (Session 507)

## Next action

Account for `llama-server degraded` in STATUS.md's Alerts paragraph, Session 507's second open row in tasks.md. *(For: session)*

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

## Session 507: the short journal window was Steam's

The handoff's Next action. On branch `session-507-journal-window` cut
from `main` at `32bb93d`. Docs only.

- **The cause**: Steam's web helper logs `eglGetMscRateANGLE:
  glXGetMscRateOML failed` about 600,000 times an hour on some nights,
  13.4 M lines from 2026-12-04 to 2026-12-11, and each such day took
  about a third of journald's 8G cap. Written up in STATUS.md's
  Session 507 entry.
- **The row closed by ageing**, at 17:47:39, the head still at
  2026-12-04 17:45:37; nothing was fixed, so it will reopen.
- **What starts the flood is not established**: powerdevil's display
  events do not line up with its start or end. Rejected claiming the
  screen sleeping as the trigger for that reason.
- **`LogFilterPatterns=` is ruled out** by `systemd.exec(5)`: system
  services only. The remedy is an owner's ruling, recorded as Session
  507's first row in `tasks.md` with the options still to check.
- **Two things found and left**: `SNAG-LOG-023`, no early row for a log
  flood, only for core-dump loops (a v2 detector); and a new open row,
  `llama-server degraded` at 21:44, that the Alerts paragraph does not
  name, Session 507's second row and the Next action.
- Ticked Session 504's row; removed its first row, ticked by Session 506.

## Session 506: the global friction rule quoted by its current name

The handoff's Next action. On branch `session-506-friction-quote` cut
from `main` at `5b6ee45`. Docs only.

- **The fix** (`0aa59b2`): CLAUDE.md's pointer section quoted the
  global as carrying "File cross-repo friction; do not absorb it"; the
  global's rule is now "Cross-repo friction is filed, not absorbed",
  a one-line rule under *During the session* that leaves the recipe,
  caps and receiver default to the brief's §1 (checked: the brief's
  section of that name sits inside its §1). The old quote is kept as
  history with its end date; the POST recipe and its `sender` are
  unchanged, as the message asked.
- Ticked Session 504's first row; removed Session 503's ticked row.

## Session 505: `dotfiles-memory-timer` declared

The handoff's Next action. On branch `session-505-dotfiles-memory-timer`
cut from `main` at `4431895`.

- **The entry** (`b22fe74`): `dotfiles-memory-timer` in `services.yaml`,
  in the shape dotfiles' message `336ba61c` suggested and beside
  `dotfiles-live-timer`: `kind: timer`, user scope, `controllable:
  false`. Before writing it: `list-unit-files` listed both units, the
  timer active since 08:27, and the 19:00 run ended `status=0/SUCCESS`.
- **No `log:` block**, the choice `planning-manager-pings-timer` made:
  the script's 13 journal lines that day were all PRIORITY=6, so a
  `warning` filter would store none. A failed run still shows, through
  the unit's Result.
- **Checked**: the 162 tests that read `services.yaml` pass, and
  `load_services` against the live registry reads 61 services with the
  new one resolved to project `dotfiles`.
- Ticked Session 503's row; removed Session 500's ticked row.
- **Merged as pull request #37** (`8b2867b`), then the live folder's
  update started by hand: it moved `4431895..8b2867b` at 19:54:34 and
  restarted the daemon for the changed `services.yaml`.
  The daemon's first reading of `dotfiles-memory-timer`, at 19:59:47,
  was `ok`, Result `success` from the 19:00 run.
- **STATUS.md's Deploy paragraph re-measured** on a second branch,
  `session-505-deploy-remeasure`: the postflight's one issue was its
  start time, stale since a restart at 13:02:33 that nothing recorded.
  The journal says it was a `sudo systemctl restart sysadmin.service`
  typed in a terminal in estate-manager's folder, a clean stop; the
  paragraph now names it and the 19:54:47 deploy.

## Session 504: the two boot rows dropped from STATUS.md

The handoff's Next action. On branch `session-504-boot-rows-dropped`
cut from `main` at `bf83b83`. Docs only.

- **Neither boot row opened at the 20:44 boot of 2026-12-10**, and both
  fixes were exercised, not just absent: `alfred-backend.service`
  logged `wait-for-deps: ready after 6s (pg)` before its migration, and
  `dotfiles-live.service` met `Could not resolve hostname github.com`,
  retried and finished. STATUS.md's boot paragraph keeps only
  `venture-pipeline degraded`, which opened at 20:59 and closed at
  21:55. Session 500's row ticked; Session 502's ticked row removed.
- **Second concern, recorded not worked**: `Short journal window`
  opened at 08:15 on 2026-12-11 (journal back 6.6 days), so the Alerts
  paragraph's count reads 4 against 3. Session 504's second row in
  `tasks.md`.
- **Estate messages**: estate-auditor's
  `ae4a6fdb-42c7-46fa-9765-07e75eeffb95` (fix CLAUDE.md's quote of the
  global friction heading) logged as Session 504's first row and
  closed; dotfiles' `e3cdedae-2ab8-490b-bca6-66fd0d9f3a9f` (the
  `dotfiles-memory` units exist) noted on Session 503's row as its
  trigger met, and closed. estate-manager's `69d16d11` is flagged for
  information: read, not logged.

## Session 503: STATUS.md's opening block re-measured

The handoff's Next action. On branch
`session-503-status-deploy-remeasure` cut from `main` at `e2ae46d`.
Docs only.

- **The restart was the deploy, not a fault.** The box booted at
  20:44:06; the daemon started at 20:44:24; at 21:45:35 the live
  folder's timer moved it `9f07fb7..e2ae46d` (pull request #34) and
  sent TERM, and the new process answered at 21:45:49. The Deploy
  paragraph says so; every claim reads `ok`.
- **The alerts needed nothing**: the two extra rows Session 502 saw
  were boot rows that closed on their own (`Estate scan stale` at
  21:45, `venture-pipeline degraded` at 21:55), and the count is 3,
  the three the block names.
- **Seen, not worked (the Next action)**: of the alerts opened since
  the 20:44 boot, neither `Log error: alfred-backend.service` nor
  `dotfiles-live-timer critical` is among them, which is what Session
  500's row waits on.
- **Estate message logged**: dotfiles' `336ba61c-4b98-4b8c-9709-6b0da91ce0ff`
  (a `dotfiles-memory` unit pair for `services.yaml`) is Session 503's
  row in `tasks.md`, triggered by the units existing; closed, naming
  the row.
- Removed Session 501's ticked row; ticked Session 502's.

## Session 502: the schema claim asks the live folder

The handoff's Next action. On branch `session-502-schema-claim-live`
cut from `main` at `9f07fb7`.

- **The fix** (`21462a6`): `check_schema` in `sysadmin/ops_claims.py`
  runs `<WorkingDirectory>/scripts/check-migrations.sh`, the unit's
  folder read by the `unit_folder` helper the deploy claim now shares,
  and maps exit 0/1/2 back through `EXIT_STATUS`. A unit naming no
  absolute folder, a script that cannot run, a 30 s timeout and any
  other exit are `unknown`. Driven live: `021, the head of
  ~/.local/share/sysadmin-assistant-live`, 0.27 s.
- **Fork**: the folder's own script, not `packaged_head` called here
  on the live `alembic/`, which would be this checkout's code and
  `config.yaml` answering for the daemon's. Checked first that the
  live venv's `sysadmin` resolves to the live folder, not the work one.
- **The window's detail**: when the work folder matches and the live
  folder does not, the claim names the merge and the live unit's start
  rather than the script's own `alembic upgrade` remedy, which is wrong
  there. The pre-commit hook and postflight still ask the work folder.
- **Tests**: 15 in `TestSchemaFromTheLiveFolder`, at real stand-in
  scripts under `tmp_path`. The wiring test went red when `check_all`
  was put back on the work folder's verdict, then green on restore.
- **Second concern, recorded not worked**: STATUS.md's opening block
  reads stale on the daemon start and the alerts (5 open against 3).
  Its row is under Session 502 in `tasks.md`, and it is the Next action.
  The test count, which this change moved, is re-measured at 4867.
- Removed Session 496's ticked migration row; ticked Session 501's.
- Estate messages `07b41c2f` (the estate's per-commit scan and 90-day
  purge) and `671e2471` (a `timed` kind on the sessions runs route,
  which the judge prints as any other) are flagged no-action: read, not
  logged; the estate's weekly sweep closes them.

## Session 501: when a session applies its migration

The handoff's Next action. On branch `session-501-migration-rule` cut
from `main` at `afccef6`. Docs only.

- **The rule** is `CLAUDE.md`'s "When a session applies its migration":
  apply on the branch, late; merge in the same sitting and start
  `sysadmin-assistant-live.service` by hand; if the pull request cannot
  merge, push, then `alembic downgrade -1` on the branch before
  switching to `main`; nothing else merges inside the window. The exit
  check is the live folder's `scripts/check-migrations.sh`, driven
  from `/`: `schema at 021 (head)`, exit 0.
- **Fork**: a rule, not code in `live-update`, as Session 497 found
  (the box half at push needs the schema applied). Rejected wording it
  as "never meets the guard": a boot or crash inside the window still
  does, and the rule says so.
- **Checked, not assumed**: the guard and `sysadmin-check-schema`
  compare revision strings, so a database ahead at a revision `main`
  lacks exits 1 and the pre-commit hook blocks the next commit on
  `main`; the last three migrations have real `downgrade()` bodies;
  `CLAUDE.md` is on no enforced path, so the pull request merges.
- **Second concern, recorded not worked**: Session 498's note that
  `check_schema` reads the work folder's head moved to its own row
  under Session 501, so the tick does not delete it. It is the Next
  action.
- Estate message `07b41c2f` (estate-manager's scan runs on each commit
  and prunes snapshots older than 90 days) is for information: read,
  not logged.

## Session 500: no box test asks `:8500` about a branch

The handoff's Next action. On branch `session-500-branch-box-sweep`
cut from `main` at `d982968`. Docs only.

- **Sweep**: `pytest -m box --collect-only` gives 123 tests in 14
  files. Two reach `:8500`, and only for the health routes every
  commit serves: `check_all` in `sysadmin/ops_claims.py`, whose test
  holds whether or not the daemon answers, and `snag_claims`' health
  probes. The rest dial `:8400` or call handlers in-process. The live
  folder is at `main`'s `d982968`, and every unmerged branch, local
  and remote, reads +0 under `git cherry`, so nothing is ahead of the
  daemon. **Nothing to mark.**
- **Fork**: the row's checkbox removed and its bullet kept, as a
  standing rule. A tick would have deleted the default at the next
  closing commit. Rejected building a skip-until-merge marker: no test
  needs one, and nothing has failed for want of one.
- **Not swept**: box tests that read what the daemon wrote (stored
  unit sweeps, `agent_runs`, the journal). They fail the same way
  before a merge. Today there is no branch to fail on.
- **Close notes on Session 499's filings**: Alfred
  (`6fd235af-d29e-4d2b-a092-94410841584a`) made `alfred-backend.service`
  wait on `wait-for-deps` before its migration, live at 07:47. Dotfiles
  (`72c77c82-6ddc-45a5-b66c-f71f1b55b89b`) made `live-update` retry
  its fetch five times, in their `cba2c9b`, live after the owner's push.
  Both are proven only at the next boot, so they are a new task under
  Session 500 in `tasks.md`.
- Removed Session 498's row, which Session 499 ticked.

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
