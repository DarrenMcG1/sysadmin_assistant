# Handoff — 2026-12-24 (Session 549)

## Next action

Delete the five retired files from `scripts/` that estate message `bcd6326c` names, with their mentions: its row in `docs/roadmap/tasks.md`. *(For: session)*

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

## Session 544: Python 3.12 pinned for fresh clones

Opened on the Next action. The inbox is empty.

- **`f7578fb`** adds `.python-version`, reading 3.12. The launcher's own
  step, `uv sync --all-extras --frozen`, in a fresh clone: Python 3.14.7
  and 7 failures before, 3.12.12 and the six coverage-arc tests passing
  after.
- **The seventh failure is estate-manager's to fix**: the clone's venv
  lacks `estate_service`. Filed as
  `32515849-a2c7-40d4-a03a-4b55282809b0`, asking for a second setup
  step in its `service/sessions.yaml`; a row in `tasks.md` waits on it.
  With that install run by hand, the `not box` half passes, 4,689.
- **Fork**: 3.12, not 3.12.12. It matches `scripts/live-update` and
  leaves `ci.yml`'s `UV_PYTHON` the only patch-level pin to move.
  Rejected: `estate_service` as a declared dependency, which would bring
  its own dependencies into the lockfile.
- **A rehearsal clone must be named `sysadmin_assistant`**: in a folder
  named `clone`, six tests in `tests/test_estate_docs_notice.py` fail,
  and in one with the right name they pass.
- Pull request #97.

## Session 543: STATUS.md's three failing claims

Opened on the Next action. Docs only. The inbox is empty.

- **The daemon start was a boot**, not a deploy: shut down 21:04 on
  2026-12-18, up at 09:37:05 on 2026-12-19, daemon active at 09:37:22.
- **Three alerts are open, not the row's two**: `High disk usage on /`,
  `Estate project next actions idle` (the roll-up that replaced the five
  per-project rows on 2026-12-16; seven projects idle) and `llama-server
  degraded`, opened 20:32 UTC on 2026-12-21 after a Deadlock session and
  still open, 1.0 GiB evicted. That last one closes on its own, so the
  count will drift when it does.
- **Fork**: the Deploy paragraph's list of eleven earlier restarts was
  cut to the last deploy, not extended, since the block says to rewrite
  a claim in place; git keeps the list.
- **Stacked, recorded, not worked**: the postflight's vacuous-guard gate
  flags one assert of Session 540's, `SNAG-TEST-026` in the snag list.
- Pull request #96.
- The oldest sections, Sessions 528 to 531's pick, are removed here to
  bring this file under the estate's 500 lines.

## Session 542: the docs index names the weekly summaries

Opened on the Next action. Docs only. The inbox is empty.

- **#94** merged as `e16937a`: one entry in `docs/README.md` for
  `docs/weekly/`. **#91**, the summary for 2026-W51, then merged as
  `9cc4e18`, on project-manager's ADR-0062 §10 (the Review tab's
  decision record), which has the weekly file merged on trust.
- **Fork**: the index line went in a pull request of its own, not onto
  #91's branch, whose brief allows the week's file alone.
- **A closed and reopened pull request was tested against the old
  `main`.** GitHub's run on #91 checked out its cached merge into
  `037245f` and failed again; `gh pr update-branch 91` (merge commit
  `4f31b89`) gave the run that passed. The checkout step's log line
  "Merge X into Y" says which `main` a run tested.
- The ticked rows of Sessions 541 and 512 are removed from `tasks.md`;
  the Steam figures for the 2027-01-12 question are in the next entry.

## Session 541: the two readings due 2026-12-20

Opened on the Scheduled action's two overdue lines. Docs only. The inbox
is empty.

- **The Steam drop-in held, by count**: 0 `pressure-vessel-wrap`, 0
  `steam` and 0 `glXGetMscRateOML` lines since 2026-12-13 06:54:20
  UTC, over 6 Steam starts; before it, the same queries count about
  11.5 M. Session 512's row is ticked with the figures. Whether the
  pick held up stays the owner's answer on 2027-01-12.
- **The timed prediction held and was replaced.** The 9 instants of
  2026-11-25 are gone; 12 new ones keep the test's specimen. The new
  date, 2027-01-07 03:00 UTC, is from the newest row's `ingested_at`
  (2026-12-07 11:43:37) and the purge's strict `<`, read off the
  2026-12-20 run's logged cutoff.
- **Fork**: replaced the prediction rather than deleting it, because
  `test_the_block_states_at_least_one_prediction` needs one.
- **Stacked, recorded, not worked**: three other opening-block claims
  fail (daemon start, alert count, an unnamed open row), a row under
  Session 541 in `tasks.md`.
- **The Next action changed** from `none`: the docs-index row from the
  2026-12-19 run can start now, and was missed by that line.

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

## Session 540, continued: the Flutter skip and the zero item, live

- The owner merged #88 as `0df2dec` at 17:45:38 UTC. `live-update`,
  started by hand, restarted the daemon onto it; the schema check read
  `match`.
- The daemon's scan at 17:49:51 stored the new figures, and
  `GET /api/files/actions` read "Deduplicate 1595 groups", fifth in the
  list. The row is ticked; `SNAG-FILES-010` and `SNAG-FILES-012` are
  closed, the second on its test, since the box's clean still reaches
  something.
- No eligible item is left from the picks after the freeze, and the
  first dated reading is under Scheduled action, so the Next action is
  `none`. Nothing in `tasks.md`, `snag_list.md` or
  `ideas.md` waits on the owner and can start now.

## Session 540: the Flutter skip and the zero item, built

The handoff's Next action, Session 539's row in `tasks.md`.

- Measured first: an uncapped dry run planned 9,980 copies, 350.0 MB,
  7,825 of them (103.5 MB) under `~/fvm`, every keeper there too. The
  only `.git`-named directory in the plan was `~/fvm/cache.git`.
- Fork: `fvm` joins `DUPLICATE_SKIP_DIR_NAMES`. Rejected: a rule for
  any `*.git` directory, which would guard nothing on this box.
- Fork: no duplicates item when the clean reaches nothing. Rejected: an
  item with no clean in its action.
- Built on `session-540-fvm-and-zero`: `92921dc` (the skip) and
  `fae1c21` (the zero item). Dry run after: 2,155 copies, 246.6 MB,
  none under `~/fvm`; the scan read 1,595 groups, equal to it. Four
  tests fail against the old code.
- `sysadmin/files/**` is an enforced path, so the pull request waits
  on the owner's merge. After it, the item reads "Deduplicate 1595
  groups" once the daemon's next scan runs (every 24 hours).
- No reader outside this repository reads `/api/files/actions`
  (re-swept), so no filing.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 539: the twelfth pick after the freeze

The handoff's Next action.

- Only two items were left eligible: `SNAG-FILES-010` (the Flutter
  toolchain in the duplicate clean, its last offering) and
  `SNAG-FILES-012` (the item at zero, new). Pinning the files routes
  and the pause were each offered twice and are off; the rest are
  audit J's, held for 2027-02-01, or decided with no sitting owed.
  The record lists every exclusion.
- Offered as three (either one, or both together). The owner picked
  both: "If they can go together we may as well kill 2 birds with 1
  stone". The lean was the Flutter skip alone; disagree.
- After this build no eligible item is left, so the next pick's Next
  action is the first dated reading that falls due, unless the owner
  names something.

## Session 538, continued: the reachable duplicate count, live

- The owner merged #85 as `b7b0cd7` at 23:08:02 UTC. `live-update`,
  started by hand, moved the daemon onto it; the schema check read
  `match`.
- `POST /api/files/scan` answered 401 (it needs the token), so the
  scan that settled the row was the daemon's own, at 23:12:03 after
  the restart. Before it, the stored audit showed the old wording, the
  fallback for an audit without the key, as built.
- `GET /api/files/actions`: "Deduplicate 7941 groups", 9,980 copies
  holding 350 MB, the scan's 24,353 groups in the detail; the item
  ranks fourth. The row is ticked and `SNAG-FILES-011` is closed.
- Still open: `SNAG-FILES-010` (the Flutter toolchain) and
  `SNAG-FILES-012` (the item at zero).

## Session 538: the reachable duplicate count, built

The handoff's Next action, Session 537's row in `tasks.md`.

- Measured first: an uncapped dry run of the clean reached 7,941
  groups, 9,980 copies, 350.0 MB, in 4 s.
- Fork: the scan counts the reachable part by the clean's own rule and
  stores it beside its own figures (`duplicates_reachable`); the item
  is titled by it. Rejected: a dry run at read time, which walks and
  hashes the home folder on every read of the action list.
- Built on `session-538-reachable-duplicates`: `1bb6df4` (the scan; the
  clean's pruning rule moved to `agent.py`) and `a5907e5` (the item).
  The live scan matched the dry run in all three figures; the title
  test failed against the old code. Pull request #85, left open for the
  owner's merge, because `sysadmin/files/**` is an enforced path.
- The first push was refused on the pin of `projects_root`'s readers:
  the scan is an eighth. `0da1644` moves the pin, and `9a6f9b3` says so
  in `CLAUDE.md`.
- Rendered after: the item falls from second to fourth, ranked by what
  the clean reaches. Found and left: `SNAG-FILES-012` (the item at zero
  reads "Deduplicate 0 groups"), and the weekly review prints 24,354
  and 7,941 with no line between them (`docs/design/files.md`).
- After the merge the stored audit predates the key, so the item keeps
  its old wording until the next scan (every 24 hours) or a
  `POST /api/files/scan`.
- No reader outside this repository computes from `/api/files/actions`,
  so no filing.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 537: the eleventh pick after the freeze

The handoff's Next action.

- Four options, unmarked, the lean drawn to place 2
  (`docs/conventions/leans/2026-12-15-eleventh-work-after-the-freeze.md`).
  The owner picked the reachable duplicate count (`SNAG-FILES-011`):
  "just went with a to keep the building going". The lean was the
  Flutter toolchain (`SNAG-FILES-010`): disagree. Its row is in
  `tasks.md`, and the tally reads 14 rows, 5 agree.
- Pinning the files routes and the pause were offered a second time and
  not picked, so they join the left-out list.
- Left out, with no change here: the live `llama-server degraded`
  warning (17:11:50, 0.3 GiB of `alfred-inference.service`'s VRAM
  evicted to GTT). The alert works as built; its remedy is a restart
  of Alfred's unit.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 536: the duplicate clean, live

The handoff's Next action, Session 534's row in `tasks.md`.

- The owner merged #82 as `cf09cd3` at 18:57:33 UTC. The timer's live
  update restarted the daemon onto it at 19:00:19, and the schema check
  read `match`; no update by hand was needed.
- `GET /api/files/actions`, on the scan of 19:04:26: "Deduplicate 24354
  groups" at 0 MB, the detail keeping the 5.8 GB and saying the clean
  reaches only part, the action naming the Trash step; 40,748.8 MB
  reclaimable in all, every megabyte of it the rebuildable folders. The
  row is ticked, and `SNAG-FILES-007` and `-009` are closed.
- Still open from the build: `SNAG-FILES-010` (the Flutter toolchain)
  and `SNAG-FILES-011` (the scan's count).
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 535: the duplicate clean, built

The handoff's Next action, Session 534's row in `tasks.md`.

- Measured first: of the stored 50 duplicate groups (5,974.6 MB), 37
  lie wholly under `~/projects` (4,830.7 MB), which the clean never
  enters; 8 in Wine prefixes, 4 in game folders, 1 mixed.
- Built on `session-535-duplicate-clean`, pull request #82, left open
  because `sysadmin/files/**` is an enforced path. `a975ba9`: the plan
  is ranked by size before the cap and skips `drive_c` and `Games`.
  `7a0d5aa`: the duplicates item is priced at 0 MB with the size and
  the Trash step in the detail. Four tests red against the pre-fix
  code; the pre-push hook passed.
- Dry run after: 200 operations, 154.1 MB, none in Wine or game
  folders; uncapped, 350.0 MB. So the clean frees about a third of a
  gigabyte, after the Trash is emptied; the 5.8 GB was never in reach.
- Fork: the skip names are a code constant beside
  `PROTECTED_DIR_NAMES`, not a `config.yaml` key; rejected because a
  key fans out into `config_keys.py` and its tests, and the names are a
  safety property.
- Found and left: `SNAG-FILES-010` (the Flutter toolchain under `~/fvm`
  is still planned) and `SNAG-FILES-011` (the scan counts groups the
  clean cannot reach).
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 534: the tenth pick after the freeze

The handoff's Next action.

- The owner picked the duplicate clean (`SNAG-FILES-007` with
  `SNAG-FILES-009`), for "Free more disk". The lean was the same
  option; the record is
  `docs/conventions/leans/2026-12-15-tenth-work-after-the-freeze.md`,
  row 13 of `docs/conventions/option-trial.md`.
- Fork: the Files tab buttons, offered twice, joined the left-out list;
  a pause until the 2027-02-01 reading was offered for the first time
  and not picked.
- The build is Session 534's row in `tasks.md`. It touches
  `sysadmin/files/**`, an enforced path, so its pull request waits on
  the owner's merge.
- Live on 2026-12-15: the action list prices "Deduplicate 24347 groups"
  at 5,974.6 MB; `/` is 84 % full, 252 GB free.
- Trimmed this file from 516 lines to under 300, keeping Sessions 528
  to 534; git keeps the rest.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 533: the honest reclaim figure, built

The handoff's Next action, Session 532's row in `tasks.md`.

- Built on `session-532-honest-reclaim`, pull request #79, left open
  because `sysadmin/files/**` is an enforced path. `23e4d16`: the scan
  lists a stale folder only when no ancestor is listed
  (`SNAG-FILES-006`). `2f82595`: stale downloads are priced at 0 MB
  with the size kept in the detail (`SNAG-FILES-008`). `abb29fa`: three
  tests moved their priced example off downloads, green before and
  after.
- Driven: both new tests failed against the pre-fix code. The
  outer-folder rule applied to the stored list of 2026-12-15 gives 26
  of 50 folders and 40,749 MB of 43,309. `pytest -m "not box"` passed
  4,789; ruff and mypy are clean; the pre-push hook passed.
- Fork: the nested folder is skipped during the scan, not filtered
  when the list is read. The stored list is already cut and its count
  column is pre-fix, and the daily scan replaces it within a day.
- The owner merged #79 as `3719a5a` at 17:23:17. The live update by
  hand restarted the daemon onto it at 17:23:55, and the schema check
  read `match`. The daemon's first scan, at 17:27:50, stored 40 stale
  folders, none nested, 40,749 MB. `GET /api/files/actions` read
  46,723 MB reclaimable, down from 61,217 MB, with downloads at 0 MB.
  The row is ticked, and `SNAG-FILES-006` and `-008` are closed.
- `POST /api/files/scan` answered 401: it needs the token. The scan
  that settled the row was the daemon's own scan after the restart.
- Found and left: `SNAG-FILES-009`, the duplicate clean's trash has the
  same defect as downloads (5.8 GB priced, nothing freed until the
  Trash is emptied).
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.
