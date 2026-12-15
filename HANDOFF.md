# Handoff — 2026-12-15 (Session 533)

## Next action

Pick with the owner the next post-freeze work from the open snags, tasks.md's rows and ideas.md's v2 list. *(For: owner, ~15 min)*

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
- 2026-12-19, after 11:30: the first scheduled housekeeping run since
  Session 509's absolute estate-lib path (`6732972`); its clone's
  `uv sync --all-extras --frozen` exiting 0 is the live test.
- 2026-12-20: read the journal for Steam's lines since the corrected
  drop-in went in (`docs/roadmap/tasks.md`, the open row under
  Session 512).
- 2026-12-20 03:00 UTC: STATUS.md's timed prediction comes due; the
  preflight reports it, then a session re-measures it.
- 2027-02-01: the owner reads the v2 list in `ideas.md`; the
  manifest's `freeze.until` carries the same date. The same reading
  keeps or kills audit J's 18 old snags and 7 old tasks and ideas,
  listed under that row in `tasks.md`.

## Session 533: the honest reclaim figure, built

The handoff's Next action, Session 532's row in `tasks.md`.

- Alfred's check-in read energy 2, calm 2, mood 3, a low day. Nothing
  optional was asked. The closing concept waits for a day that is not
  low.
- Built on `session-532-honest-reclaim`, pull request #79, left open
  because `sysadmin/files/**` is an enforced path. `339e850`: the scan
  lists a stale folder only when no ancestor is listed
  (`SNAG-FILES-006`). `c7816e8`: stale downloads are priced at 0 MB
  with the size kept in the detail (`SNAG-FILES-008`). `660ccd5`: three
  tests moved their priced example off downloads, green before and
  after.
- Driven: both new tests failed against the pre-fix code. The
  outer-folder rule applied to the stored list of 2026-12-15 gives 26
  of 50 folders and 40,749 MB of 43,309. `pytest -m "not box"` passed
  4,789; ruff and mypy are clean; the pre-push hook passed.
- Fork: the nested folder is skipped during the scan, not filtered
  when the list is read. The stored list is already cut and its count
  column is pre-fix, and the daily scan replaces it within a day.
- The owner merged #79 as `5c4c4f0` at 17:23:17. The live update by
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

## Session 532: the ninth pick after the freeze

The handoff's Next action. Docs only.

- Alfred's check-in read energy 2, calm 2, mood 3, a low day. The pick
  was the session's whole concern, so it was put as usual, unmarked,
  with the slate cut to three. The closing concept waits for a day
  that is not low; no held-up check fell due.
- Slate, order drawn with shuf: the honest reclaim figure
  (`SNAG-FILES-006` and `-008` together), the Files tab buttons and the
  duplicate clean plan (`SNAG-FILES-007`). Left out as offered twice
  and not picked: `SNAG-CFG-009` and the nudge rung.
- The owner picked 1, the honest reclaim figure; the lean was 1.
  Reason: "Been having a few disk issues lately so would be nice to be
  able to free as much as possible". Told after: the build lowers the
  figure by about 14.5 GB and frees nothing itself.
- The build touches `sysadmin/files/**`, an enforced path, so its pull
  request will wait on the owner's merge.
- Removed from `tasks.md` Session 531's section, ticked in `9816a2f`.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 531: the disk at 84 %, read and listed

The handoff's Next action, Session 531's row in `tasks.md`.

- The climb, from the weekly disk reviews: 68.4 % on 2026-08-06, 77.2 %
  by 08-17 (about 138 GB, unattributed: only 22 GB of files born then
  survive), past 80 % on 08-31, then the steps Sessions 364, 463 and
  510 already attributed. One fill day since November, 2026-12-12.
- The owner's list, largest first, is
  `docs/review/2026-12-15-disk-what-grew-and-what-to-free.md`. Target:
  about 82 GB freed, to just under 79 %, so one 135 GB Path of Exile 2
  restage at the weekly backup sawtooth's peak (40 to 50 GB) stays
  under the 90 % line. A first draft said 70 %, adding a full
  reinstall too; no Steam manifest is armed for one today (swept
  2026-12-15), so that case was dropped. The 16.5 GB Qwen original
  came off the list: `~/models/README.md` keeps it as the source of
  the copy in service.
- Built (`d71e888`): the risk item's title and the review digest's
  sentence follow the projection's state. Rejected "Disk past N%",
  because `exceeded` includes the threshold itself. Red against the
  pre-fix code, green after.
- Pull request #76 touches `sysadmin/files/**`, an enforced path; the
  owner merged it as `4e82bfb`. `live-update` restarted the daemon
  onto it, and the live list read "Disk already at or past 80%" with
  the state `exceeded`; the schema check read `match`. Row ticked.
- Found and left: `SNAG-FILES-006` (nested folders counted twice),
  `-007` (the duplicate plan's cap) and `-008` (trash frees nothing
  until emptied).
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 531: the eighth pick after the freeze

The handoff's Next action. Docs only.

- Slate of four, order drawn with shuf: the disk at 84 %, the Files
  tab buttons, the nudge rung and `SNAG-CFG-009`. Left out as offered
  twice and not picked: `SNAG-TEST-024`, beside the five left out
  before. `SNAG-SVC-010` stays off as decided (its entry says why it
  is left); audit J's items wait for 2027-02-01.
- Measured before asking: `/` at 84 %, 251 GB free, the warning open
  since 2026-12-12; `GET /api/files/actions` titles its first action
  "Disk crosses 80% soon" while its forecast reads `exceeded`. The
  nudge rung still holds: terrible 18 days and ImbaBots 16 are
  `warning` at 8400 and `info` here.
- The owner picked 1, the disk; the lean was 1. Reason, under Other:
  "It's bit a few times the past week". Recorded in
  `docs/conventions/leans/2026-12-15-eighth-work-after-the-freeze.md`
  and the tally's eleventh row; the build is Session 531's row in
  `tasks.md`.
- Removed from `tasks.md` the two sections Session 530 ticked
  (Sessions 529 and 483).
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 530: the launcher's double page

The handoff's Next action, Session 529's row in `tasks.md`.

- Minted `estate-manager-session@mint-session-529.service` from the
  real template: a non-UUID instance exits 2 in argparse before the
  estate's database. One monitor poll (22:35:19) and the log
  aggregator later, nothing raised; cleared by a named `reset-failed`.
- Read in estate-manager's live folder: only a set-time slot whose last
  run systemd would not start pages twice (row `failed` plus launcher
  exit 1). An ordinary start ends `skipped`, which item 4 does not
  judge, so the timer's page there is the only one.
- Built (`3646f0f`, `3bec1bc`): `failure_paged_by: session_runs` on the
  launcher's entry; its check reads `degraded` when the last firing
  ended a paging row without starting it, else `critical`. Quietening
  the timer was chosen over dropping item 4's row, because the row is
  the run's outcome and the owner ruled it a push. Mutation-tested: off,
  the one-page test goes red.
- Not in the enforced paths, so the pull request merges this sitting.
- Two limits, in `docs/design/services.md`: item 4's page comes up to an
  hour after the timer's would have (hourly pull), and a crashed
  launcher can be excused by an unstarted row from `estate-sessions
  next` in the same half hour (`SNAG-SVC-010`, left).
- Driven live: the trigger read `@1797280204`, and the predicate matched
  none of the route's 203 rows over the whole history.
- Session 483's row ticked with Session 529's: its last limb was this.
- Merged as pull request #73 (`a5c402c`); the live update by hand
  restarted the daemon onto it at 22:49:33, and STATUS's deploy line and
  test count (4912) moved in a docs pull request after it.
- Seen at that preflight, not this session's: `Estate scan could not
  reach sources` (warning) opened 22:01:19, before this code went live,
  so STATUS's Alerts paragraph reads 7 against its 6. Left for a later
  sitting.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 529: the seventh pick after the freeze

The handoff's Next action. Docs only.

- Slate of four, order drawn with shuf: the double page on a failed
  session run, `SNAG-TEST-024`'s wording, `SNAG-CFG-009` and the
  nudge rung. Left out as offered twice and not picked:
  `SNAG-FILES-005` and `SNAG-SYSD-013`, beside the three left out
  before. The other open entries are decided with no sitting owed;
  audit J's wait for 2027-02-01.
- The nudge rung was re-measured before asking: terrible and ImbaBots
  are `info` here and `warning` at `:8400/api/projects/attention`.
- The owner picked 1, the double page ("Something different"); the
  lean was 2, `SNAG-TEST-024`. Recorded in
  `docs/conventions/leans/2026-12-14-seventh-work-after-the-freeze.md`
  and the tally's tenth row; the build is Session 529's row in
  `tasks.md`.
- Session 527's ticked row removed from `tasks.md`.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 528: the audit probe's third column

The handoff's Next action, Session 527's row in `tasks.md`.

- Cause, read in the live folder at `e9a3939`: `_streak_starts` selects
  `AuditRun.check_summary` as a third column so an errored check keeps
  a streak; the stand-in answered only `("id", "started_at")` and
  raised.
- Built (`2fe1553`): the stand-in answers the three-column query, and
  the two-column answer went rather than stay beside it, since the
  only estate read is the live folder. The stub route and model follow
  the live shape. A box test drives the probe at the live folder, the
  check the stubs could not make: it is red on the old probe, green on
  the new. `SNAG-ESTATE-006` reads `ok ... still holds` again.
- `snag_claims` still exits 2, on its two coverage lines (20 of 40 open
  entries carry no check, 6 declare no disposition). Session 527's
  note that the probe alone made it exit 2 was too narrow.
- Session 526's and Session 470's ticked rows removed from `tasks.md`.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 527: estate-manager's live folder, read

The handoff's Next action, Session 526's row in `tasks.md`.

- Measured first: `estate-manager-api` runs from
  `~/.local/share/estate-manager-live/service`; all five targets exist
  there, its venv imports `estate_service`, and both folders stood at
  `e9a3939`, so a green run could not tell them apart. The proof is
  the counts: 528 passed, 0 skipped, before and after, and
  `snag_claims` giving the same verdicts either side.
- Built: the row's five constants (`a034dd5`), and two more readers
  the sweep found, `ESTATE_ROOT` and `ESTATE_TREE` in two other test
  files (`86aa0e6`), split so each commit is green. Taking the two
  was chosen over logging them, because leaving them meant the suite
  read two estate trees, which the row exists to end.
- `estate_module_state`'s clean sentence now names the live folder and
  keeps "not the same as deployed", since the daemon serves the code it
  started with; a test pins that phrase. Both `git status` reads take
  `--no-optional-locks`, because the estate's deploy timer writes that
  folder.
- Found, not worked: the `SNAG-ESTATE-006` probe has failed since
  about 2026-11-18 on the estate's new `check_summary` column, so
  `snag_claims` exits 2. Logged as Session 527's row; it is the Next
  action.
- Session 526's and Session 470's rows ticked; remove them next
  closing commit.
- Merged as pull request #69 (`4be6409`); the live update by hand
  restarted the daemon onto it at 20:34:38, and STATUS's deploy line
  moved in a docs pull request after it.
- Seen at that preflight, not this session's: `llama-server degraded`
  opened 20:33:56 (0.3 GiB of `alfred-inference`'s VRAM evicted to
  GTT, the alert's remedy a restart of that unit), so STATUS's Alerts
  paragraph reads 7 against its 6. Left for the owner or a later
  sitting; restarting Alfred's inference unit is not this repository's.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 526: the sixth work after the freeze, picked

The handoff's Next action. Put four options to the owner unmarked, the
lean written and committed first (`15cc459`), its place drawn with
`shuf`: the estate work-folder paths (Session 470's row), the deploy
line after a branch hop (`SNAG-SYSD-013`), three more cut counts
(`SNAG-FILES-005`) and the JSON witness wording (`SNAG-TEST-024`, new
to a slate, chosen over `SNAG-CFG-009` for misleading three pushes to
its one).

- Left out by Session 522's rule, offered twice and not picked:
  `SNAG-TEST-023`, `SNAG-SVC-009` and the certificate expiry alert, the
  last v2 line; the question said so. Audit J's old items stayed off
  the slate for the 2027-02-01 reading.
- Lean: three more cut counts, at 3 of 4. Pick: the estate work-folder
  paths, at 1, reason "Something different". Disagree; the ninth row
  of `docs/conventions/option-trial.md`.
- The build is the row under Session 526 in `tasks.md`; it measures
  the live folder and sweeps for other readers of the work folder
  before repointing.
- Estate message `1900f73d-829e-43e5-bc88-bf541480e60b` (ours, to
  Alfred, deploy through `alfred-live.service`): closed by Alfred
  2026-12-14 17:41 UTC, "Logged as Alfred tasks.md row 574 (commit
  3ff5185a) ... Not yet built; the done route will name its commit."
  It only names where they logged it, so nothing is ticked; Session
  525's row now waits on the done note rather than the close.
- Session 524's ticked row removed from `tasks.md` (git keeps it).
- The handoff was 532 lines, over estate rule 2's 500; Sessions 509 to
  518 removed (git keeps them). Session 509's one dated check, the
  2026-12-19 housekeeping run, moved to the Scheduled action.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 525: the Alfred update window, built

The handoff's Next action, Session 524's row in `tasks.md`.

- Measured first: Alfred's `live-update` (live folder `85c17f7f`) still
  pauses the same three timers. Since 2026-12-05 03:34 (the journal's
  start) `alfred-evaluate.timer` stopped 27 times: 3 at shutdown, 24 by
  `live-update`, of which `alfred-live.service`'s journal shows 1. The
  other 23 were by-hand runs, which Alfred's `CLAUDE.md` asks for after
  a merge. The one incident since 2026-12-02, three criticals at
  2026-12-12 15:24:47, was by hand, so the row's signal would have
  caught none of it.
- Put to the owner unmarked, lean committed first (`abaf5a9`), place
  drawn with `shuf`: the script's lock file, re-read before critical,
  Alfred deploys through the unit, the unit only. Lean: the lock file,
  at 1. Pick: Alfred deploys through the unit, at 3, reason "One deploy
  path". Disagree; the eighth row of `docs/conventions/option-trial.md`.
- Filed at Alfred: `1900f73d-829e-43e5-bc88-bf541480e60b`, asking its
  sessions to deploy by `systemctl --user start alfred-live.service`.
  The hold was built now rather than after their answer, because the
  code does not depend on it.
- Built (`2492508`): `updated_by` on `ServiceEntry`, refused at load
  where nothing reads it; an inactive timer reads `degraded` while the
  updater is `activating`, with one re-read when it is idle; the
  restart held, not spent. Declared on `alfred`, `alfred-frontend` (its
  rebuild runs up to 600 s, a second entry the row did not name) and
  the three timers. 11 tests; 4 go red with the hold and the re-read
  mutated off.
- Rejected: keying on `active` (a `RemainAfterExit` oneshot would hold
  for ever) and `skipped` for the excuse (never escalates if a run
  hangs).
- Session 524's row ticked; remove it next closing commit. A follow-up
  row under Session 525 waits on Alfred's close note.

## Session 524: the Alfred update window, picked

The handoff's Next action. Put four options to the owner unmarked, the
lean written and committed first (`fc0870f`), its place drawn with
`shuf`: the Alfred update window (v2), estate-manager's work-folder
paths (Session 470's row), three more cut counts (`SNAG-FILES-005`),
and the deploy line after a branch hop (`SNAG-SYSD-013`).

- Left out by Session 522's rule, offered twice and not picked:
  `SNAG-TEST-023` (three times) and `SNAG-SVC-009` (twice, and in a
  bundle once); the question said so. Audit J's old items stayed off
  the slate for the 2027-02-01 reading.
- Lean: three more cut counts, at 3 of 4. Pick: the Alfred update
  window, at 1, reason "Alfred matters most". Disagree; the seventh row
  of `docs/conventions/option-trial.md`.
- The build is the row under Session 524 in `tasks.md`; it measures
  first which timers Alfred's live update stops, from the script in the
  live folder, because Session 476's three are twelve days old.
- Session 522's ticked row removed from `tasks.md` (git keeps it,
  `c509c45`).
- Estate message `1242c2d2-4f08-47e7-b402-4cadca65b037` (ours, to
  Alfred, the duplicate count's step): closed by Alfred 2026-12-14
  08:35 UTC, "Read; nothing owed": no Alfred code reads
  `duplicate_groups`, only recorded fixtures and a key list in their
  `docs/external/briefing_producers.md`. No task logged there; nothing
  to tick here.
- Estate messages `8223d8b2` and `91fc535c` still open, for
  information, not logged.
- Seen, not worked: `High disk usage on /` open since 2026-12-12 at
  84% (256 GB free).

## Session 523: the duplicate group count built, merged, SNAG-FILES-004 closed

The owner merged pull request #63 as `a049db0`. Live update by hand at
21:59:57, daemon up at 22:00:09; the first scan after it, at 22:03:33,
stored 24,269 against 200 before. `findings_count` 29,615 → 53,684.
Snag closed, Session 522's row ticked (remove it next closing commit).

The handoff's Next action. One branch,
`session-523-duplicate-group-count`, cut from `main` at `053a620`;
pull request #63, left open because `sysadmin/files/**` is on
estate-manager's enforced paths.

- Measured first, as the row asked: every reader of
  `duplicate_groups_count` wants the full figure (recommendations,
  disk review, five routes, the tray, the briefing). Outside, Alfred
  passes the briefing metric into the morning digest; filed for
  information before the merge, `1242c2d2-4f08-47e7-b402-4cadca65b037`.
  `896b20c`'s message says no outside reader exists: its sweep missed
  two repositories' paths, and the message stands as pushed.
- Code in `896b20c`: `_scan` returns `duplicate_groups_total`, taken
  before the cut to 200; `_execute` stores it. Four tests drive 201
  groups through `_execute`; two go red at 200 on the old line.
- Driven from the branch, not stored: 200 listed, 24,269 counted.
- Expected after the merge: the run's `findings_count` rises by about
  24,000, and the first disk review and `/report/delta` show a one-off
  step from 200. Not suppressed (`docs/design/files.md`, last section).
- Rejected: a column for the reclaim total over all groups, which needs
  a migration and was not in the row.
- Second concern, recorded not worked: `SNAG-FILES-005`, the same
  defect in `empty_dirs_count` (200), `similar_folders_count` (100) and
  `stale_files_count` (500); a row under Session 523 in `tasks.md`.
- Sessions 506 and 507's sections dropped to keep the handoff under 500
  lines (git keeps them).
- Postflight: suite green under the vacuous-guard gate; STATUS.md's
  test count moved to 4891. Left stale: its Alerts paragraph, which
  names 3 open rows while `llama-server degraded` opened at 20:24 UTC
  (Session 508's Deadlock pattern) and `Estate scan could not reach
  sources` at 22:01:09, a minute after this session's restart; not
  read, not this session's concern.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 522: the duplicate group count, picked

The handoff's Next action. Put four options to the owner unmarked, the
lean written and committed first (`fb4e689`), its place drawn with
`shuf`: silent failed-timer advice (`SNAG-SVC-009`), the duplicate group
count (`SNAG-FILES-004`), Alfred's update window (v2), and unseen
database tests (`SNAG-TEST-023`). The certificate expiry alert was left
out, offered twice and not picked; the question said so.

- Lean: unseen database tests, at 4 of 4. Pick: the duplicate group
  count, at 2, reason "Finishes the last work". Disagree; the sixth row
  of `docs/conventions/option-trial.md`.
- The build is the row under Session 522 in `tasks.md`; it measures
  the readers of `duplicate_groups_count` first, because the run's
  `findings_count` sums it and would jump by about 24,000.
- Session 519's two ticked rows removed from `tasks.md` (git keeps
  them, `fd111ce`).
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 521: the true duplicate figure stored, SNAG-FILES-003 closed

Started from `main`'s handoff, whose Next action still named the build:
Session 520's closing records sit on its unmerged branch. Found the
branch and pull request #60 before writing code, so nothing was built
twice. Added the one figure Session 520 left unmeasured, on its branch:
the full read near cold takes 27.4 s, against 9.2 s warm by the same
script (`docs/design/files.md`, the last section). The scan's own runs
take 116 to 146 s.

- The owner merged pull request #60 as `01c9292`. Moved live by hand
  (`sysadmin-assistant-live.service`) at 19:09:48; the migration check
  matched at schema 021.
- The first scan after it, 19:13:22, 154 s: the top 50 groups sum to
  5,975 MB, the branch's figure exactly, against 7,011 MB from the
  14:53 scan and 7.9 GB on 2026-11-12; all 50 keyed by SHA-256.
  `/api/files/actions` reads "frees at least 5.8 GB". `SNAG-FILES-003`
  closed; both rows under Session 519 in `tasks.md` ticked.
- Session 505's section dropped to keep the handoff under 500 lines
  (git keeps it).
- Left: `SNAG-FILES-004`, the group count still reading 200. The Next
  action goes to the owner, as after Session 518.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.

## Session 520: true duplicate figures built, merge pending

The handoff's Next action. One branch, `session-520-true-duplicates`,
cut from `main` at `6d9708e`; pull request #60, left open because
`sysadmin/files/**` is on estate-manager's enforced paths.

- Priced before building, by driving the agent's own walk: 26,522
  fingerprint groups, 63,318 inodes, 19.8 GB of full reads, 18 s with a
  warm page cache; the cold cost is Session 521's. The row said the
  scan is weekly; it runs every 24 hours and after each daemon start.
- Code in `95f1d59`: the scan confirms each fingerprint group with the
  planner's helper, moved into `agent.py` to avoid an import cycle;
  `hash` is the full-content digest, `count` the distinct copies.
- Found while pricing: 253 candidate paths were symlinks, which the
  scan's `stat()` follows and the planner's walk skips. The scan now
  skips them too, so the fix covers symlinks as well as hardlinks.
- Rejected: skipping the full read for files of 1 MB or less, whose
  fingerprint already covers the whole file. It saved 1.7 of the 18 s
  and needs a second code path beside the one the planner trusts.
- Driven from the branch, not stored: top 50 sum to 5,975 MB against
  7,011 MB pre-fix today; all groups 9.06 GB against 12.39 GB. The
  stored reading after the merge is a task under Session 519.
- Second concern, recorded not worked: `SNAG-FILES-004`, the stored
  group count is always 200 because the scan truncates before counting.
- Estate: `33a638a3` (Session 518's filing to venture-assistant) was
  closed with a note: venture-assistant's `af54e2b` adds `--cache-ram 0`
  to both chat units, which removes the per-request prompt-cache
  listing; about 16 info lines per request remain. Nothing to tick:
  the filing was for information. `8223d8b2` and `91fc535c` still open,
  for information, not logged.
- Sessions 503 and 504's sections dropped to keep the handoff under 500 lines
  (git keeps it).

## Session 519: true duplicate figures picked

The handoff's Next action. One branch, `session-519-third-pick`, cut
from `main` at `e09dd2f`. Docs only.

- Four options put to the owner unmarked: `SNAG-FILES-003` (duplicate
  figures counting hardlinks), `SNAG-TEST-023` (database tests no push
  half runs), `SNAG-SVC-009` (no advice row for a failed run whose
  state was reset) and the v2 certificate-expiry alert. Lean 2,
  `SNAG-TEST-023`, drawn into slot 2; the owner picked 1, "It already
  bit". Record:
  `docs/conventions/leans/2026-12-13-third-work-after-the-freeze.md`.
- Not built here: the pick was this session's concern. The row under
  Session 519 in `tasks.md` holds the measurement owed first (the cost
  of a full read per weekly scan) and the done test.
- Left off the list: the Session 470 row (three readers of
  estate-manager's work folder), the Alfred updater window and the P4
  snags opened since November, none of which has bitten. Older open
  snags were not re-read this session; audit J's 18 wait on 2027-02-01.
- `tasks.md`: Session 517's row, ticked last session, removed.
- STATUS.md's deploy claim refreshed for the postflight: the daemon
  restarted at 14:49:38 on the timer's live update to `a62e2c5`.
- Estate messages: `8223d8b2` and `91fc535c` still open, for
  information, not logged.
- Session 502's section dropped to keep the handoff under 500 lines
  (git keeps it).
