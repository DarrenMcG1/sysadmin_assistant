# Tasks & Sessions

> **Quick Reference**: See [STATUS.md](STATUS.md) for overall project status
>
> **Related**: [snag_list.md](snag_list.md) | [ideas.md](ideas.md)
>
> **Last Updated**: 2026-12-14
>
> **Archive**: Sessions 344 and earlier are in [archive/completed_2026-10-19.md](archive/completed_2026-10-19.md).

---

## Session 525: the Alfred update window, built (2026-12-14)

The measurement Session 524's row asked for: the script still pauses
the same three timers; 23 of 24 pauses since 2026-12-05 were by-hand
`live-update` runs, among them the one incident (three criticals,
2026-12-12 15:24:47). The owner picked that Alfred deploy through the
unit (`docs/conventions/leans/2026-12-14-alfred-update-window-signal.md`);
asked as estate message `1900f73d-829e-43e5-bc88-bf541480e60b`.

- [ ] **When Alfred closes `1900f73d`, read the first deploy through
      the unit.** Trigger: the message's close note, or Alfred's
      `CLAUDE.md` naming `systemctl --user start alfred-live.service`.
      Then by-hand deploys are gone when the count of `Stopped` lines
      on `alfred-evaluate.timer` (`journalctl --user -u
      alfred-evaluate.timer`, less shutdowns) equals the count of
      `PAUSED   alfred-evaluate.timer` in the unit's journal, and a poll inside a pause reads
      `degraded` with reason "stopped while alfred-live.service runs"
      in `sysadmin.service_health` rather than a `critical` in
      `sysadmin.alerts`. Default meanwhile: a by-hand deploy behaves as
      before; the chance a poll lands in a pause is about 2 % a deploy
      (6 s of 300).

## Session 524: the Alfred update window, picked (2026-12-14)

Picked by the owner from four options
(`docs/conventions/leans/2026-12-14-fifth-work-after-the-freeze.md`),
the v2 line in `ideas.md`. The judgement it builds on is Session 476's
two readings, readable at `51ae4b1` in this file.

- [x] **Build the Alfred update window: while `alfred-live.service` is
      active, an inactive Alfred timer it stopped is not read as an
      outage, and `auto_restart` on `alfred` holds.** Done 2026-12-14,
      Session 525, `2492508`: `updated_by` in `services.yaml`, the
      reasoning in `docs/design/services.md`, *The update window*. The
      measurement changed the signal question; see Session 525 below. Today an inactive
      timer reads `critical` at once (the `is_active` branch of the
      systemd check in `sysadmin/monitor/agent.py`), so a poll landing
      in a backend deploy can open up to three criticals; the restart
      (3 failed polls, `sysadmin/monitor/services.py`) can meet only a
      failed deploy.
      - **Measure first**: which timers Alfred's live-update script
        stops today (Session 476 read three: `alfred-evaluate.timer`,
        `alfred-evaluate-frequent.timer`, `alfred-career-mail.timer`;
        read the script in `~/.local/share/alfred-live`, not the count
        above); how many deploys since 2026-12-02 opened a critical on
        one of them (`sysadmin.alerts`); and whether the hold belongs
        on a `services.yaml` declaration (the idea says "a declared
        updater"), so estate-manager's live timer could use it too.
      - **Done when**: a test drives an inactive Alfred timer while the
        updater is active and gets no critical, and the same timer with
        the updater inactive still reads critical; a test holds the
        restart while the updater is active; the reasoning is in the
        matching `docs/design/` file.
      - **Merge**: waits on the owner if the change touches
        `sysadmin/monitor/systemd.py`, `sysadmin/units/**` or another
        path on estate-manager's `docs/conventions/enforced-paths.yaml`.
      - **Residue Session 476 kept**: holding our restart closes only
        one order of the restart/retry race, and nothing enforces that
        a future Alfred migration is safe to interrupt; say what the
        build leaves.

## Session 523: three more count columns cut before counting (2026-12-13)

- [ ] **`SNAG-FILES-005`**: `empty_dirs_count`, `similar_folders_count`
      and `stale_files_count` store the length of a cut list. A second
      concern found while building `SNAG-FILES-004`; not picked.

## Session 512: the Steam drop-in, corrected and checked (2026-12-13)

- [ ] **Read the journal on a later day, on or after 2026-12-20**:
      count lines since 2026-12-13 06:54:20 UTC with
      `SYSLOG_IDENTIFIER=pressure-vessel-wrap`, with
      `SYSLOG_IDENTIFIER=steam`, and with `-g glXGetMscRateOML`. 0 of
      each says the drop-in held across Steam's restarts, its updates
      and game sessions; the flood came on four of the eight days
      Session 511 measured, so one quiet morning does not show it. A
      count above 0 names the stream to read next. Two readings
      first, or a 0 means nothing: the journal's oldest entry, since
      the span counted starts there if it is later than 06:54:20, and
      systemd's `Started Steam` lines in that span, since Steam must
      have run. It feeds the 2027-01-12 question in the handoff's
      Scheduled action, which carries this row's date too.

## Session 483: a second concern, found by the postflight (2026-12-06)

- [ ] **The day the owner enables `estate-manager-sessions.timer`,
      watch it.** *Enabled 2026-12-06, active from 16:33:08 GMT; Session
      484 deleted the pair and took the name out of the test (`28bc674`),
      and the entry read `ok` at 17:07:41. What is left is the last limb:
      a failed instance's reading. One more case for it: a run whose
      unit systemd will not start ends its row `failed` and exits the
      launcher 1 (ADR-0264 §9), so the timer's critical and item 4's
      row can page twice for one fault; quieten one of them then.*
      *Session 497 answered the sweep and checks limb on run `077085a1`.
      No sweep ran while its failed instance was loaded: 17:31 UTC on
      2026-12-06, the box down at 22:20, the next at 07:55 after the
      reboot. But `discover_units` in `sysadmin/units/scan.py` reads unit
      files and excludes templates, so an instance can never be listed,
      and every stored sweep names only `estate-manager-session@.service`.
      No check raised on the instance either: `a0a47ffa` was the fault's
      only row. Left: only the double-page case above. Trigger now: a
      run's launcher exits 1 and both the timer's critical and an item-4
      row open for it.* Trigger: `systemctl --user is-enabled
      estate-manager-sessions.timer` answers `enabled`, or the box test
      `test_no_silenced_timer_is_enabled_on_this_box` goes red at push
      (it speaks only at a non-Markdown push, so the launcher is
      unwatched from the enable until then). Delete the entry's
      `monitor:`/`reason:` pair in `services.yaml`; take its name out of
      `test_the_population_is_the_two_disabled_timers`, which goes red
      the same day; and once a first failed
      `estate-manager-session@<row id>.service` instance exists, read
      how the unit sweep and the checks see it, and quieten it rather
      than raise it (the run's outcome is its row, phone item 4's).

---

## Session 496: the daemon moved to the live folder (2026-12-07)

Opened on estate message `40d9956f-73f3-49cf-a703-0fcd173f932f`; the
move itself is the question-23 row under Session 459.

- **A box test asking `:8500` about a branch's new behaviour fails
      at push until the merge**, because the daemon serves the live
      folder. Default: such a test lands with the merge that serves it,
      or is marked to skip until then. *Checkbox removed by Session 500
      (2026-12-08): the sweep is done and found none, so what is left is
      a standing rule. Population from `pytest -m box --collect-only`:
      123 tests in 14 files. Only two reach `:8500`, and only for
      `/health` and `/api/health`, which every commit serves:
      `check_all` in `sysadmin/ops_claims.py` (its test passes whether
      or not the daemon answers), and `snag_claims`' health probes. The
      rest go to `:8400` or call the handlers in-process. No branch is
      ahead: the live folder sits at `main`'s `d982968`, and every
      unmerged local and remote branch reads +0 under `git cherry`. Not
      swept: box tests that read rows the daemon wrote (stored unit
      sweeps, `agent_runs`, the journal), which fail the same way before
      a merge.*

## Session 470: estate_service installed from the live folder (2026-11-27)

Opened on estate message `e2d363cf-7e9c-4b87-9ecd-dacd62847d95`
(estate-manager, 2026-11-26), which answered Session 469's open task:
the live folder's service tree is safe to install from. Code in `501d2d7`.

- [ ] **Three readers still name estate-manager's work folder by path**,
      so "one commit" holds for imports only: `ESTATE_SERVICE` and
      `ESTATE_PYTHON` in `sysadmin/snag_claims.py` (claims re-measured
      with their interpreter), `ESTATE_AUDIT_CONFIG` and
      `ESTATE_AUDIT_YAML` in `tests/test_unit_ports.py`, and
      `ESTATE_TREE` in `tests/test_estate_port_join_live.py`. The work
      folder was 2 commits ahead of origin/main on 2026-11-27. Default
      meanwhile: they stay, because repointing them is a second change
      the message did not ask for, and the freeze builds a known issue
      only when it bites. The live folder does hold a `service/.venv`,
      so `ESTATE_PYTHON` has a target there.

## Session 468: self-restart-three merged and live (2026-11-26)

Opened on Session 467's Next action. The owner gave the merge in the
session ("merge"), because service control waits for his merge
(working-weeks rulings, question 2).

- [ ] **First live witness of a `restart-failed` critical.** None has
      been driven. A deliberate failure of an Alfred or estate unit
      would page the phone, so it waits for a real one.

## Session 465: the WAL lever re-measured; alfred-glance's mark logged (2026-11-26)

Opened on Session 464's Next action (the owner's WAL lever, under
Session 463).

- [ ] **Read the checkpoint lever's effect on the first day
      venture-assistant's suite runs at volume again** (their reflog
      shows the pushes). Compare `pg_stat_wal` full-page images per GB
      that day against the 2026-11-22 to 2026-11-23 rate, and count
      the `immediate force wait` checkpoints in those hours. Default
      meanwhile: the settings stay, and no session hunts for the day.


## Session 459: the owner's working-week rulings, logged and the self-restart built (2026-11-25)

Logged from estate message `de46c7a3-b008-4425-b3ef-4de64615945b`
(estate-manager, the owner's rulings of 2026-11-25 on his working-weeks
review). All of it falls under the freeze exception he named that day,
fitting the estate to the working week; work no ruling leads to is
still frozen.

- [ ] **Phone items 4, 5 and 6 wait on other work.** 4 (a scheduled
      session failed, hung or ran out of usage) and 6 (a pull request
      waits for his sign-off) wait for the estate's scheduled sessions and
      pull-request gate. 5 (the phone cannot reach home) cannot be sent
      over the link that failed, so it needs something outside the house.
      None is this repository's to start. Item 4 has its own task under
      Session 479, from the estate's routes for it, done by Session 484;
      5 and 6 still wait.
- [ ] **Scheduled sessions (question 5).** This repository is among the
      15. The design is estate-manager's open row.

## Session 438: STATUS.md's opening block re-measured (2026-11-04)

Opened on the handoff's Next action, Session 436's last open item.

- [ ] **A nudge row never rises to the estate's rung** (found, not
      worked; a known issue under the freeze). `Project kaggle next
      action idle` is `info` while `:8400/api/projects/attention` rates
      it `warning` at 16 days, because `refresh_alert` refuses a rise
      in place (`may_quieten_in_place`; `docs/design/alerts.md`). So
      the louder rung is never stored. Fix only if it bites.

---

## Session 430: the owner rules on 1.0 and the feature freeze (2026-10-30)

On estate message `256c64ad-041d-4a78-b136-b33e462bd62f` (estate-manager,
2026-10-30): put a 1.0 scope and a v2 date to the owner. Ruled the same
day; recorded in `CLAUDE.md`, "1.0, then a feature freeze until
2027-02-01". Docs only.

- [ ] **On 2027-02-01, the owner reads the v2 list** in `ideas.md` and
      opens v2 or extends the freeze.
      - **The same reading keeps or kills audit J's old items** (estate
        message `222889ad-8ade-4fb6-a697-0f16bbf35a31`, rulings J4 and
        J5, logged by Session 482). Not killed by age: the audit's
        readers found 17 of 18 sampled snags still live.
      - 18 snags open over 90 days: `SNAG-TEST-010`, `SNAG-LOG-016`,
        `SNAG-LOG-017`, `SNAG-LOG-018`, `SNAG-SYSD-008`,
        `SNAG-AGENT-012`, `SNAG-CFG-003`, `SNAG-LOG-012`,
        `SNAG-UNITS-006`, `SNAG-ESTATE-009`, `SNAG-SVC-002`,
        `SNAG-SYSD-007`, `SNAG-SVC-005`, `SNAG-TRAY-011`,
        `SNAG-UNITS-003`, `SNAG-ESTATE-006`, `SNAG-ESTATE-007`,
        `SNAG-ESTATE-012`.
      - 2 tasks open over 60 days, at the foot of this file: *When
        `UV_PYTHON` in `ci.yml` stops matching* and *Page-1 churn can
        re-notify a standing alert*.
      - 5 ideas, already in `ideas.md`'s inbox, which this reading
        takes: the `sysadmin*.service.d/` drop-in, the broker's
        persisted state, the absolute CPU backstop,
        `estate.provenance.checkout()`, and rebuilding the web UI inside
        Alfred's frontend.

---

## Session 376: no PostgreSQL service for CI, yet (2026-10-15)

Session 375's next action, from Session 368's open item. Roadmap and
handoff only; `ci.yml` unchanged.

- Chosen: no service. Rejected: service plus upgrade plus two `box`
  marks, because its only coverage the pre-push stage lacks is a
  fresh cluster, and the build test already starts from an empty
  database each push.
- **Reopen when** a push can come from anywhere other than this box
  (a second machine or committer), because then nothing guarantees
  the pre-push stage ran. The rehearsal found two tests that would
  then need the `box` mark: `test_logs_routes.py`
  `test_the_table_holds_rows_to_be_declared` and
  `test_arbitrated_stops_live.py`
  `test_the_deployed_path_has_annotated_at_least_one_row`.

---

## Session 286: the `box` marker, and three CI causes that were not the box (2026-09-28)

`SNAG-TEST-015`, second half. Tests, `pyproject.toml`,
`.github/workflows/ci.yml` and the roadmap files; no `sysadmin/` change,
no restart owed.

- [ ] **When `UV_PYTHON` in `ci.yml` stops matching the box's
      interpreter, move it.** The coverage-arc tests are sensitive to the
      CPython patch release; `uv run --no-sync python -V` on the box is the
      value.

## Backlog

**Carried-forward follow-ups** — small items noted by the sessions that
deferred them. Hoisted here 2026-08-05 when Sessions 10–23 were archived,
so nothing was buried with them.

Notifications (from SNAG-CFG-001, 2026-08-11):
- **The tray re-announces the open alert set on every start**, because
      `NotificationPolicy`'s fingerprint state is in-memory. Now that
      `sysadmin-tray.service` starts at login this happens every login.
      Measured 2026-08-11 against the live set — six distinct
      fingerprints fold into **one** coalesced summary and the next poll
      is silent, so it is currently a feature ("here is what is
      outstanding") rather than noise. It stops being one if the distinct
      count ever drops below `coalesce_threshold` while the volume stays
      high. No action while the numbers hold; recorded so the next
      "why did it just announce everything?" is a lookup, not an
      investigation
      *(Checkbox removed by Session 266, 2026-09-27; the bullet stays because it is a standing note, not work owed. The item says "no action while the numbers hold": expected behaviour, recorded. The tray's policy state is still in memory.)*
- [ ] **Page-1 churn can re-notify a standing alert.** The tray fetches
      the newest 50 unresolved alerts; with 547,814 of them, a burst of
      new rows pushes an older title off the page, `_close_inactive`
      closes its episode, and the title notifies again as a *new* episode
      when it reappears. Harmless at the current rate (one alert in 90
      minutes) and unbounded when the log aggregator is noisy — which
      makes it a second consequence of SNAG-AGENT-002 rather than a tray
      defect. A fix belongs on the volume, not on `limit=50`
      *(Read 2026-09-14 by Session 235 and **left open**, which is the reading this item most needed. Its own remedy — *"a fix belongs on the volume"* — landed as `SNAG-AGENT-005` on 2026-08-12 and did **not** remove the mechanism: replaying `created_at`/`resolved_at` as a running open-row count, the table held **95** unresolved rows at once on 2026-08-13, peaking the day **after** that fix and staying over the 50-row page for 2 h 41 m. It has been clear since — max **34** between 08-14 and 08-29, **19** in the last seven days — but clear is a property of today's fault load, not of the code: `GET /api/sysadmin/alerts` still defaults to `limit=50` newest-first (`sysadmin/monitor/routers/sysadmin.py:288`) and `_close_inactive` still resets a fingerprint absent from a poll (`sysadmin_tray/notifications.py:913`). Naming a closed entry was not proof this was done.)*
      *(Re-read by Session 266, 2026-09-27, and left open: re-read by Session 235 on 2026-09-14 and still unchanged: `limit=50` on the route and `_close_inactive` in the tray's notifications module.)*

Tray / UI:
- Wire Session 18's file-action endpoints (`/api/files/organise`,
  `clean/duplicates`, `clean/downloads`) into Session 19's Files tab — the
  tab is deliberately read-only because the endpoints landed in a parallel
  session. Each view already holds its parsed rows, so the work is
  per-row/selection buttons plus a confirmation dialog reusing
  `quick_wins.clean_confirmation_text`'s pattern. Remove the
  "display-only until the file-action endpoints land" note at the same time
- Tray consumes Session 17's SSE stream (`GET /api/sysadmin/events`)
  instead of polling `/health`. Note from the live run: the log aggregator
  currently raises one alert *per* error line (SNAG-AGENT-002, fixed by
  Session 27), so a poll can emit dozens of `alert.raised` events — the
  consumer must coalesce. Once this lands, a file-organiser `agent.run`
  event should refresh the Files tab instead of the user pressing Rescan
- Projects tab could show the branch-prune dry-run manifest behind a
  confirmation dialog (name the branches, state the count, say what is
  recoverable via `git branch <name> <sha>`). Contract is already shared,
  so this is presentation only
- Visual sanity-check of the Files tab and trend charts on a real Plasma
  session — built and screenshotted headless only

Backend:
- `response_model=` on the `/api/files/*` GET routes (contracts exist and
  are parse-side enforced; the routes aren't annotated yet)
- `git remote prune origin` for gone-upstream remote-tracking refs — read
  but never deleted by Session 20; a separate, safer action
- A repo-wide "branch report" GET (no auth, no mutation) so the score can
  explain *which* branches cost it points, not just the count already in
  `findings.stale_branches`
- Config loader could warn when a managed project's `path` doesn't exist —
  would have caught SNAG-CONF-001 immediately (also in ideas.md and
  snag_list.md)

Config / ops:
- Set a real `api.auth_token` in the local config.yaml — auth ships
  disabled because config.yaml is committed. *Superseded by
  `SNAG-API-005` (2026-10-10): this repository is public now, so a token
  in that file is a published token. The entry describes two routes that
  do not need one.* *Done another way 2026-10-20 (Session 391): the token is the
  `api-token` systemd credential, never in config.yaml.*
- PA-auto's 224 branches will take 12 confirmed calls at the current
  `max_deletions: 20`; raising it for a one-off sweep is a config change,
  deliberately not a request parameter

---

## Maintenance

_Not numbered sessions — config/upkeep work that doesn't warrant one.
Completed maintenance is in the archive._

