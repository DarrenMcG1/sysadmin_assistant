# Handoff — 2026-12-13 (Session 512)

## Next action

Declare `aim: none` in `.project.yaml` with a `decisions:` entry saying why, the first open row under Session 511 in tasks.md. *(For: session)*

## Scheduled action

- 2027-01-04: ask the owner whether the sweep-witness pick held up
  (`docs/conventions/option-trial.md`, the first row).
- 2027-01-07: ask the owner whether the first pick after the freeze
  held up (`docs/conventions/option-trial.md`, the second row).
- 2027-01-12: ask the owner whether the Steam drop-in pick held up
  (`docs/conventions/option-trial.md`, the third row).
- 2026-12-20: read the journal for Steam's lines since the corrected
  drop-in went in (`docs/roadmap/tasks.md`, the open row under
  Session 512).
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 512: the Steam drop-in, corrected and checked

The handoff's Next action, Session 511's owner row. Two branches cut
from `main`: `session-512-steam-drop-in-check` at `532e776`, merged as
pull request 49, and `session-512-steam-drop-in-holds` at `3922627`.
Docs only.

- **Placed and checked**: the owner wrote `quiet.conf` at 05:52:30 UTC
  on 2026-12-13 and opened Steam at 05:52:59. The drop-in loaded and
  Steam's logger `srt-logger` was skipped, but the unit stored 112
  lines in its first 33 seconds and 146 in five minutes, 28 of them
  the web helper's, on a journal stream named `pressure-vessel-wrap`,
  Steam's container launcher.
- **Why**: with standard error on `/dev/null`, the launcher chain
  opens a journal stream in its place; the Steam client's and the web
  helper's standard error read `socket:`, the start script's
  `/dev/null`. Session 511's stand-in mimicked `steam.sh` line 199
  with a shell and never ran the launcher.
- **What was driven**, on throwaway transient units with the real
  launcher `srt-client-container` running a shell in place of the
  Steam client: the file as placed stored 200 of 200 lines of standard
  error; with the launcher's switch `SRT_LOG_TO_JOURNAL=0`, 200 of
  200; with `file:/dev/zero` for both outputs, 0 of 200 and then 0 of
  400 twice. That the launcher swaps only on `/dev/null` is a reading
  of those counts, not read in its code.
- **Handed over**: the corrected command, the same file with
  `file:/dev/zero` for both outputs
  (`docs/conventions/leans/2026-12-12-steam-journal-flood.md`, the
  2026-12-13 section).
- **Driven on real Steam**: the owner placed it at 06:47:45, after
  Dota 2 closed, and reopened Steam at 06:54:20. Standard output and
  standard error read `/dev/zero` on all 16 processes read down the
  chain, and the unit stored 0 lines in its first 64 seconds, against
  112 in 33 seconds on the first file. One line a start is left,
  `steam-runtime-steam-remote`'s "Steam is not running".
- **Not read**: a game scope, and a flood day. The flood came on four
  of the eight days Session 511 measured; the later reading is a row
  in `tasks.md`, on or after 2026-12-20.
- **Rejected**: writing the file from here, as in Session 511; ticking
  Session 511's check row, since the check ran and failed, so it moved
  to Session 512 rewritten; two lighter stand-ins,
  `steam-runtime-supervisor` and `pv-adverb`, which stored 0 of 200
  under the file as placed and so did not reproduce the fault.
- **Estate messages**: none open.

## Session 511: the owner ruled on Steam's journal flood

The handoff's Next action, Session 507's owner row. On branch
`session-511-steam-flood-ruling` cut from `main` at `ec95da0`. Docs only.

- **The ruling**: the drop-in for Steam, because he does not need
  Steam's logs. Lean was the Steam setting (GPU rendering in web views
  off), at 2 of 4; result disagree
  (`docs/conventions/leans/2026-12-12-steam-journal-flood.md`).
- **What decided the drop-in's shape**, driven on a stand-in transient
  unit `app-floodtest@…`, removed after: a template drop-in loads on a
  transient instance; `LogRateLimit*` and `LogLevelMax` load and are
  ignored for a user unit (2,000 of 2,000 and 500 of 500 stored); null
  output alone leaves Steam's logger `srt-logger` writing 200 of 200,
  since it opens a journal stream of its own, and no `SRT_*` variable
  stops it; `STEAM_RUNTIME_LOGGER=0`, which `steam.sh` line 199 reads
  to skip the logger, with null output stored 0 of 200.
- **Rejected**: writing the drop-in from here, since this repository
  does not write Steam's unit config; restarting Steam to test it, since
  a game scope was running.
- **Not yet driven on real Steam**; the check is a task row.
- **Estate messages**: `4f6bec9d` (declare `aim:`) and `88251b9e`
  (write the freeze's `lifted:`) logged as tasks; `d9d34301` read and
  closed with nothing to do, since `sysadmin.service` restarted at 19:59
  after the `aim` key went live.

## Session 510: Steam filled `/`, and four games can do it again

The handoff's Next action, estate message `9e11dc47` from alfred-glance.
On branch `session-510-disk-full` cut from `main` at `269daa8`. Docs only.

- **What filled it** (Steam's `logs/content_log.txt` against
  `resource_snapshots`): Baldur's Gate 3's scheduled update at 04:52 UTC
  found its files missing and re-downloaded the whole game, exactly
  144.9 GiB; Path of Exile 2's update from 10:35 staged a full 135 GB
  copy beside the install, and `/` read 100.0 % from 10:54 to 11:04.
- **What freed it**: the Baldur's Gate 3 folder was deleted by hand at
  about 11:07:57, while Filelight was open, with Steam's manifest left
  behind (155.2 GiB, about 10 GiB of it unaccounted for); Path of Exile
  2's commit at 11:26:50 deleted its old copy (84.4 GiB). The actor is
  inferred: the owner's shell history and every Claude transcript in
  that window show no delete.
- **Left armed**: four manifests claim games whose folders are gone or
  empty, 408.9 GiB in all; the owner's row in `tasks.md`. Rejected:
  editing or removing the manifests from here, which changes the
  owner's Steam library; and a new check, because `Critical disk usage
  on /` fired at 05:04 and again at 11:24 as built.
- STATUS.md's disk paragraph now dates the open row to 11:29:47 on
  2026-12-12, not 2026-11-09; the claims check reads `ok` throughout.
- **The owner uninstalled the four games** the same evening (pull
  request #46 then merged); a sweep of every manifest against its
  folder finds none missing or empty, and `/` has 231 GiB free.
- The daemon restarted at 19:59:00 from `sudo systemctl restart
  sysadmin.service` in a terminal in estate-manager's folder, not from a
  deploy; STATUS.md's Deploy paragraph now says so.

## Session 509: a scheduled clone can build this repository

The handoff's Next action. On branch `session-509-estate-lib-path` cut
from `main` at `a44bbc1`.

- **The fix** (`6732972`): `pyproject.toml` and `uv.lock` name
  estate-lib by the absolute path
  `/home/gaddi/.local/share/estate-manager-live/lib`, as Alfred does.
  Rejected: keeping it relative, since this tree is built at four
  depths under the home folder (work folder, live folder, scheduled
  clone, second-run clone) and one relative path reaches the library
  from one of them; an estate-side link or a changed setup step, which
  estate-manager declined in message `2b4bba67` and which would be a
  write into another repository's runtime config.
- **CI** now makes `/home/gaddi` on the runner with `sudo` and links
  the estate-manager checkout there. The old "without sudo" reason was
  a preference: the workflow already runs `sudo apt-get`.
- **Tested**: in a fresh clone seven levels under the scratchpad,
  `uv sync --all-extras --frozen` (the launcher's exact step) exits 0
  on the branch and `estate` imports from the live folder; `main` in the
  same clone exits 2 with the scheduled run's `Distribution not found`.
  The pull request's CI is the test of the runner link.
- **The critical row** `Scheduled session failed: sysadmin-assistant
  (b8446709)` is now named in STATUS.md's Alerts block, with a
  paragraph. It closes on its own about 09:30 UTC on 2026-12-13, 22
  hours after the run ended (`judge_session_runs`), and the block's
  count then reads one high until a session moves it. The claims check
  read `ok` on every line after the edit.
- `scripts/live-update` and `install-live.sh` still leave estate-lib
  out of the sync and install it with `uv pip`; that is still correct
  and is no longer needed. Only the comment changed (`84bcc16`).
- The first real test is the next housekeeping run here, no earlier
  than 11:30 on 2026-12-19.
- **Merged** as pull request #44 (`a935676`), CI green. The live
  folder's update, started by hand, synced its venv and restarted the
  daemon at 17:18:48; STATUS.md's Deploy paragraph says so (pull request
  #45), and estate message `2b4bba67` is marked done.

## Session 508: `llama-server degraded` follows Deadlock

The handoff's Next action. On branch `session-508-llama-evictions` cut
from `main` at `8b8f7d7`. Docs only.

- **The finding**: all 10 eviction rows since `game_spans` began on
  2026-11-12 opened while Deadlock was running, measured by joining
  each row's `created_at` to the spans covering it with no margin; the
  11th row since then (01:09 on 2026-11-23) was a GPU context older
  than a reset. The row closes on its own; STATUS.md's Alerts block
  now has a paragraph saying so, written as the boot rows' paragraph
  is. Rejected declaring the title flapping: that only sets an open row
  aside from the count, and the row is closed now.
- **Two concerns found and logged, not worked**, as Session 508's rows
  in `tasks.md`: a `critical` row for this repository's scheduled
  session, whose clone failed `uv sync` because `pyproject.toml` names
  estate-lib by a path relative to a folder two levels under the home
  folder; and estate message `9e11dc47` from alfred-glance, `/` full at
  11:05, with this repository's own readings of the morning added.
  The message is closed, its note naming the task.
- **The inbox emptied, at the owner's ask.** Estate-manager's
  `2b4bba67`, the same `uv sync` failure seen from the launcher, is
  cited in that task row with what it adds, and closed. The three
  for-information messages were read and closed rather than logged as
  tasks, since they ask nothing: `07b41c2f` (the scan runs on each
  commit; a `purge:` error is the 04:30 snapshot purge failing),
  `671e2471` (a `timed` run kind, which our judge prints as it prints
  any other) and `69d16d11` (`freeze.lifted`; its window closed when
  the daemon restarted at 19:54 on 2026-12-11, after the merge at 11:17).
- **The claims check still reads `no`** on alerts and open titles,
  for the critical row; it is the Next action.
- Ticked Session 507's second row; removed Session 504's, ticked by
  Session 507. Sessions 496 to 492 deleted from this file to keep it
  under 500 lines; they are in git at `8b8f7d7`.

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

