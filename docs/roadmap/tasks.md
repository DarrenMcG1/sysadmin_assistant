# Tasks & Sessions

> **Quick Reference**: See [STATUS.md](STATUS.md) for overall project status
>
> **Related**: [snag_list.md](snag_list.md) | [ideas.md](ideas.md)
>
> **Last Updated**: 2026-12-06
>
> **Archive**: Sessions 344 and earlier are in [archive/completed_2026-10-19.md](archive/completed_2026-10-19.md).

---

## Session 485: home-manager's live-folder timer declared (2026-12-06)

- [x] **Declare `home-manager-live-timer` in `services.yaml`** (estate
      message `9022e2fa-c9d9-4516-8134-ff2dd9d05f43`, from home-manager).
      `8b462eb`; SIGHUP added it, 58 services.

## Session 484: phone item 4 built and live; the sessions timer watched (2026-12-06)

Code in pull request #7, merged as `1de0771` to `28bc674`; the daemon
restarted at 17:02:41 GMT to load it.

- [x] **Phone item 4 is raised from the estate's runs route.** The
      estate judge pulls `session_runs` and raises one `critical` per
      run whose outcome is `failed`, `hung` or `out_of_usage`, marked
      `kind: "scheduled-session"`, held 22 hours after the run ended
      (24 as first merged, a dead heat with the desk's 24-hour
      reminder; moved by `2ad32c4` before its merge).
      Announced first to alfred-glance as estate message
      `e1844c6e-2baa-4186-a02d-2d670c9bfaae`. The first judge run after
      the restart (17:03:41 UTC) read the surface and judged 0 runs; no
      such row exists yet.
- [ ] **Walk the first real item-4 page.** Trigger: the estate's
      `GET /api/estate/sessions/invariants` counts a `failed`, `hung` or
      `out_of_usage` row. Read that the alert opened once, at
      `critical`, with `alert_kind` `scheduled-session`, that the bus
      carried it (`mqtt_alert_published` in the journal), and that it
      closed about 22 hours after the run ended. Default meanwhile: the
      recorded fixture stands in for it.
- [ ] **Second concern, seen and not worked: `tasks.md` keeps its ticked
      rows.** 357 `- [x]` rows stand here, against the global rule that
      each closing commit removes the rows an earlier commit ticked.
      Removing them is a sweep of its own, not this session's.

## Session 483: a second concern, found by the postflight (2026-12-06)

- [ ] **The day the owner enables `estate-manager-sessions.timer`,
      watch it.** *Enabled 2026-12-06, active from 16:33:08 GMT; Session
      484 deleted the pair and took the name out of the test (`28bc674`),
      and the entry read `ok` at 17:07:41. What is left is the last limb:
      a failed instance's reading. One more case for it: a run whose
      unit systemd will not start ends its row `failed` and exits the
      launcher 1 (ADR-0264 §9), so the timer's critical and item 4's
      row can page twice for one fault; quieten one of them then.* Trigger: `systemctl --user is-enabled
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
- [ ] **STATUS.md's opening block is stale on three ops claims.** Red at
      this session's preflight and postflight alike, and not caused
      here: the daemon has run since 2026-12-01 21:20:45, not the
      block's 2026-11-28 23:04:11, and nothing recorded why; a third
      unresolved alert, `Project terrible next action idle` (info,
      opened 2026-12-04 08:21 UTC), is one the block neither counts
      nor names. Re-measure the block, and say why the daemon
      restarted if the journal shows it.

---

## Session 482: audit J's rulings and the handoff archive, logged (2026-12-06)

Logged from two estate messages of 2026-12-05:
`222889ad-8ade-4fb6-a697-0f16bbf35a31` (estate-auditor, audit J's
rulings for this repository) and
`a184c771-f678-405d-831d-2164cfc85b68` (estate-manager, Rule 2's
handoff bound now deletes rather than archives).

- [x] **J2, check then close or keep (3 ideas).** Done in `ideas.md`:
      *the estate as the estate's central nervous system* and
      *silent-degradation detection* closed as built, each naming
      where; *housekeeping follow-ups* kept for the BudgetApp venvs
      alone, which the audit's pointer had wrong (both still on disk,
      46M and 304M).
- [x] **J6, a passed deadline (1).** The handoff's 2026-12-02
      Scheduled action is read and removed: the unit sweep of
      2026-12-06 09:21 UTC lists neither `estate-manager-sweep.service`
      nor `alfred-live.service` `unmonitored` and raises no finding on
      an Alfred unit.
- [x] **J4 and J5, old snags, tasks and ideas (25).** No keep or kill
      now, by his rulings: listed under the 2027-02-01 reading's row
      below, for that reading to take.
- [x] **Delete `HANDOFF-archive.md`** (17,617 lines; its last version
      is at `89da667`). No tracked file linked to it.
- [x] **Note 862 of audit J: the scheduled-session units exist.**
      Installed 2026-12-05 14:00; Session 479's declare row below now
      carries the reading, and is the handoff's next action.

---

## Session 480: estate-auditor's weekly timer declared (2026-12-04)

Logged from estate message `f55917a5-5224-4cb6-a3d4-c79aa866b686`
(estate-auditor, 2026-12-04): its first scheduled job,
`estate-auditor-progress.timer` (user scope, Mondays 06:00
Europe/London, `Persistent=true`), linked in from its own repository by
the owner's ruling of 2026-12-04.

- [x] **Declare `estate-auditor-progress-timer` in `services.yaml`.**
      Done 2026-12-04 in the shape of `estate-manager-live-timer`; the
      reload reported it added (56 services). No `log:` block, against
      the suggested entry: 32 of 32 journal records of the 08:15 manual
      run are PRIORITY=6, the script's stderr failure line included, so
      a `warning` filter would store nothing.
- [ ] **After Mon 2026-12-07 06:00, read its first scheduled run**:
      `GET /api/sysadmin/status` should read it `ok` and
      `GET /api/units/status` should not list it `unmonitored`.

## Session 479: the estate's scheduled sessions, logged to declare and judge (2026-12-03)

Logged from estate message `80739669-ead5-4491-b765-18bfb3cf4704`
(estate-manager, 2026-12-03), their ADR-0264 §8.4 and §9: scheduled
sessions run as three user units from the live folder
(`~/.local/share/estate-manager-live/service`), no port. Built on their
branch `session-units`, which lands after six stacked branches; the
units reach `~/.config/systemd/user/` at the live folder's next update
after that push. At this session's start none was on the box and
`GET :8400/api/estate/sessions/runs` answered 404.

- [x] **Declare the scheduled-session units in `services.yaml` the day
      they exist.** Done 2026-12-06, Session 483, in `dd74abd`: one
      entry, `estate-manager-sessions-timer`, `monitor: false` with a
      reason while the timer is installed disabled. Measured first: the
      live read is `is_active` False, which takes the systemd check's
      `critical` branch on every poll, so a watched entry would alert on
      a state the owner chose. The sweep driven on the file before and
      after: one `unmonitored` finding at 56 services, none at 57; the
      template is listed in neither. Failed instances: unmeasured, none
      has ever existed. A new box test fails at push once a silenced
      timer is enabled, so the pair goes the day it is. SIGHUP reported
      it added (57 services). The original entry follows.
      Trigger: `systemctl --user list-unit-files
      'estate-manager-session*'` lists them, or the unit sweep's
      `unmonitored` category in `GET /api/units/status`.
      - `estate-manager-sessions.timer`: `OnCalendar` every half hour
        07:00 to 20:30 Europe/London, `Persistent=false`. **Installed
        disabled**: the owner enabling it is the first unattended run,
        so until then it is inactive on purpose.
      - `estate-manager-sessions.service`: oneshot, one firing,
        `TimeoutStartSec=45min`. Exits 0 when it starts nothing (a
        `skipped` row, the common case); fails only when systemd would
        not start the run's unit.
      - `estate-manager-session@<row id>.service`: the template,
        `Type=exec`, `RuntimeMaxSec=90min`, one instance per run. Exits
        0 whatever the run's outcome; fails when the run raised or the
        id names no runnable row (exit 2). At 90 minutes systemd ends it
        `failed`, and the next firing ends the row `hung`. Nothing
        resets a failed instance.
      - **Trigger fired** (audit J's note 862, read by Session 482):
        the units were installed on 2026-12-05 at 14:00. The unit
        sweep of 2026-12-06 09:21 UTC lists
        `estate-manager-sessions.service` `unmonitored`, its monitor
        unit `estate-manager-sessions.timer`, enabled `false`.
      - **Lean, decided at landing: one entry, the timer, in the shape
        of `estate-manager-live-timer`** (`kind: timer`, which reads the
        oneshot's Result). The template gets no entry: its instances
        are transient and named by row id, and the run's outcome is the
        row's, judged in the next item. Declaring the instances too
        would give one fault two owners, a `failed` instance and a
        `failed` row.
      - **Measure at landing, before declaring**: how `kind: timer` and
        the unit sweep read a timer installed disabled (Session 477's
        witness skip is the precedent), and whether the sweep lists the
        template or its leftover failed instances as `unmonitored` or
        failed. Any such finding on the instances is the second-owner
        case above, to be quietened rather than raised.
- [x] **Phone item 4: judge the outcomes `failed`, `hung` and
      `out_of_usage` from `GET /api/estate/sessions/runs`.** Done
      2026-12-06, Session 484, as leaned: one critical per run row,
      deduplicated by title, which carries the run's id. The
      owner's ruling (working-weeks question 14, 2026-11-25) pushes "a
      scheduled session failed, hung or ran out of usage" to the
      phone; ADR-0264 §8.4 makes it this repository's, and the estate
      does not alert on its own runs. Inside the working-week freeze
      exception.
      - Trigger: estate-manager's branch `session-runs` on their main,
        and the route answering 200. It takes `outcome`, `repo`,
        `kind`, `live` and `limit`, and the payload carries
        `truncated`. `GET /api/estate/sessions/invariants` counts all
        seven outcomes; the other four are `merged`, `waiting`,
        `no_change` and `skipped`.
      - **Lean, decided when built**: one critical per run row, not per
        firing, deduplicated by row id, so a `hung` row raised once is
        not raised again at the next poll. Marked with a `kind` on
        `estate/alerts/raised` as items 1 and 2 are, which is a payload
        change announced to alfred-glance first.
      - Built with a recorded fixture of the payload, since no live row
        of these three outcomes will exist until the owner enables the
        timer.
      - **Trigger fired**: `GET :8400/api/estate/sessions/runs`
        answered 200 on 2026-12-06 (Session 482).
- [ ] **Second concern, found by the push checks: the box half is red
      on `estate-manager-scan-check-timer`'s JSON witness.** Every run
      of `estate-manager-scan-check.service` since 20:00:45 GMT fails in
      Alembic, `Can't locate revision identified by '0020'`: the live
      folder's code lacks a migration the database is at, which exists
      on estate-manager's session branches only. This repository's
      critical opened at 20:00:45 (alert `49e35714`). The fix is
      theirs, filed as estate message
      `669dab03-3d02-42b9-91b1-7b4b8eb8dda1`; the test's misleading
      wording is `SNAG-TEST-024`. Trigger: their close note, then
      `uv run pytest -m box tests/test_services_registry.py -k
      scan-check` should pass. Default meanwhile: the test is left red,
      because the run it witnesses really fails.

## Session 476: Alfred's live-folder timer, logged to declare (2026-12-02)

Logged from estate message `de2b6d71-ac96-445f-ac43-f4f8e078dbae`
(alfred, 2026-12-01), their ADR-0255 §5: `alfred-live.service` behind
`alfred-live.timer` (`OnCalendar=*:0/15`, `Persistent=true`,
`TimeoutStartSec=60min`), fast-forwarding `~/.local/share/alfred-live`
to origin/main and running the follow-ups a change needs. Committed in
Alfred on 2026-12-01; installed only at the owner's cut-over
(`scripts/install-live.sh`), whose session files again citing this id.

- [x] **Declare `alfred-live-timer` in `services.yaml` the day the units
      exist.** Done 2026-12-02, Session 478, on Alfred's cut-over filing
      `8998397a-532a-4ced-bc31-16394c132988`: installed 18:10 GMT, six
      runs by 19:15 all exit 0, 18 of 18 journal records at PRIORITY=6,
      so the entry went in as suggested with no `log:` block; SIGHUP
      reloaded it (`added: alfred-live-timer`, 55 services). The same-day
      checks held by direct reading: every Alfred unit's
      `WorkingDirectory` is under `~/.local/share/alfred-live` and the
      sweep attributes by name, and `alfred-desktop`'s new `ExecStart`
      exists (16 MB, 18:10). The unit sweep last ran 15:21, before the
      cut-over, so its own reading comes at the next 6-hourly run. Trigger: `systemctl --user list-unit-files 'alfred-live*'`
      lists them (0 listed at 2026-12-02 session start, and no
      `~/.local/share/alfred-live`), or Alfred's cut-over filing, or the
      unit sweep's `unmonitored` category in `GET /api/units/status`.
      Their suggested entry, in the shape of `estate-manager-live-timer`:

          - project: alfred
            name: alfred-live-timer
            role: schedule
            kind: timer
            systemd: { unit: alfred-live.timer, scope: user }
            controllable: false

      No `log:` block: the script prints at PRIORITY=6 and its refusal
      reasons go to stderr, so a `warning` filter would store none of
      them. Journal identifier `alfred-live`. Exit 1, unlike
      estate-manager's, also covers a follow-up that did not hold: the
      backend's `/api/health` not 200 within 180 s of its restart, the
      frontend serving an older build than the checkout, a failed
      desktop `cargo` build, `uv sync` or `install_systemd.sh`; the next
      run retries it. A failed fetch exits 0 until the last good one is
      24 hours old. On that day also check, in the same sweep, that the
      Alfred units moved to `WorkingDirectory=~/.local/share/alfred-live`
      are still attributed to `alfred` and that `alfred-desktop.service`'s
      new `ExecStart` (`~/.local/lib/alfred-desktop/alfred-desktop`) raises
      no missing-path finding. Precedent: estate-manager's units have run
      from their live folder since 2026-11-26 and raise no sweep finding
      today; nothing under `sysadmin/`, `services.yaml` or `config.yaml`
      names `projects/Alfred` (only test fixtures do).
- [x] **Reading 1, judged: a backend deploy can raise a transient
      `critical` on up to three Alfred timers.** During a backend change
      the update stops `alfred-evaluate.timer`,
      `alfred-evaluate-frequent.timer` and `alfred-career-mail.timer`
      (those active) for the restart plus at most 180 s. An inactive
      timer reads `critical` (`sysadmin/monitor/agent.py`, the
      `is_active` branch of the systemd check) and the critical branch
      raises at once, with no streak; the poll is every 300 s, so a
      poll lands in a window of at most about 200 s on up to two backend
      deploys in three, fewer when the backend answers early. Each such row resolves on the next healthy poll. Ships as a
      known issue under the freeze, fixed only if it bites; one v2 line
      in `ideas.md`.
- [x] **Reading 2, judged: `auto_restart` on `alfred` cannot meet a
      healthy deploy.** The restart needs 3 consecutive failed polls,
      so at least 600 s of observed outage, against their window of the
      restart plus 180 s. It is reachable only on the failed-deploy
      path: the backend not healthy after 180 s, the run exits 1, our
      restart fires once on the third failed poll, and their retry comes
      on the next quarter-hour, so the two can land close in either
      order. Holding ours while `alfred-live.service` is active would
      close only one order. systemd runs one activation of a unit at a
      time, so two migrations never run concurrently; the risk is the
      second restart stopping the first one's `ExecStartPre` migration,
      and whether that is safe to interrupt is Alfred's to know. Same
      v2 line; told to Alfred in the close note. **Answered by Alfred on
      2026-12-02** (message `8998397a`): safe today. Their `env.py` runs
      every pending migration in one transaction, PostgreSQL DDL is
      transactional, and none of their 102 uses `autocommit_block`,
      `CONCURRENTLY`, `ALTER TYPE ADD VALUE` or `VACUUM`, so a killed run
      rolls back whole and a retry starts clean. Nothing enforces that
      for a future migration, which is the residue the v2 line keeps.

## Session 475: estate-manager's sweep timer, logged to declare (2026-11-30)

Logged from estate message `fe4258bb-779f-4d36-b854-3219c1f0c27f`
(estate-manager, 2026-11-30), their ADR-0265 §5: a weekly oneshot,
`estate-manager-sweep.service` behind `estate-manager-sweep.timer`
(Mondays 06:00, `Persistent=true`), running `uv run --frozen
estate-sweep` from the live folder's `service/`. It closes open
messages flagged `no_action` and filed seven or more days ago.

- [x] **Declare `estate-manager-sweep-timer` in `services.yaml` the day
      the timer exists.** Done 2026-12-02, Session 477: installed
      2026-12-01 07:15, the sweep listed it `unmonitored`, the entry
      went in as suggested and SIGHUP reported it added. The service
      has not yet run (a first-time Persistent enable stamps
      `LastTriggerUSec` without a start), so the JSON witness skips it
      until Monday 2026-12-07 06:00; the skip is that test's new branch.
      The original entry follows. Trigger: `systemctl --user list-timers
      estate-manager-sweep.timer` lists it (0 listed at 2026-11-30
      session start; their branch `message-sweep-cli` waits behind six
      others in the owner's push queue, and the live folder installs
      the timer within 15 minutes of that push). A second trigger: the
      unit sweep's `unmonitored` category in `GET /api/units/status`.
      Their suggested entry, in the shape of `estate-manager-audit-timer`:

          - project: estate-manager
            name: estate-manager-sweep-timer
            role: schedule
            kind: timer
            systemd: { unit: estate-manager-sweep.timer, scope: user }
            controllable: false
            log: { type: journalctl, unit: estate-manager-sweep.service,
                   severity_filter: warning, format: json }

      `format: json` holds because the CLI calls the same
      `configure_logging` (`estate_service/logging_setup.py`). Its log
      sites above INFO, in `estate_service/register/sweep.py`:
      `sweep_list_failed` (error), `sweep_close_unanswered` (error, the
      run stops), `sweep_close_refused` (warning, the run goes on) and
      `sweep_list_truncated` (warning, over 500 open messages). Each
      fails the unit with exit 1. The freeze admits the entry for the
      reason it admitted Session 455's: no code changes, and the
      monitorable-project contract requires every live unit declared.
      The timer is weekly, like `estate-manager-review-timer`, so
      `timer_stale` needs the same 30-day lookback before it has a
      cadence.
- [x] **`last_sweep` on `/api/estate/messages-invariants` is not judged
      here** (the estate records no recommendation). Every failure the
      CLI logs fails the unit, so the declared timer's unit result
      already witnesses it, and the key would restate that. Rejected: a
      v2 line to read it, because it names no gap.

## Session 470: estate_service installed from the live folder (2026-11-27)

Opened on estate message `e2d363cf-7e9c-4b87-9ecd-dacd62847d95`
(estate-manager, 2026-11-26), which answered Session 469's open task:
the live folder's service tree is safe to install from. Code in `501d2d7`.

- [x] **Reinstall `estate_service` from the live folder.**
      `uv pip install --no-deps -e ~/.local/share/estate-manager-live/service`;
      `estate.__file__` and `estate_service.__file__` now both resolve
      under the live folder, at its HEAD `76d8ea1`.
      - The part the estate left unmeasured, the test suite: box half
        121 passed, the non-box half exited 0, ruff and mypy clean.
        The live clone's `git status --porcelain` stayed empty, and
        `--ignored` shows only `__pycache__/` and the two `.venv/`.
      - No daemon restart: nothing under `sysadmin/` imports the package;
        `snag_claims.py` names it only inside probe scripts run by
        estate-manager's own interpreter.
      - `import estate_service.api` fails in this venv on `psycopg_pool`,
        as it did before the switch: `--no-deps` never brings the
        service's dependencies, and no test here imports that module.
- [x] **CI installs from the same path**, `ci.yml`'s step now names
      `../../.local/share/estate-manager-live/service`, which on the
      runner resolves through the existing link to the same checkout.
      Checked in a scratch copy of the layout that the path resolves;
      the runner itself is untested until the next push.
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

## Session 469: estate-lib read from estate-manager's live folder (2026-11-26)

Opened on estate message `043b07ad-5ea2-47e6-9f7c-819093131277`
(estate-manager, 2026-11-26, their ADR-0262 step 5). Code in `4f56bb1`.

- [x] **Repoint estate-lib at the live folder.** `[tool.uv.sources]`
      now reads `../../.local/share/estate-manager-live/lib`, still
      editable. Then `uv lock`, `uv sync --all-extras`, and the daemon
      restarted at 11:29:43 by `kill -TERM`.
      - Relative, not the absolute path the message named: no estate
        check reads the string, and CI can link the same layout without
        sudo. CI's new link step was rehearsed in a scratch copy of its
        layout with `uv sync --locked`; the runner itself is untested
        until the push.
      - The two `lib/` trees held the same source at the switch, so the
        daemon runs the same library code.
      - The live clone's `git status --porcelain` stayed empty after the
        sync, the push checks and the restart.
- [x] **`estate_service` is still installed from estate-manager's work
      folder.** It is a hand install (`uv pip install --no-deps -e
      ~/projects/estate-manager/service`), in no lockfile, and only the
      tests import it. The estate's message noted it and did not ask for
      it. Default meanwhile: it stays on the work folder, because an
      install from the live folder is unmeasured and live-update refuses
      a dirty clone. Moving it waits on estate-manager saying the
      service tree is safe to install from there.
      - Done in Session 470, below.

## Session 468: self-restart-three merged and live (2026-11-26)

Opened on Session 467's Next action. The owner gave the merge in the
session ("merge"), because service control waits for his merge
(working-weeks rulings, question 2).

- [x] **Merge `self-restart-three` and restart the daemon.** Merge
      `eb1dec5`. The push checks ran green on the merged main first: 121
      box tests and 4,525 others passed, and ruff and mypy were clean.
      Restarted at 11:05:56 by `kill -TERM`, under the owner's no-sudo
      ruling of 2026-10-21.
- [ ] **First live witness of a `restart-failed` critical.** None has
      been driven. A deliberate failure of an Alfred or estate unit
      would page the phone, so it waits for a real one.

## Session 467: phone item 2 raised as its own critical, on the branch (2026-11-26)

Opened on Session 466's Next action. Code on branch `self-restart-three`
only (`356b6de`, `fdb9964`, `96a2515`), after merging main into it
(`d5f09c3`) for
the `kind` field.

- [x] **Phone item 2, "a restart did not bring it back", is its own
      critical with `kind: "restart-failed"`.** Built on the branch,
      unmerged; live only once the owner merges it and the daemon
      restarts.
      - Title `<service> restart-failed`, a sixth member of
        `SERVICE_ALERT_KINDS`, so the first healthy poll closes it.
      - Raised when a restarted service is still critical or
        unreachable a full `auto_restart_after_checks` streak (3 polls,
        about 15 minutes) after its restart. Deduplicated, so one
        publish per outage. Never for a unit the arbiter stopped.
      - Raised beside the outage row, not instead of it, so an Alfred
        failure gives `alfred-down` first and `restart-failed` later.
      - Announced first to alfred-glance as estate message
        `c61da678-f6f8-426d-ba80-8d2dbd70e491`, in reply to `c2f77a4b`.
- [x] **Tell estate-manager when the daemon has loaded `live_folder:`.**
      Logged from estate message `97b41b41-84ab-4f01-8bcb-56ac4578c73f`
      (estate-manager, 2026-11-26). Done by Session 468: told in estate
      message `97e26582-58eb-4a71-a2bb-988fc6aa5bf9`, after the restart
      at 11:05:56.
      - `estate.registry` gains an optional `live_folder:` key in
        `.project.yaml` (their `d05d81e`, 10:01:31 UTC).
      - This daemon's boot refuses a manifest key its library does not
        know. So estate-manager writes the key into its own manifest
        only after `sysadmin.service` restarts on a library holding the
        parse.
      - The library is an editable install of their `lib/`, so a restart
        is all it needs. The last one was 10:00:16 UTC, 75 s too early.
      - Default meanwhile: the restart that goes with merging
        `self-restart-three` does it. That restart is the owner's, and
        estate-manager holds it under its Scheduled action.

## Session 466: phone item 1 marked on the estate bus (2026-11-26)

Opened on Session 465's Next action. Code in `bbfd7e2`, a test fix in
`2783678`.

- [x] **Phone item 1, "Alfred is down", carries `kind: "alfred-down"`
      on `estate/alerts/raised`.** Every payload now has `kind`, null
      unless the alert is an outage (critical or unreachable) of a
      service declaring `outage_kind: alfred-down` in `services.yaml`.
      - Marked: `alfred` (backend, 8100) and `alfred-frontend` (3100),
        the two units the owner's Alfred self-restart ruling covers.
        Not marked: `alfred-bus`, `alfred-telegram`, `alfred-inference`,
        `alfred-desktop` and the three timers.
      - The mark is on the row (`details.alert_kind`) and the publisher
        reads it back, so the row and the bus agree.
      - Announced first to alfred-glance, the topic's one measured
        reader, as estate message `c2f77a4b-48c6-4ee3-b403-51c9bd299588`,
        in reply to `db66a2c0`.
      - Live since the owner's restart at 10:00:16 UTC. The auto-mode
        classifier had refused the session's.
      - The read-back was driven live, read-only. Not yet witnessed on
        the wire.
- [x] **Restart the daemon** (owner): done at 10:00:16 UTC; STATUS.md's
      Deploy sentence carries it.
- [x] **Second concern, found by the full suite:**
      `test_the_route_serves_every_span_overlapping_the_range` fails on
      a fixed date, by arithmetic from 2026-11-13. The route's
      `datetime.now` is frozen in the test now (`2783678`). Neither
      push half runs it: `SNAG-TEST-023`.

## Session 465: the WAL lever re-measured; alfred-glance's mark logged (2026-11-26)

Opened on Session 464's Next action (the owner's WAL lever, under
Session 463).

- [x] **Checkpoints spaced (the owner's ruling, 2026-11-26).** The owner ran
      `ALTER SYSTEM` by hand. PostgreSQL's journal logged the reload at
      08:44:54 UTC, and a fresh connection reads `checkpoint_timeout`
      1800 s and `max_wal_size` 16384 MB from `postgresql.auto.conf`.
      - Undo: `ALTER SYSTEM RESET` for each, then
        `SELECT pg_reload_conf()`.
      - Filed to estate-manager as message
        `555efccb-7090-444d-9b88-3c26dc85638b` (no repository declares
        the cluster's settings), with a time correction,
        `109f5867-b10e-4ba3-a6d4-c493c9828577`.
- [x] **Re-measure the effect after 02:05 UTC on Sunday 2026-11-29.** Done by Session 473; the result is under it, below this item's notes.
      - Baseline at 08:45:04 UTC on 2026-11-26:
        `pg_stat_checkpointer` `num_done` 11,325 and `num_requested`
        3,103; `pg_stat_wal` `wal_fpi` 76,849,698 and `wal_bytes`
        688,330,841,190; LSN `1BC/5749D6A0`; `/` used
        1,447,534,239,744 bytes.
      - Compare full-page images per day and WAL bytes per day against
        Session 463's figures: about 177 GB from 2026-11-22 to
        2026-11-26, and 86 GB in the day to 2026-11-23.
      - Works only if the venture writer keeps its rate. The question
        of which job it is stays open with venture-assistant (estate
        message `bdca0861-d677-43b2-ad05-9e5e504ff0dc`).
      - Answered on its close: the writer is venture-assistant's test
        suite, run against the live `venture` database, not a pipeline
        job. Their `f4612d6` (not yet pushed) cuts one full run from
        3.65 GB of WAL to 679 MB. So Sunday's figures mix two causes:
        split them by the review-push hours, when their suite runs.
      - **Measured at 13:51:56 UTC on 2026-11-29 (Session 473): WAL
        fell about tenfold, and the checkpoint lever's own share is not
        measurable yet.** Over the 3.21 days since the baseline:
        - `pg_stat_wal.wal_bytes` +7.31 GB, about 2.3 GB a day,
          against 22.0 GB a day over the month to the baseline
          (688.3 GB in 31.2 days). Full-page images +1.25 M, about
          0.39 M a day, against 2.46 M a day.
        - By LSN, like for like with Session 463's figures: 5.1 and
          5.0 GB in the backup-to-backup days to 2026-11-28 and -29,
          against 86.3 and 59.2 GB in the days to 2026-11-23 and -24.
          The day to 2026-11-27 was 21.1 GB, but it starts 6.7 hours
          before the change. LSN distance runs 11.9 GB over `wal_bytes` in the
          window, because `archive_timeout = 300` pads a 16 MB segment
          at every five-minute switch (up to 4.6 GB a day). That padding
          is the flat 1.2 GB per six hours seen on every quiet day,
          before and after the change, and no checkpoint setting moves
          it.
        - The two causes cannot be split by date. venture-assistant's
          `f4612d6` was committed at 08:35 UTC on 2026-11-26, ten
          minutes before the reload, and is on their origin/main. Their
          reflog shows no commit after 11:57 that day, so their suite
          has hardly run since. The only load under the new settings is
          08:45 to 13:00 on 2026-11-26: 4.5 GB by LSN in four hours,
          beside their Review commits at 09:51 and 11:57. Since 13:00,
          14.9 GB by LSN in 3.04 days, which is nearly all padding.
          2026-11-24, before either change, looked the same.
        - Checkpoints: 233 done, 105 requested. 127 were timed, about
          one per 36 minutes. All 105 requested carry `immediate force
          wait`: three are the backups' `--start-fast`, and 102 come in
          working-hour clusters (14 and 15 an hour at 09:00 and 10:00
          on 2026-11-26). Those flags are what an explicit `CHECKPOINT`
          or a database drop sends, which `checkpoint_timeout` cannot
          space. Their sender is not attributed.
        - `/` fell from 87.7 % at its peak (22:13 UTC on 2026-11-28) to
          84.3 % at the expiry, which removed 2026-11-15's set. It grew
          about 1.9 GiB a day from 12:00 on 2026-11-26 to 02:00 today,
          by a fit over this repository's 743 resource snapshots. Real
          WAL at pgBackRest's roughly 5:1 accounts for under 0.5 GiB of
          that. What makes the rest is not chased: under the freeze it
          is a known issue until it bites.
- [ ] **Read the checkpoint lever's effect on the first day
      venture-assistant's suite runs at volume again** (their reflog
      shows the pushes). Compare `pg_stat_wal` full-page images per GB
      that day against the 2026-11-22 to 2026-11-23 rate, and count
      the `immediate force wait` checkpoints in those hours. Default
      meanwhile: the settings stay, and no session hunts for the day.

- [x] **Mark the criticals that are phone items 1 and 2.** Item 1 done
      by Session 466 (`bbfd7e2`); item 2 by Session 467 on branch
      `self-restart-three`, live at its merge. Logged from
      estate messages `db66a2c0-1e58-42fc-ac40-ceddd7b9298d` and
      `47410a04-c6e4-44b3-9b8d-f7bae8568ed2` (alfred-glance, 2026-11-26,
      and its correction).
      - Phone items 1 and 2 are "Alfred is down" and "a service's
        restart did not bring it back".
      - The ask: their ADR-0041 pushes every critical on
        `estate/alerts/raised` to the phone. They want a machine-readable
        mark on those two kinds, so a missed backup stops pushing.
      - The shape is ours to choose: a payload field, a value, or a
        topic of its own under `estate/alerts/`.
      - What glance does with unmarked criticals is undecided. Until the
        mark exists, the owner reconfirmed pushing every critical,
        knowing it was 19 from 11 to 26 Nov.
      - A payload change is announced to its readers before the commit.
      - Item 2 needs Session 459's own-event task first.
      - Falls under the working-week freeze exception (question 14).
        Not worked here: second concern.

## Session 463: what fills `/`, named; estate-manager's live timer logged (2026-11-26)

Opened on Session 462's Next action. Docs only.

- [x] **What has filled `/` since 2026-11-09: pgBackRest's WAL
      archive.** Measured from cluster-wide views and the backup unit's
      journal. Nothing inside another application's database was read.
      - The step series shows no single jump. `/` grows 5 to 10 GiB a
        day and falls each Sunday at about 02:03, when the weekly full
        expires the set from a fortnight before (−37.7 GiB at 02:03 on
        2026-11-22, which removed about 180 GB of raw WAL).
      - The backup LSNs (positions in the WAL stream) give about 177 GB
        of WAL from 02:02 on 2026-11-22 to 07:50 on 2026-11-26, and
        86 GB in the single day to 02:04 on 2026-11-23.
        `pg_stat_wal` counts 634 GB since 2026-10-26, 75.9 M of it
        full-page images.
      - `du` over everything this user can read is 76 GiB short of
        `df`, which is roughly the size of a repository holding 11 days
        of WAL at 5:1. It is an estimate: `du -b` counts apparent
        bytes.
      - Since 2026-11-22: +57 GiB on `/`. About 32 GiB is WAL, and
        25 GiB is a Stable Diffusion install under
        `~/.local/opt/stable-diffusion`, born on 2026-11-23.
      - The writer is attributed, not caught. `pg_stat_database` gives
        `venture` 422,682,613 row updates against 4,850,770 for the next
        database. Every connection to `venture` is
        venture-assistant's backend. The writes come in bursts, though,
        and no burst has been tied to a job. Filed to venture-assistant
        as estate message `bdca0861-d677-43b2-ad05-9e5e504ff0dc` (which
        job makes the updates).
      - The straight-line date of 2026-12-02 was wrong. The 90 % line
        is 1391.5 GiB used, measured as used plus available, as psutil
        and `df` do. `/` should peak near 88.4 % before 02:00 on
        Sunday 2026-11-29, then fall to about 85 % when 2026-11-15's
        set expires. The next peak, before Sunday 2026-12-06, is near
        89 to 90 % if WAL holds its current rate. One large install
        before then would cross the line.
- [x] **Owner: choose a lever on the WAL volume.** Done in Session
      465: the owner chose to space checkpoints, applied by the
      owner's own hand. The `ALTER SYSTEM` reloaded at 08:44:54 UTC on 2026-11-26.
      The rest of this item is the case put to the owner. The cluster runs with
      `wal_compression` off, `max_wal_size` at 1 GB and the default
      5-minute `checkpoint_timeout`. A full-page image is written on the
      first change to each page after a checkpoint. **Revised by Session
      465; the lz4 recommendation is withdrawn.**
      - lz4 may not shrink the archive at all. pgBackRest already
        compresses each segment (`compress-level=3`, about 5:1 by
        Session 463's figures), and lz4 output barely compresses again.
      - Checkpoint spacing is the lever. 11,322 checkpoints ran from
        2026-10-26 to 2026-11-26, one every 3.9 minutes, of which 3,099
        were requested. PostgreSQL logged "checkpoints are occurring
        too frequently" 20 times since 2026-11-25. `venture` is 1,966
        MB and made about 86 GB of WAL in one day, so its pages are
        re-imaged roughly 40 times a day.
      - **Recommended:** `checkpoint_timeout = 30min` and
        `max_wal_size = 16GB`. Both take effect on a reload. The costs:
        crash recovery replays up to 30 minutes of WAL, and `pg_wal` on
        `/` may grow to about 16 GB (199 GB free on 2026-11-26).
      - **Ownership, corrected:** estate-manager declares
        `pgbackrest.conf`, but no repository declares `postgresql.conf`.
        `ALTER SYSTEM` would write `postgresql.auto.conf`, which nobody
        declares either.
      - Meanwhile: nothing is changed, and the expiry on 2026-11-29
        gives about a week of headroom.
- [x] **Declare `estate-manager-live.timer` in `services.yaml`** as
      `kind: timer`, user scope, project `estate-manager`. Logged from
      estate messages `ff20a6c0-cdf0-4976-b97a-ca438a645bde` (advance
      notice of their ADR-0262 step 2: a 15-minute timer starting the
      oneshot `estate-manager-live.service`, which follows origin/main
      in `~/.local/share/estate-manager-live`) and
      `ef523070-ffbd-46f3-b2c3-0863794a2b10` (installed and enabled at
      06:58 GMT on 2026-11-26, first timer run clean at 07:00:04). It
      can land now. It is the same shape as Session 462's
      `dotfiles-live-timer`. Not worked here, because it is a second
      concern. Done by Session 464 (`f4298f1`): a `SIGHUP` at 08:27:48
      UTC added it, and its first check read `ok` at 08:30:06.

## Session 462: dotfiles' live-folder timer declared; hook_wiring re-read (2026-11-26)

Logged from and acting on estate message
`d6dab8bf-6734-42e9-8f2b-877709d3b6c6` (dotfiles: their units exist and
`~/.claude/settings.json` is a regular file, both 2026-11-26).

- [x] **`dotfiles-live-timer` declared** in `services.yaml` (`279622d`),
      `kind: timer`, user scope, so the oneshot's `Result` is read. A
      `SIGHUP` reload at 06:22:52 UTC added it; its first check read `ok`
      at 06:24:18.
- [x] **`hook_wiring.py` re-read.** The code needed no change:
      `resolves_to` is absent when the path resolves to itself. `_where`'s
      two present-tense symlink sentences and one test docstring now say
      the symlink is history. The daemon was restarted at 06:25:06 to
      serve them.
- [x] **The settings-path warning closes once the estate re-audits.**
      Closed at 07:26:06 UTC, after the owner re-ran the audit at 06:28.
      Opened at 06:20 UTC because the 05:04 audit predates the cut-over
      (`SNAG-CFG-009`). Until it closes, STATUS.md's alert claims and the
      box test `test_both_readers_name_one_file_today` are red.

## Session 461: STATUS.md's Deploy and Alerts rewritten; dotfiles' live folder logged (2026-11-25)

Opened on Session 460's Next action. Docs only.

- [x] **Why the daemon restarted at 2026-11-19 08:19:18: a boot.** A
      full system upgrade of 325 packages ran from 22:03 UTC on
      2026-11-18 (`linux-lts` 6.18.63 → 6.18.64, PostgreSQL 18.6 →
      18.7), then a `poweroff` from the user session at 22:12:05. The
      daemon stopped cleanly and the unit's `NRestarts` is 0. The boot
      newly loaded `a71dd6c` (two docstrings) and estate-manager's
      `8c717c6` and `c37e6a9` in `estate.llama`; `a68e608`'s
      `services.yaml` entries were already live from a reload at 16:53
      UTC on 2026-11-17. STATUS.md's Deploy paragraph now says so.
- [x] **Alerts named.** `Project Athenaeum next action idle` (`info`,
      opened 05:20 UTC on 2026-11-24) is in the marked sentence, and
      InvestingAssistant's row, closed 17:20 UTC on 2026-11-25, is out.
      `check-ops-claims.sh` has no failing claim, and
      `test_ops_claims.py` with `test_log_resume_boundary.py` pass, 242
      tests.
- [x] **Find what has been filling `/` since 2026-11-09.** Done by
      Session 463: pgBackRest's WAL archive, fed mostly by the `venture`
      database's updates; see that session. Found while
      re-measuring the disk paragraph, which said `/` sat between 79.8 %
      and 82 %. It has climbed every day since, from 79.9 % to 87.0 % on
      2026-11-25, about 0.44 points a day, so it crosses the 90 %
      critical line around 2026-12-02. The method is the memory's
      *date a disk jump from snapshots*: the step in
      `resource_snapshots` first, then file births. Clearing it stays
      the owner's choice; this task finds and names it.
- [x] **Declare dotfiles' two live-folder units in `services.yaml` once
      they exist.** Done by Session 462: one entry, the timer. Logged from estate message
      `0ff03232-df47-4577-9cd3-38d6f39477e6` (dotfiles, advance notice
      of their ADR-0014, decided and not built). A timer,
      `dotfiles-live.timer`, every 15 minutes starts the oneshot
      `dotfiles-live.service`, which fast-forwards a second clone at
      `~/.local/share/dotfiles-live`. Both are user units, project
      `dotfiles`, and the timer is the one to check (`kind: timer`).
      **Waits on dotfiles' reply** (`in_reply_to` that message) the day
      they are installed, because an entry declared before then alarms
      on a missing unit. Writing `services.yaml` is ours; dotfiles will
      not.
- [x] **Re-read `sysadmin/estate/hook_wiring.py` at dotfiles' cut-over.**
      Done by Session 462: docstrings only.
      Same message. `~/.claude/settings.json` stops being a symlink into
      `~/projects/dotfiles` and becomes a regular file at the same path.
      The reads keep working, but `_where`'s resolved target will then
      equal the declared path, and its docstrings saying the file is a
      symlink go stale. The ELOOP case it guards gets harder to build,
      not impossible. The cut-over is the owner's hand step after their
      review, so nothing changes here before it.

## Session 460: STATUS.md's timed prediction re-measured (2026-11-25)

Opened on Session 459's Next action. Docs only.

- [x] **The prediction held and was replaced.** The 3 shared instants
      of 2026-10-30 are gone: today's oldest `log_entries` row was
      ingested at 2026-10-26 03:01:35 UTC, which is today's 03:00
      cutoff, so retention ran on time. The test still passes rather
      than skipping, because 9 new shared instants were ingested on
      four days between 2026-10-30 and 2026-11-20, across 4 sources,
      each two records with different raw lines. The new prediction:
      the newest pair, ingested 2026-11-20 00:29 UTC, clears at the
      03:00 run on 2026-12-20, from `purge_statement`'s `ingested_at <
      now − 30 days`.
- [x] **Driven:** `check-ops-claims.sh` reads the prediction `ok`, 24
      days to run, and `test_ops_claims.py` with
      `test_log_resume_boundary.py` pass, 242 tests. The first rewrite
      put a sentence between the clock and the marker and two tests
      went red on it, which is the rule that a marker sits in the
      sentence naming its clock.
- [x] **Two other claims in the same block fail, found by this
      session's check run and not worked.** Done by Session 461. `daemon_start`: the daemon
      has been active since 2026-11-19 08:19:18, and the Deploy
      paragraph still names Session 453's restart of 2026-11-16, with
      no record of why it restarted. `open_titles`: `Project Athenaeum
      next action idle` is open and unnamed, and InvestingAssistant's
      row has closed.

## Session 459: the owner's working-week rulings, logged and the self-restart built (2026-11-25)

Logged from estate message `de46c7a3-b008-4425-b3ef-4de64615945b`
(estate-manager, the owner's rulings of 2026-11-25 on his working-weeks
review). All of it falls under the freeze exception he named that day,
fitting the estate to the working week; work no ruling leads to is
still frozen.

- [x] **Self-restart for the three named projects (question 14).**
      Built on branch `self-restart-three` (`27c3cc9`, `5e3dbee`), not
      on main: service control always waits for his merge (question 2,
      case 4), and the daemon runs this checkout. `auto_restart: true` on
      `alfred`, `alfred-frontend`, `llama-server`, `estate-manager-api`
      and `estate-manager-https`. The lease is read before a restart
      (`SNAG-AGENT-013` closed), a unit is restarted once per outage, and
      the restart is queued with `--no-block`, so a unit waiting for the
      GPU cannot stall the other checks. `llama-server` was added on the
      owner's word in the session the same day. Live only once he merges
      it and the daemon restarts.
- [x] **Phone item 2: "a service failed and its restart did not bring it
      back" as its own critical event.** Built by Session 467 on the
      branch, `<service> restart-failed`. After the branch is merged, the
      row that says so is the already-open critical, refreshed in place,
      so the topic `estate/alerts/raised` hears nothing new. Item 1
      (Alfred is down) is already published there as a critical. Making
      either push to the phone is alfred-glance's half, filed there by the
      estate. That this repository raises them is the audit session's
      recommendation, not a ruling.
- [ ] **Phone items 4, 5 and 6 wait on other work.** 4 (a scheduled
      session failed, hung or ran out of usage) and 6 (a pull request
      waits for his sign-off) wait for the estate's scheduled sessions and
      pull-request gate. 5 (the phone cannot reach home) cannot be sent
      over the link that failed, so it needs something outside the house.
      None is this repository's to start. Item 4 has its own task under
      Session 479, from the estate's routes for it, done by Session 484;
      5 and 6 still wait.
- [ ] **The daemon runs from a live folder on merged main (question
      23).** `/etc/systemd/system/sysadmin.service` runs this checkout,
      so a change is live at the next restart before it is reviewed. The
      ruled order is dotfiles, estate-manager, then Alfred, then the
      pull-request gate. Moving this unit needs `sudo` and follows their
      pattern.
- [ ] **Pull-request sign-off trial (question 1).** This repository is
      one of the five. Waits on the estate's gate and the Review tab's
      repurposing.
- [ ] **The enforced path list (questions 2 and 3).** The list is
      estate-manager's open row. Recommended for case 4 here, not ruled:
      `sysadmin/files/`, the service-control routes
      (`POST /api/sysadmin/services/{name}/{action}` and its router),
      `sysadmin/monitor/systemd.py`, the `auto_restart` branch in
      `sysadmin/monitor/agent.py`, `services.yaml` and `systemd/`.
- [ ] **Scheduled sessions (question 5).** This repository is among the
      15. The design is estate-manager's open row.
- [x] **STATUS.md's timed prediction, due 2026-11-22, is overdue.** A
      second concern found this session, recorded and not worked.
      Done by Session 460.

## Session 454: the estate's HTTPS units, logged to declare (2026-11-17)

Logged from estate message `0e20eec6-5cb8-448e-80e0-7a15873adfcd`
(estate-manager), with its commit corrected by
`4d87ff6b-aab7-42e7-8733-fb04925a7d89`: the code is their `71d07c5`,
not `6b5bc29`.

- [x] **Declare the three user units in `services.yaml`**:
      `estate-manager-https.service` (Caddy on 443, `GET /api/health`
      on `127.0.0.1:8602`), and `estate-manager-cert.timer` with its
      oneshot `estate-manager-cert.service` (lego, daily renewal; a run
      with nothing due exits 0 and logs *"Skip renewal"*). Their
      registry rows are 443 (`bind:lan`) and 8602, in
      monitorable-project.md §2.1, their ADR-0261.
      The cert unit's result is the only witness of a failed renewal:
      the Let's Encrypt account has no email. Whether to also read the
      served expiry (2027-02-15 when filed) is ours to judge; their
      health endpoint deliberately does not. The declaring session
      states why the freeze admits it.
      **Done by Session 455** (`a68e608`): `estate-manager-https`
      (`kind: http`, port 8602) and `estate-manager-cert-timer`
      (`kind: timer`). The freeze admits it because no code changed:
      the monitorable-project contract requires every live unit to be
      declared, and an undeclared one is an unmonitored finding in the
      next sweep. Reading the served expiry would be new code, so it is
      a v2 line in `ideas.md`.
- [x] **The port pin follows the new row.** The live port table's rows
      outside the audited ranges are now `[443, 22000]` in
      `tests/test_unit_ports.py`; the push suite found it.

## Session 453: the queue library's cancel fix, loaded by a restart (2026-11-16)

Opened on estate message `5d5c92ce-39f1-4ddf-8cd4-16c663e7dab6`.

- [x] **Checked the one caller.** `acquire_review_lease` in
      `sysadmin/core/gpu_lease.py` catches only `QueueUnavailable`,
      `AcquireDropped` and `AcquireTimeout`, so a `CancelledError` still
      reaches the caller after the library's release. No code change.
      `tests/test_gpu_lease.py` and `tests/test_gpu_lease_live.py`
      pass (39).
- [x] **Restarted the daemon at 19:15:37** by SIGTERM (the owner's
      standing ruling of 2026-10-21), so it runs estate-manager's
      `6d274a5`. `/api/health` answers 200.
- [x] **STATUS.md's Alerts paragraph rewritten for 5 rows.** The
      provisioner was rerun at 15:37:30 and its critical row closed at
      15:38.

## Session 452: why estate-broker-provision failed, filed at the estate (2026-11-16)

Opened on Session 451's Next action.

- [x] **Cause measured from the journal of the 2026-11-14 boot.** `eno1`
      had no link from 15:06:05 to 15:33:38, against 4 s on the three
      boots before. mosquitto's address gate gave up at 15:08:26, and the
      provisioner, started at 15:06:20 and waiting 150 s for the broker,
      exited 1 at 15:08:50. The estate's ADR-0260 (on Alfred's message
      `5ee683ac`) now restarts mosquitto when the address arrives. It
      never mentions the provisioner, which is still `failed`.
- [x] **Filed at estate-manager** as
      `d340c4ff-0047-4b93-88da-92ec57ff420a`, with two shapes for a fix
      as a recommendation and the one-off `sudo` rerun as their step.
- [x] **STATUS.md's Alerts paragraph names all 6 rows**, the critical one
      with its own paragraph, and the powerbi-ae idle row with its open
      time. Both Alerts checks read `ok`.

## Session 451: home-manager's frontend entry, logged and checked (2026-11-16)

Opened on estate message `03b92b7c-be7d-419a-a560-4b96348de555`, in
which home-manager said it had added `home-manager-frontend` to
`services.yaml`. The entry is their own commit, `18f9309`.

- [x] **The entry is live.** The daemon restarted at 11:33:02, and
      `/api/sysadmin/status` reads the service `ok` in 9 ms. The 595
      services, registry and port tests pass with it. The unit sweep
      gives it only the `advice`-level "bound the restart loop"
      recommendation that nine other estate units carry. The unit has
      logged nothing at warning or above, so it has no log rows yet.
- [x] **STATUS.md's Deploy sentence rewritten** for the 11:33:02
      restart; its two checks read `ok`.
- [x] **Message `03b92b7c` closed** with a note of the above.
- [x] **Account for the two alert rows STATUS.md's Alerts block does
      not name**, a second concern this session found and did not work.
      Done by Session 452, below.
      `estate-broker-provision critical` has been open since 15:11 on
      2026-11-14: the unit failed at that boot with "broker not
      answering after 150s", although mosquitto has been active since
      21:20 on 2026-11-15. `Project powerbi-ae next action idle` is at
      `info`. The unit is estate-manager's, as Session 402's mosquitto
      gate was, so the work here is a measurement and a filing, then
      rewriting the Alerts paragraph.

## Session 449: Easy Effects on the desktop, and the memory index owed (2026-11-16)

Opened on the owner's request: Easy Effects failing to start. Desktop
configuration only, outside this repository; nothing here changed.

- [x] **Easy Effects runs again.** The Flatpak 7.2.5 segfaulted in its
      bundled GTK 4 at every autostart (dumps from 2026-10-26 on). The
      autostart now runs Arch's `easyeffects` 8.3.2 in service mode,
      and the owner removed the Flatpak. Arch's package needed
      `lsp-plugins-lv2` and `calf`, which the owner installed; without
      them every preset loaded and processed nothing.
- [x] **Spotify alone goes through it**, by `processAllOutputs=false`
      and WirePlumber's remembered target; a `Club Bass` preset was
      tuned by ear. The facts are in the session's memory
      `native-easyeffects-needs-its-plugin-packs`.
- [x] **Compact `MEMORY.md` under 17.1 KB**, a second concern this
      session raised and did not work. A hook flagged the index at
      20.4 KB on 2026-11-16; the byte limit for reading it is 24.4 KB,
      so nothing is truncated yet. The one rule-excused lever (memories
      linked four or more times) frees nothing, since all three are
      session procedure. The bytes are in the link filenames, so
      trimming descriptions cannot reach the target: about 20 memories
      have to go, each checked against the box first (Session 377's
      method). *(Done by Session 450, 20,393 bytes to 16,784, with no
      memory dropped: see that session's block in `HANDOFF.md`. The
      "about 20 have to go" estimate did not hold, because the titles
      were 6.1 KB and repeated their filenames.)*

---

## Session 443: a bug review and v2 proposals (2026-11-11)

Opened on the owner's request for a two-phase review.

- [x] **`docs/review/bug-review.md` and `v2-proposals.md` written**
      (`d1785f2`): 43 findings, 0 critical, 4 high, 19 medium, 20 low.
- [x] **Fix the four high findings**, a second concern found by the
      review and not worked. Each is a bug fix under the freeze, and
      each is its own small change, H1 first:
      H1 remove `POST /api/files/clean/stale-caches` with its tray
      button and recommendation; H2 confirm a duplicate group with a
      full hash before `/clean/duplicates` plans it; H3 read the kernel
      journal with `_TRANSPORT=kernel` so a reboot loses no lines; H4
      declare the tray's two D-Bus slots with `"uint"`.
      Evidence and line numbers are in `docs/review/bug-review.md`.
      **H1 done 2026-11-11, Session 444**: the route, the tray button
      and the empty-directories recommendation are removed.
      **H2 done 2026-11-12, Session 445** (`a31c077`): each fingerprint
      group is split by a full-content SHA-256, and links to the keeper
      are not planned.
      **H3 done 2026-11-12, Session 446** (`212dd5b`): the kernel
      journal is read by `_TRANSPORT=kernel`, in the aggregator's read
      and in the command a log recommendation prints.
      **H4 done 2026-11-13, Session 447** (`bcfec3c`): the slots are
      declared `"uint"`, and a test sends the two signals over a private
      bus to the real `DbusNotifier`. All four high findings are fixed.
- [x] **STATUS.md's Alerts paragraph names 1 of 2 open rows**, a
      second concern Session 444 met and did not work.
      `check-ops-claims.sh` reads 2 unresolved rows against the block's
      1: `Estate project next actions idle` opened 2026-11-10 04:35 and
      the paragraph names only `High disk usage on /`. Also stale:
      `config.yaml`'s comment on `api.auth_token` still lists the
      stale-cache clean among what the token guards.
      **Re-measured 2026-11-13, Session 447:** the unresolved count now
      reads `ok` (1 against 1). The one `no` left is the block setting
      aside `Project % next action idle`: 3 open, 2 of them above
      `info`, so the paragraph should name those two and drop the
      set-aside.
      **Done 2026-11-13, Session 448** (`8ce8732` and the docs commit
      after it): the set-aside is withdrawn and the paragraph names all
      four open rows and counts 4, kaggle's `info` row included, since
      without the set-aside it counts too. The live class
      `TestTheRealBlockDeclaresTheNudgeFamily` went with the
      declaration, and `config.yaml`'s token comment now says "file
      cleans". This reverses Session 438's choice below, which kept the
      declaration for two reasons. First, deleting the test would
      relax a guard to fit the document. The answer: the guard pinned
      that the block declares a family, so with no family declared it
      has nothing to guard, and the synthetic class
      `TestTheFamilyIsJudgedBySeverity` still tests the rule. Second,
      it would be code under the freeze. The answer: it is two test
      deletions that this docs fix needs to keep the suite green.
      `check-ops-claims.sh` reads all `ok`.

---

## Session 441: the freeze admits what an outside date requires (2026-11-09)

Opened on estate message `0c5ffb81-fbb1-4dd8-9643-b0567e7ada82`
(estate-manager): the owner's 2026-11-08 ruling widening the freeze.

- [x] **`CLAUDE.md`'s freeze rule 2 carries the clause**: work a date
      someone else set requires, named with its date and setter, no more
      than the date needs, pointing at estate-manager's
      `monitorable-project.md` §2.4. Prose only; `freeze:` is unchanged.
- [x] **Re-measure STATUS.md's opening block**, found by
      `scripts/check-ops-claims.sh` and not worked (a second concern):
      3 `no` lines on 2026-11-09, the same before this session's edits.
      One unresolved alert is unnamed, and `Project InvestingAssistant
      next action idle` is `warning` inside the family the block sets
      aside as all info. Session 438 fixed the same shape.
      **Done by Session 442**: the Alerts paragraph names `High disk
      usage on /` and counts 1; 2 of the 3 `no` lines read `ok`. The
      `rotating` one stands, as the block already says it will.

---

## Session 440: the session-end hooks go, and a docs-only push skips the box (2026-11-05)

Opened on estate message `efcd2dab-f2f3-4682-80f1-27f00a70e91e`
(estate-manager): the owner's 2026-11-04 rulings on the estate audit.

- [x] **Deleted `session-end-insights.sh` and `session-end-cleanup.sh`**
      from `.claude/hooks/`, with the README and their wiring in
      `.claude/settings.local.json`. Gitignored, so in no commit.
- [x] **A docs-only push skips the box half of pytest** (`30c7230`):
      `always_run: false` and `exclude: '\.md$'` on `pytest-box`.
      Driven at a Markdown-only commit (skipped) and at a config and a
      mixed range (135 passed).

---

## Session 439: World of Warcraft joins the game detector's list (2026-11-05)

Opened on estate message `3e91e0d7-52cd-4368-8f28-5fd19ddc0d1e`
(Alfred).

- [x] **`Wow.exe: WoW` added** to `agents.game_detector.games` in
      `config.yaml`, and delivered by SIGHUP at 09:40:18 with no
      restart (`requires_restart: []`).
- [x] **Read WoW's first span's focus stretches.** The owner started
      WoW during the session (pid 1792797). `GET /api/games/spans`
      served a `WoW` span from 09:43:18, `matched_by: executable`,
      `focus_known: true`, one `focused` stretch. So KWin's probe does
      attribute the Wine window to `Wow.exe`'s pid, and Alfred has
      what its ADR-0164 §2 needs.

---

## Session 438: STATUS.md's opening block re-measured (2026-11-04)

Opened on the handoff's Next action, Session 436's last open item.

- [x] **Deploy.** The daemon restarted at 2026-11-04 09:34:18. An
      estate-manager session ran `sudo systemctl restart` on pts/54, so
      that the daemon would load the estate library that parses
      `freeze:` (estate message `94a1713e`). The code is still `3992b99`.
- [x] **Alerts.** The roll-up `Estate project next actions idle` closed
      at 21:03 on 2026-10-30. Four `usb 7-1` kernel rows opened at
      10:02 when the Corsair headset receiver re-enumerated. They
      closed by themselves at 10:17, as on 2026-10-03 and 2026-10-18,
      and the block was written after that. It names InvestingAssistant's
      `warning` nudge.
- [x] **Filed the timer at go-to-market**, estate message
      `f9784d62-cbdd-4b93-ac23-d6c7fb4ec478`. Its copy job has exited 1
      hourly since 2026-11-02 10:00 (`batch 2 names ec.txt, which is
      gone`), and its handoff did not mention it. go-to-market fixed the
      job in their `1a465b2` at 10:20 and closed the message, and the
      row closed at 10:24, so the block counts 0.
- [x] **Kept the rotating declaration**, though the check says to
      withdraw it. Withdrawing it reds
      `TestTheRealBlockDeclaresTheNudgeFamily`, the family's premise
      guard. Relaxing a guard to fit the document would leave it
      measuring itself, and it would be code under the freeze. So `rotating`
      reads `mismatch` until InvestingAssistant's next action moves; the
      other 12 claims read `ok`.
- [ ] **A nudge row never rises to the estate's rung** (found, not
      worked; a known issue under the freeze). `Project kaggle next
      action idle` is `info` while `:8400/api/projects/attention` rates
      it `warning` at 16 days, because `refresh_alert` refuses a rise
      in place (`may_quieten_in_place`; `docs/design/alerts.md`). So
      the louder rung is never stored. Fix only if it bites.

---

## Session 437: the freeze is declared in the manifest (2026-11-04)

On estate messages `64a3782e-61f3-4f0b-86af-ae9cdf49125b` (the key's
shape) and `94a1713e-4c05-4a14-8f29-1ba5b599ee70` (safe to write).
Manifest in `d59ffe8`.

- [x] **Checked both conditions.** `sysadmin.service` started at
      2026-11-04 09:34:18 GMT, after 09:30; estate-manager's board row
      carries a `freeze`.
- [x] **Wrote `freeze:`** with `version: '1.0'`, `since: 2026-10-30`
      and `until: 2027-02-01`. These are the owner's dates, not the
      2026-11-04 and 2027-01-04 in the estate's template.
- [x] **Verified.** `load_registry` parses it; `/api/projects/managed`
      still serves 42 projects; 140 registry and contract tests pass.

---

## Session 436: the blinded push half hides the rest of the box (2026-11-03)

Opened on the owner's request: fix `SNAG-TEST-020`. Code in `35c26f0`.

- [x] **Confirmed it still happened.** A probe reading
      `~/.claude/settings.json`, the user unit files, `journalctl`
      (system and `--user`) and `systemctl --user` passed 5 of 5 inside
      `scripts/pytest-without-the-box.sh`.
- [x] **Mount namespace over six directories**, each laid over with an
      empty tmpfs: `~/.claude`, `~/.config/systemd/user`,
      `/etc/systemd/system`, `/run/user/<uid>`, `/var/log/journal` and
      `/run/log/journal`. The venv, estate-lib and uv's cache stay, so
      no clone is needed. The non-box half ran in 118 s.
- [x] **Marked the one reader it caught `box`**:
      `test_an_absent_unit_is_indistinguishable_from_an_untriggered_one`
      in `tests/test_services_yaml_live.py`, the premise of two `box`
      classes. It passes on GitHub, whose runner has a user manager.
- [x] **Tested**: `tests/test_blinded_half_live.py` checks each resource
      is present outside, then drives the script at seven absences.
      Against the pre-fix script 6 of 7 fail, all but the database.
- [x] **STATUS.md's test count** reads 4779, the 9 added here.
- [x] **Re-measure STATUS.md's opening block**, found by postflight and
      not worked (a second concern): the daemon has been active since
      the 2026-10-31 14:42 boot, not 10-28; `Project InvestingAssistant
      next action idle` is `warning`, so the rotating set-aside reads
      `mismatch`; and `go-to-market-draft-check-copy-timer critical`,
      open since 2026-11-02 10:03, is unnamed. That unit is
      go-to-market's. Done by Session 438.

## Session 435: the disk alert on / closes (2026-10-30)

Opened on Session 434's Next action, the owner's. No code.

- [x] **Free space on `/`**: the owner uninstalled War Thunder,
      ELDEN RING and Pillars of Eternity (193 GB). The 15:27:10
      snapshot read 76.5 % and `High disk usage on /` resolved at
      15:27:14.
- [x] **STATUS.md's Alerts paragraph** names the one open row left,
      `Estate project next actions idle`; the claim check reads 14 of 14
      `ok`.

## Session 434: STATUS.md's Deploy and prediction claims re-measured (2026-10-30)

Opened on Session 433's Next action. Docs only.

- [x] **Deploy paragraph:** the restart is 2026-10-28 07:02:10, the
      box's boot after an overnight shutdown (the previous boot's
      journal ends 2026-10-27 22:26:33). No code under `sysadmin/` has
      changed since `3992b99`, so the daemon still runs it.
- [x] **The timed prediction came true and was replaced.** The 53
      instants are gone: today's oldest `log_entries` row is
      2026-09-30 04:05 BST, which is today's 03:00 cutoff, so
      retention ran on time. The test still passes rather than
      skipping because 3 new shared instants were ingested between
      2026-10-18 and 2026-10-22, each two records with different raw
      lines. The new prediction: the last pair clears at the 03:00
      run on 2026-11-22, from `purge_statement`'s `ingested_at <
      now − 30 days`.
- [x] **Driven:** `check-ops-claims.sh` reads every claim `ok`, and
      `test_ops_claims.py`, `test_readme_claims.py` and
      `test_snag_claims.py` pass, 686 tests.

---

## Session 433: the notification probe stops reaching the screen (2026-10-30)

Opened on Session 432's Next action, 1.0 item 1. Code in `901e12f`.
With item 2 done by Session 432, both 1.0 items are done and the
feature freeze holds from today.

- [x] **Moved the served half of the hazard off the live bus.** It
      now runs on the blocking half's private bus with
      `test_failure_replay_live.py`'s stand-in owning the name, and
      asserts ownership, the stand-in's id and the announcer's flags.
      Rejected: an opt-in mark on the live call, which the suite would
      then never run; a second close, which cannot reach a cause
      nobody found.
- [x] **Removed the close machinery** and its nine unit tests: 4779
      collected became 4770, and STATUS.md's Testing row says so.
- [x] **Driven:** 8 of 8 green, 0 `Notify` calls on the live bus
      during the run, and two mutations each red on the intended
      assertion.

---

## Session 432: STATUS.md's Alerts paragraph names the open rows (2026-10-30)

Opened on Session 431's Next action, 1.0 item 2. Docs only.

- [x] **Rewrote the Alerts paragraph** from the live table: 2 open,
      `High disk usage on /` and `Estate project next actions idle`, the
      idle-nudge roll-up the estate judge raises above five idle
      repositories (`attention_max_rows`). Both `alerts` and
      `open_titles` pass.
- [x] **Moved `SNAG-TEST-014`'s Status from decided to owed**, per the
      owner's 1.0 ruling, which the Next action guard needed.
- [x] **Two other claims in the same block fail, found by this
      session's check run and not worked.** `daemon_start`: the daemon
      restarted at 2026-10-28 07:02:10 with the boot at 07:01:55, still
      on `3992b99`, and the Deploy paragraph names Session 424's
      restart. `expires`: the 53 shared log instants were due to clear
      at 03:00 on 2026-10-27; measure it, then retire the sentence.
      *(Done by Session 434, 2026-10-30; the prediction was replaced
      rather than retired, see its block.)*

---

## Session 431: the arc tests drive the suite's own interpreter (2026-10-30)

Opened on Session 430's Next action. Code in `34e918c`.

- [x] **Found the cause, and it was not coverage.** The blind half runs
      `.venv/bin/python -m pytest`, so no `VIRTUAL_ENV` reaches the
      fixture's `uv run --with`, and from a directory in no project uv
      picks its own default Python: 3.14.7 since uv installed it on
      2026-10-28. `uv run pytest` inherits the project's 3.12.12 and
      passed on coverage 7.17.0 throughout.
- [x] **Fixed:** the fixture passes `--python sys.executable`. 21 passed
      under the blind wrapper, bare `.venv/bin/python` and `uv run`,
      where the first two failed 7 before.
- [x] **Ran the push-stage checks** over the unpushed range.

---

## Session 430: the owner rules on 1.0 and the feature freeze (2026-10-30)

On estate message `256c64ad-041d-4a78-b136-b33e462bd62f` (estate-manager,
2026-10-30): put a 1.0 scope and a v2 date to the owner. Ruled the same
day; recorded in `CLAUDE.md`, "1.0, then a feature freeze until
2027-02-01". Docs only.

- [x] **Put the review to the owner.** Recommended 1.0 as main stood
      and a v2 date of 2027-01-04; the owner chose 1.0 after two fixes
      and 2027-02-01.
- [x] **1.0, item 1: fix `SNAG-TEST-014`**, the live notification
      witness that leaves its probe on the owner's screen.
      *(Done by Session 433, 2026-10-30, in `901e12f`.)*
- [x] **1.0, item 2: rewrite STATUS.md's Alerts paragraph.** Measured
      2026-10-30: both audit rows have closed (Session 428's item below),
      and the open non-family rows are `High disk usage on /` and
      `Estate project next actions idle`, a title outside the
      `Project % next action idle` family the paragraph sets aside.
      *(Done by Session 432, 2026-10-30.)*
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
- [x] **When the estate announces where a version and freeze date
      live** (its 2026-11-04 sitting), write this repository's there.
      *(Done by Session 437, 2026-11-04, in `d59ffe8`: a `freeze:` key
      in `.project.yaml`.)*
- [x] **Make the pre-push gate green again: `SNAG-TEST-022`.** Found by
      this session's push-stage run: 7 arc tests in
      `tests/test_vacuous_guards_live.py` fail on coverage.py 7.17.0,
      which the drive fetches unpinned. A bug fix, so the freeze admits
      it; the owner's push waits on it. Done by Session 431 in
      `34e918c`; the cause was the interpreter, not coverage.

---

## Session 429: the journal-head helper loses its unrun assert (2026-10-26)

Opened on Session 428's Next action, the third item of Session 426's
block. Code in `99be72b`.

- [x] **Found the cause.** Coverage over the file alone missed all of
      `_journal_head_epoch`, `_skip_if_rotated_out`'s body and both its
      call sites (755, 1043): no read came back empty, so nothing asked
      for the retention horizon. The gate named only line 275 because it
      is the helper's one `assert`.
- [x] **Fixed, not declared.** The assert narrowed `Popen`'s optional
      `stdout` for the type checker, which skips `tests/`; it claimed
      nothing about the box. The helper now runs `journalctl -n +1`
      under `subprocess.run`, the read `journal_horizon.read_head` makes.
      Driven: it matches journalctl's own head in both scopes, and the
      skip fires at `@0` and not at now.
- [x] **Read the postflight's gate**: every evaluable assert ran
      (8331), and it settled Session 426's last item, ticked there.

## Session 428: STATUS.md's alert paragraph names the audit's cause (2026-10-26)

Opened on Session 427's Next action, the second item of Session 426's
block. Docs only.

- [x] **After 05:00 on 2026-10-27, confirm both audit rows closed**:
      `Estate audit checks errored` and `estate-manager-audit-timer
      critical`. Estate-manager's fix (`83bceb7`, their Session 445,
      close note on `f4075b05`) first runs then; on success, drop both
      from STATUS.md's Alerts paragraph and lower its count.
      *(Confirmed closed by Session 430, 2026-10-30; the STATUS.md
      rewrite is carried as 1.0 item 2 in Session 430's block.)*

## Session 427: the audit's failure is estate-manager's (2026-10-26)

Opened on Session 426's Next action, the first item below. Docs only.

## Session 426: the mosquitto gate waited at the boot (2026-10-26)

Opened on Session 425's Next action. Docs only: `SNAG-LOG-021` closed
on the 03:25 boot, recorded under Session 404's item. Its postflight
found three things, recorded here and not worked:

- [x] **`estate-manager-audit.service` failed at 05:03:15 today**
      (exit 1 under `uv run estate-audit`), so this daemon holds an open
      `critical` row, `estate-manager-audit-timer critical`. The unit is
      estate-manager's: read its journal, then file at them if the
      failure is theirs. *(Done 2026-10-26 by Session 427: theirs. It
      has failed every morning since 2026-10-22, always the `vram`
      check: `journalctl --grep` exits 1 when nothing matches, and
      `vram.py`'s journal read takes that for an unreadable journal, so
      a unit whose starts have aged out of the journal errors the check.
      Reproduced on `venture-model-probe.service`. Filed as
      `f4075b05-62ac-4c08-9436-7d61988c5646`; nothing changes here, and
      the row closes when a run succeeds.)*
- [x] **STATUS.md's alert claims read wrong at postflight**: unresolved
      measured 6 against the block's 4, and 10 open against 3 named and
      4 set aside. The new rows are the audit `critical` above and two
      idle nudges (kaggle, imbabots-concepts) at 05:29. Rewrite the
      paragraph once the critical row's cause is known. *(Done 2026-10-26
      by Session 428: the paragraph names the `critical` row, drops the
      resolved `Unusual RAM usage`, and gives the cause and estate's fix;
      both claim checks read ok.)*
- [x] **`tests/test_services_registry.py:275` was never evaluated** by
      the postflight's guard gate: `assert proc.stdout is not None`,
      inside the journal-head helper. Find why no test reached it this
      run, then fix it or declare it with `# may-not-evaluate:`.
      *(Done 2026-10-26 by Session 429, `99be72b`: the helper runs only
      after an empty journal read, and since the 03:25 boot none was
      empty. The assert was a type check, so it went: the head is read
      with `journalctl -n +1` instead.)*
- [x] **Due since the 03:25 boot** (moved from the handoff's Scheduled
      action): `test_it_excludes_systemd_and_would_otherwise_have_counted`
      passes rather than skips, and the gate lists its two declarations
      as evaluated anyway.
      *(Seen 2026-10-26 by Session 429's postflight: the file ran 92
      passed, none skipped; the gate listed `:1035` as declared
      may-not-turn and turned anyway, and `:1046` as declared
      may-not-evaluate and evaluated anyway. Both stay declared, since
      the user journal will rotate the timer's lines out again.)*

## Session 424: a failed GPU recovery opens a critical row (2026-10-26)

Opened on Session 423's Next action. Code in `3992b99`.

- [x] **`GPU Recovery Failed` is declared at `critical`**, in both
      kernels' spellings, and the incident fold leaves it standing beside
      the reset's `warning` row. Live on the daemon since 04:28:17.
- [x] **Check the phone end to end.** No critical alert has been
      published since glance began rendering the topic, so the phone
      half is unseen. A session can publish one test message on
      `estate/alerts/raised` with the `sysadmin-publisher` credential;
      the owner then confirms glance shows it at its next foreground.
      Done by Session 425: published 2026-10-26 14:36:01 UTC through
      `build_payload` with the daemon's credential, title *"TEST:
      end-to-end check of the phone alert path (ignore)"*; the broker
      logged `u'sysadmin-publisher'`, and the owner received it on the
      phone. Which channel it arrived on was not reported.

## Session 423: a failed GPU recovery reaches the phone (2026-10-26)

Opened on the owner's report that the screens never woke on
2026-10-25. The cause was not the dGPU's runtime sleep, because the
udev pin held and the card never suspended that boot. The card's
power-management firmware (the SMU) stopped answering at 21:39, the
full-card reset failed (`GPU Recovery Failed: -62`), and the displays
stayed dead until the owner cut the power at 03:24. The box itself
stayed up. Every alert raised was `warning`, so only the tray rendered
them, on the dead screens. The owner asked for the phone to hear it.

- [x] **Raise a failed GPU recovery as `critical`.** Today the reset
      family opens at `warning` through `CRITICAL_SIGNATURES`
      (`sysadmin/monitor/log_aggregator.py:301`), and a recovery that
      *failed* gets no row of its own. `critical` clears
      `notifications.mqtt.min_severity`, so it is published on
      `estate/alerts/raised`. Read `docs/design/logs.md` and ADR-0007
      before choosing between a declared signature and a distinct alert.
- [x] **Glance renders `estate/alerts/raised`.** Filed at alfred-glance
      as estate message `e8d68ae3-c0a3-426f-b6c0-c5ad7c9a2b5d`. Its
      detail misnames the gate key as `alerting.mqtt.min_severity`;
      the key is `notifications.mqtt.min_severity`. Tick this on their
      close note. Closed 2026-10-26: built as alfred-glance `e6e7b1f`
      (their ADR-0036), shown at glance's next foreground, not live.

## Session 405: SNAG-TEST-014's disposition is readable again (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. None could be started: every entry is decided, blocked or
delegated, `SNAG-LOG-021` still waits on a boot (the box last booted
2026-10-18, before the estate's fix), and `SNAG-LOG-012`'s pre-staged
check still holds. The preflight's one warning was `SNAG-TEST-014`.

- [x] **`SNAG-TEST-014`'s status line uses the comma form**:
      `Open — decided:` read as the token `decided:` and the sweep
      reported it as declaring no disposition. Now `decided, P3:`;
      the open tally reads decided 31, blocked 4, delegated 3, with
      no unknown.

## Session 406: the preflight reads only `## Scheduled action` (2026-10-22)

The published next action: fix the preflight's scheduled-section match,
recorded by Session 404.

- [x] **The awk matches the heading whole**: `/^## Scheduled action[[:space:]]*$/`
      in place of any heading containing "scheduled". Fixed in `622cd92`.
- [x] **2 tests** in `tests/test_handoff_shape.py` lift the awk out of
      the script and run it on forged handoffs; both go red against the
      old match.
- [x] **`SNAG-ESTATE-012`'s check reads `mismatch`** (found this session,
      not worked): `check_unmarked_sentence_invisible` reports that
      STATUS.md's unmarked sentence *"ask estate-manager the Session 33
      question"* now reaches the report, *"the report quotes the sentence
      (estate-manager)"*. Two tests in `tests/test_snag_claims.py`
      (`test_it_holds_against_the_live_reader`,
      `test_a_figure_that_merely_moves_is_unknown_not_a_mismatch`) are red,
      already at `2f98465`, so the pre-push suite is red. The postflight
      also reads STATUS.md's block as 3 unresolved alerts against 5
      measured.

## Session 407: the quotation instrument matches tokens (2026-10-22)

The published next action: find why `check_unmarked_sentence_invisible`
reads `mismatch`.

- [x] **Tokens on both sides**: the baseline's words were subtracted as
      tokens and the second drive searched as a substring, so the live
      alert `estate-manager-audit-timer critical` held the specimen's
      `estate-manager`. Fixed in `a68ab33`; Session 406's item above is
      ticked by it.
- [x] **1 test** injects the hyphenated title into both drives; it goes
      red against the substring search.
- [x] **`SNAG-LOG-022`: baloo's crash loop rotates the journal** (found
      this session, not worked): three premise failures in
      `tests/test_services_registry.py` find no journal records for
      estate-manager units, so the pre-push suite stays red on them. The
      owner ran `balooctl6 disable` on 2026-10-22 and parked it. The tests
      recover at the next boot and after `estate-manager-review`'s
      2026-10-26 run; tick this when they pass.
      Ticked by Session 413: they skip on retention now (`a3aeb4b`).

## Session 408: the blip row reads the service's own log (2026-10-22)

The published next action: the highest-ranked open snag a session can
start now. None could be started; `SNAG-SVC-001` (P3) waited only on an
owner ruling, which the owner gave this session: (b), give the row
evidence.

- [x] **Blip times leave the scorer**: `ReliabilityScore.episode_starts`,
      dropped by `as_dict` so the wire shape is unchanged.
- [x] **`fetch_blip_logs`** reads the service's `error`/`critical`
      lines within 60 s of each blip, only for blip-shaped scores; a
      live test drives the real query inside a rolled-back transaction.
- [x] **The row's three readings**, correlated one blip at a time
      through `log_actions.correlate`; 14 tests, and the one-call-per-blip
      rule goes red under a whole-window call. Closed `SNAG-SVC-001` and
      retired its check in `d604dfd`.
- [x] **Daemon restarted** onto `d604dfd` at 21:08:24 (PID 2577593).
- [x] **STATUS.md's Alerts paragraph is stale** (found this session, not
      worked): it names 3 open rows and the box holds 5. The two it
      does not name are `Estate audit checks errored` and
      `estate-manager-audit-timer critical`, both opened today and
      estate-manager's to fix. Rewrite the paragraph to name all five so
      the `alerts` and `open_titles` claims read `ok`. Done by Session 409.

## Session 409: STATUS.md names all five open alerts (2026-10-22)

The published next action: Session 408's item above.

- [x] **The Alerts paragraph names 5 rows**, adds the two estate audit
      alerts with their open times and cause, and refreshes the disk
      figure to 87.2 %. `sysadmin-check-claims` reads every claim `ok`,
      `alerts` and `open_titles` among them.

## Session 416: journald's cap is 8G (2026-10-24)

The owner ruled on Session 414's open item: raise the cap to 8G.

- [x] **Wrote the drop-in and restarted journald** through `pkexec`.
      `/etc/systemd/journald.conf.d/size.conf` holds `SystemMaxUse=8G`.
      journald restarted at 11:52:22 and logged `System Journal … is
      3.9G, max 8G, 4G free`; a `logger` line written after it reads
      back. No change in this repository's code or config.
- [x] **Re-forecast the window.** With 4G free at about 260 MB a day,
      nothing is vacuumed for about two weeks, so the window lengthens
      by a full day a day. It then settles near 30 days at today's rate,
      against the 15 days the 4G cap would have given.
- [x] **Re-pin STATUS.md's Alerts paragraph.** A second concern, named
      and not worked: `check-ops-claims.sh` measures 4 unresolved rows
      against the paragraph's 5, because `llama-server degraded`
      resolved at 08:24 and `estate-manager-audit-timer critical` at
      05:04 today.

## Session 417: CI deselects the nudge family's live half (2026-10-24)

The published next action: fix or retire the failing GitHub CI per
`SNAG-TEST-019`.

- [x] **Marked `TestTheRealBlockDeclaresTheNudgeFamily` `box`**, in
      `60872fe`, as its sibling already was. Under `-m "not box"` the
      file deselects 4 tests, not 2; on the box the class passes.
- [x] **See the next GitHub run on `main` green** after the owner's
      push (`gh run list --limit 1`). Seen by Session 420: run
      `40100822374` at `181523f`, which contains `60872fe`, passed.
- [x] **Catch a missing `box` mark before push.** A second concern,
      named and not worked: the pre-push gate runs against the live
      database, so a test that reads it without the mark passes there
      and fails only on GitHub. This is the second time
      (`SNAG-TEST-015` was the first). Done by Session 419 in
      `29d67fc`.

## Session 418: the Alerts paragraph names 4 rows (2026-10-24)

The published next action: re-pin STATUS.md's Alerts paragraph per
Session 416's block, and check the newest GitHub run on `main`.

- [x] **The Alerts paragraph names 4 rows**, dropping `llama-server
      degraded` (resolved 08:24) and noting that
      `estate-manager-audit-timer critical` reopened at 05:09, five
      minutes after the old row resolved, when the estate's 05:05 audit
      failed again. Disk refreshed to 88.0 %. `check-ops-claims.sh`
      reads every claim `ok`.
- [x] **The CI check is still owed.** `main` is 5 commits ahead of
      `origin/main`, so the newest run (`40072243834`, 06:57, red)
      predates `60872fe`. Session 417's item above stays open until the
      owner's push runs. Discharged by Session 420: run `40100822374`
      passed.

## Session 422: the retention skip is declared to the guard gate (2026-10-24)

The published next action: declare the journal-retention skip at
`tests/test_services_registry.py:1033` and `:1041`, per `SNAG-TEST-021`.
Code in `f2ebbac`.

- [x] **Declared both sites.** A `# may-not-turn:` on the sum and a
      `# may-not-evaluate:` on the assert, each naming the rotated-out
      timer lines and Session 413's forced-zero-horizon run.
- [x] **Ran the gate.** `check-vacuous-guards.sh` over the full suite
      exits 0: 8314 asserts, 10 declared may-not-evaluate, 20 declared
      may-not-turn, both new sites among them.

## Session 419: the push gate runs the non-box half blind (2026-10-24)

The published next action: make the pre-push gate catch a test that
reads the live database without the `box` mark, per Session 417's block.
Code in `29d67fc`.

- [x] **Split the gate's pytest hook in two.** `-m box` runs live;
      `-m "not box"` runs through `scripts/pytest-without-the-box.sh`
      in a network namespace of its own, where PostgreSQL and every
      other localhost service refuse the connection.
- [x] **Falsified at `SNAG-TEST-019`'s defect.** With the mark stripped
      from `TestTheRealBlockDeclaresTheNudgeFamily`, the blinded run
      fails the same 2 tests CI did; unblinded, the same selection
      passes.
- [x] **Marked 3 more live readers `box`**, found by the first blinded
      run: `tests/test_estate_port_join_live.py` (reads `ss`) and the
      snag-claims queue check against estate-manager's database. They
      skip on GitHub only because a path is absent there.
- [x] **Blind the rest of the box.** The namespace hides the network
      only: `~/.claude/settings.json`, the journal, `systemctl --user`
      and the unit files are still read. `SNAG-TEST-020`. Done by
      Session 436 in `35c26f0`.

## Session 421: CI is green with the blinded gate (2026-10-24)

The published next action: check the newest GitHub run on `main` after
the owner's push of `29d67fc` and `c278c85`. Docs only.

- [x] **Read the run.** `40105529365` on `8ecb43c` (15:07, 4m17s)
      passed. `origin/main` is `8ecb43c`, so it covers Session 419's
      gate split and its 3 `box` marks, and Session 420's
      `UV_OFFLINE=1` fix.
- [x] **Declare the retention skip to the vacuous-guard gate.** A
      second concern, named and not worked: postflight flags
      `tests/test_services_registry.py:1033` and `:1041` because the
      journal no longer holds `estate-manager-scan.timer`'s records.
      `SNAG-TEST-021`. Done by Session 422 in `f2ebbac`.

## Session 420: CI is green again (2026-10-24)

The published next action: check the newest GitHub run on `main` after
the owner's push. Docs only.

- [x] **Read the run.** `40100822374` on `181523f` (14:03, 2m53s)
      passed its one job, `test`. `60872fe` is an ancestor of
      `origin/main`, so the run covers `SNAG-TEST-019`'s fix; the last
      red run was `40072243834` at 06:57.
- [x] **Fixed the blinded half's dependence on uv's cache**, in
      `c278c85`. The closing pre-push run failed 10 tests and errored
      21: `tests/test_vacuous_guards_live.py` and
      `TestTheBlindElementCheck` call `uv run --with 'coverage[toml]'`,
      which re-reads PyPI's index once its cached copy is stale, and the
      namespace has no route out. `UV_OFFLINE=1` in
      `scripts/pytest-without-the-box.sh` resolves from the cache; the
      half then passed, 4547 tests. Rejected: marking those tests `box`,
      which would drop them from CI, where the network is present.
- [x] **The run for `29d67fc` and `c278c85` is unseen.** `main` is
      ahead of `origin/main` with Session 419's gate split, its 3 new
      `box` marks and this fix; the first run after the owner's next
      push covers them. Seen by Session 421: run `40105529365` on
      `8ecb43c` (15:07, 4m17s) passed.

## Session 415: the journal's window is watched (2026-10-23)

The published next action: build the journal-horizon watch in Session
414's block. Code in `07e0e7e`, tests in `3581299`.

- [x] **The sysadmin agent watches the journal.** `Short journal
      window` opens when the newer of the system and user journals'
      oldest records is under 7 days old; `Core dump loop in <exe>`
      when one executable dumps core 10 times in 60 minutes. Both are
      `warning`, resolve their own rows by id, and hold open rows when
      a read fails. Thresholds are in `config.yaml` under
      `agents.sysadmin.journal_horizon`.
- [x] **Deployed and driven.** The daemon restarted at 21:59:35; the
      22:04:35 run raised the window row at 3.41 days and found no loop.

## Session 414: the journal window is measured and logged (2026-10-23)

The owner asked this session to act on estate message
`4a35a2e7-46b5-40cc-a964-1adec1aee528` from venture-assistant: the
journal reached back only to 2026-10-20 12:16, so its nightly drain for
10-17 to 10-20 was gone. Docs only; no code, no restart owed.

- [x] **Measured the cause.** journald runs on defaults (no
      `journald.conf.d/`), so its cap is 4G for system and user files
      together, and it is full (4.1G in 59 files). baloo's crash loop
      filled it: 19k `baloo_file_extractor` core dumps on 10-20, 89k on
      10-21 and 99k on 10-22 to 15:55, when the owner ran
      `balooctl6 disable`. Since then, 3 non-baloo dumps.
- [x] **Forecast the recovery.** Since the loop stopped, the journal
      writes about 260 MB a day on disk (llama-server 152k lines and
      Steam 81k today). Each day's vacuum removes about 2.5 hours of
      flood files, so the window lengthens by most of a day per day.
      The flood files (about 3.6G) are gone in about two weeks, and the
      window then settles near 15 days at today's rate, not the 34.46
      days estate-manager's ADR-0185 once recorded.
- [x] **Closed the message** as `sysadmin-assistant`, naming the two
      items below.
- [x] **Owner: whether to raise journald's cap.** Ruled 8G on
      2026-10-24 and applied by Session 416. Recommendation was: a
      drop-in `/etc/systemd/journald.conf.d/size.conf` with
      `SystemMaxUse=8G`, about two weeks more history for 0.25 % of a
      disk with 192G free.
- [x] **Watch the journal's horizon here.** Done by Session 415 in
      `07e0e7e` and `3581299`. Nothing in this service
      noticed three days of core dumps or the window collapsing; a
      neighbour did. Alert when the oldest retained record is younger
      than a threshold, or when core dumps from one executable pass a
      rate, so the next loop is caught in hours. ADR-0185 places the
      box's disk disposition with this repository.

## Session 413: a journal premise skips on retention (2026-10-23)

- [x] **Closed `SNAG-LOG-022`** in `a3aeb4b`: the three journal-premise
      tests skip when the records they want predate the journal's oldest
      retained record, so the pre-push suite no longer fails on the
      box's log volume.
- [x] **Moved Sessions 408 to 393** from `HANDOFF.md` to
      `HANDOFF-archive.md`, under the 500-line bound.

## Session 412: the idle-nudge family is set aside (2026-10-23)

- [x] **Closed `SNAG-DOCS-035`** in `cfef2c8`: `<!--check:rotating-->`
      declares a title pattern, its open rows are set aside from the
      `alerts` and `open_titles` claims, and `check_rotating` withdraws
      the exemption if a member is above `info`. STATUS.md's Alerts
      paragraph declares `Project % next action idle` and pins 3 rows.

## Session 411: STATUS.md names all six open alerts (2026-10-23)

- [x] **Rewrote STATUS.md's Alerts paragraph for the six open rows.**
      Added `Project Athenaeum next action idle` and `Project portfolio
      next action idle`, dropped the resolved clyde-automation-site row,
      refreshed the disk to 87.3 %, and named the three journals the
      estate's `vram` check could not read (it named one). Every
      `sysadmin-check-claims` claim reads `ok`.
- [x] **Fix `SNAG-DOCS-035`**: the idle-nudge rows rotate each morning,
      so the paragraph goes stale daily. Done by Session 412.

## Session 410: no open snag can be started (2026-10-23)

The published next action: the highest-ranked open snag a session can
start now. None could be started. Of 38 open entries, 31 are decided,
4 blocked and 3 delegated, and no blocking event has happened:

- the box has not rebooted since 2026-10-18 10:16, so `SNAG-LOG-021`
  and `SNAG-LOG-022`'s timer records still wait on the next boot;
- `SNAG-TEST-014`'s probe record holds 405 runs, every one `closed`,
  so the popup has not recurred;
- `SNAG-AGENT-012`'s family is empty: the one open row with
  `arbitration` details reads `idle` at `critical`, not a quietened
  lease stop, and `SNAG-AGENT-013`'s `auto_restart: true` count is 0;
- `SNAG-GPU-003` (P3) was ruled "not built" by the owner on 2026-09-23.

- [x] **Ticked Session 402's stale `571f2f12` item**: it was answered
      and logged by Session 404, whose boot check is the live item.
- [x] **STATUS.md's Alerts paragraph is stale again** (found this
      session, not worked): `sysadmin-check-claims` reads 6 unresolved
      rows against the block's 5. `Project clyde-automation-site next
      action idle` resolved at 05:09 today, and `Project Athenaeum next
      action idle` and `Project portfolio next action idle` opened at
      the same instant. Rewrite the paragraph for the six rows. It went
      stale about seven hours after Session 409 wrote it, because the
      idle-nudge rows change each morning: all three moved at 05:09:24.

## Session 404: venture-embed stops declaring holds_vram (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Every open entry is decided, blocked or delegated except
`SNAG-GPU-008` and `SNAG-LOG-021`, and both had moved: the race
`SNAG-GPU-008` waited on was settled by venture-assistant on
2026-10-17, and estate-manager answered `571f2f12` at 15:51 today.

- [x] **`venture-embed` drops `holds_vram`** in `services.yaml`; the
      shipped-declaration test expects two services and goes red with
      the old line restored. Closed `SNAG-GPU-008` in `1687713`.
- [x] **ADR-0007 §2.5**, and the comments in `gpu_context.py`,
      `gpu_residency.py`, `services.py`, `CLAUDE.md` and
      `docs/design/gpu.md` moved to the past tense.
- [x] **Daemon restarted** onto `1687713` at 17:40:06 (PID 565829).
- [x] **Estate message `571f2f12` logged**: closed by estate-manager,
      taken as asked (their `69b11db`, ADR-0259). Recorded on
      `SNAG-LOG-021`, which is now blocked on the next boot.
- [x] **At the next boot, confirm the mosquitto gate's wait**: the boot's
      journal shows `listener address assigned after N s; starting
      mosquitto` and `sysadmin.alerts` holds no `Log error:
      mosquitto.service — Failed to start` row for it; then close
      `SNAG-LOG-021`. *(Done 2026-10-26 by Session 426: the 03:25 boot
      logged `assigned after 4 s`, `NRestarts=0`, no warning-level line
      and no alert row. `SNAG-LOG-021` closed.)*
- [x] **The preflight's scheduled-section match is too wide** (found
      this session, not worked): the awk in
      `scripts/claude-preflight.sh` takes the first `## ` heading whose
      text contains "scheduled", so with no `## Scheduled action`
      section it printed `## Session 392: the scheduled-section assert
      is declared` and its bullets as a scheduled action. Likely fix:
      match the heading `## Scheduled action` itself.

## Session 403: the route's condense pass waits out its own first pass (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Every P3 entry is still decided, blocked or delegated;
`SNAG-API-006` is decided, `SNAG-GPU-008` waits on a restart and
`SNAG-LOG-021` on estate message `571f2f12`, so `SNAG-GPU-007` was
first.

- [x] **The condense call waits for its own tail**: `generate` takes
      `follows_own_inference` and polls the counter for up to 1 s
      before its single read. Closed `SNAG-GPU-007` in `baa48ca`.
- [x] **5 tests** in `tests/test_llm_client.py` and
      `tests/test_word_limit.py`; 3 go red with the wait removed.
- [x] **Restarted `sysadmin.service`** onto `baa48ca` at 16:53:03
      (PID 271346); `/api/health` answers `healthy`.

## Session 402: mosquitto's boot refusal is asked of the estate (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Every P3 entry is still decided, blocked or delegated, and
`SNAG-API-006` and `SNAG-GPU-008` are as Session 398 left them, so
`SNAG-LOG-021` was first. Its preferred fix is in estate-manager's
drop-in, so the work here was a measurement and a filing.

- [x] **Re-measured the refusal**: 5 boots under the gate, one
      self-closing `warning` each; `eno1` arrives 3.9–4.6 s after the
      refusal on the four readable boots.
- [x] **Asked estate-manager for a waiting gate**, estate message
      `571f2f12-f7fc-46d6-89ae-5d9488c67e5e`, with the start-limit cost
      a wait inside each attempt adds.
- [x] **Act on estate-manager's answer to `571f2f12`.** If they change
      the gate, check the next boot logs no `Failed to start` and close
      `SNAG-LOG-021`. If they decline, price shape (b), pairing the two
      lines of one start job in the aggregator. *(Ticked 2026-10-23 by
      Session 410: they changed the gate, Session 404 logged the answer,
      and the boot check is Session 404's own item.)*

## Session 400: the advice reads stream in partitions (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Every P3 entry is still decided, blocked or delegated, and
`SNAG-API-006` and `SNAG-GPU-008` are as Session 398 left them, so
`SNAG-SVC-008` was first.

- [x] **Both advice reads stream through a server-side cursor**, 2,000
      rows a round trip, on the session's Core connection. Worst
      `/ping` wait behind `/actions` 0.66 → 0.27–0.35 s under the
      unit's quota. Closed `SNAG-SVC-008` in `e35fd40`.
- [x] **3 tests** in `tests/test_off_loop.py`, and `StreamedResult` in
      `tests/conftest.py` for the routes' existing tests.
- [x] **Restart `sysadmin.service`** so the daemon runs the streamed
      reads: `kill -TERM` on its main PID, no sudo while it is up. The
      owner's step under auto mode. Done by Session 401 on the owner's
      prompt; the daemon came back at 15:25:08 on 2026-10-21.

## Session 398: a run of an agent already running is declined (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Every P3 entry is decided, blocked or delegated;
`SNAG-API-006` is decided and `SNAG-GPU-008` waits on a reset after a
boot start, so `SNAG-AGENT-014` was first.

- [x] **`BaseAgent.run` declines an overlapping run** (`99f52ab`): a
      per-name `threading.Lock`, taken without blocking. Closed
      `SNAG-AGENT-014`.
- [x] **8 tests** in `tests/test_agent_run_overlap.py`, falsified by
      removing the check and the release.
- [x] **Restart `sysadmin.service`** so the daemon runs `99f52ab`:
      `kill -TERM` on its main PID, no sudo while it is up. The
      session's attempt was refused by the permission check, so it is
      the owner's step. Done by the owner at 12:33:27 on 2026-10-21,
      recorded by Session 399.
- [x] **STATUS.md's alerts sentence** names the fourth open row,
      `venture-chat unreachable`, opened 10:55 today.

## Session 397: go-to-market's API on 8950 is watched (2026-10-21)

Estate message `495f072e`: go-to-market committed its own
`services.yaml` entry (`970ba50`) the day `go-to-market-api.service`
was made. Applied by reload, no restart.

- [x] **`go-to-market-api` applied** by `POST /api/sysadmin/reload` at
      09:32:10 UTC, which reported that one entry added and nothing
      needing a restart. A scan stored it `ok` at 09:32:15 UTC, 4 ms;
      `/api/health` answered `healthy` with the database connected.
- [x] **Estate message `495f072e` closed**, with a note naming the
      commit and the first stored check.

## Session 396: the roll-up sat unread five days, not eight (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Every P3 entry is decided, blocked or delegated; `SNAG-GPU-008`
waits on a reset after a boot start, so `SNAG-DOCS-033` was first.

- [x] **Measured** the roll-up's life in `sysadmin.alerts`: open from
      2026-08-07 10:20 to 2026-08-12 16:08 under four titles, five days.
      The snag's "one day" was the `17 findings` title's age alone.
- [x] **Corrected** twelve sites and the `SNAG-ESTATE-001` bullet
      (`2ec118d`), two of them outside the snag's sweep. Closed
      `SNAG-DOCS-033`.
- [x] **Removed** a stray `Status: Open` line Session 395 left under
      the closed `SNAG-TEST-017`.

## Session 395: the idle-queue assert is declared (2026-10-21)

The published next action: give `SNAG-TEST-017`'s idle-queue assert a
witness or a declaration, the shape `SNAG-TEST-016` closed with.

- [x] **Declared** (`74b919d`): a `# may-not-evaluate:` comment above
      `tests/test_arbitrated_stops_live.py:210`, the reverse of the
      granted branches' declarations in the same file, naming the
      recorded half's `test_no_active_lease_is_idle_and_not_unread` as
      the witness. Closed `SNAG-TEST-017`.
- [x] **Checked** at the gate's reader with the assert marked
      unexecuted: undeclared before, declared after.

## Session 394: the alerts sentence names four rows; the off-loop assert has a witness (2026-10-21)

The published next action: rewrite STATUS.md's alerts sentence, then
the highest-ranked open snag a session can start now. Every P3 entry is
decided, blocked or delegated; of the P4 entries with no disposition,
`SNAG-TEST-016` is the one the vacuous-guard gate reports at every close.

- [x] **Rewrote the alerts sentence**: 4 open rows, all named, and both
      `alerts` and `open_titles` checks read `ok`. The new row is
      `Project clyde-automation-site next action idle`; the ProductHunt
      429 Session 393 saw had resolved.
- [x] **Closed `SNAG-TEST-016`**: the comprehension moved into
      `_dependency_calls`, and a new test drives it on
      `/api/units/status`, which does take the request session. The
      gate's line now turns, and the assert is shown able to fail
      (`7881ca3`).

## Session 393: the GPU-context reader fired on real resets (2026-10-21)

The published next action: the highest-ranked open snag a session can
start now. Session 392 passed over `SNAG-GPU-001` (P2) as decided, but
its rank was waiting on a reading, and the resets it waited for had
already happened on 2026-09-30. Taking that reading needed nothing from
the owner.

- [x] **Read and closed `SNAG-GPU-001`**: 3 resets, 3 of 3 stored;
      `venture-chat` flagged before both of its aborts and served nothing
      while flagged; `llama-server` was flagged 2 h 41 m and was never
      submitted to; both `degraded` alerts opened 53 minutes before the
      first abort. Docs only, so no restart is owed.
- [x] **STATUS.md's alerts sentence is stale**: the block names 3
      unresolved rows; the preflight measured 4 at this session's start
      and 5 at its close. A second concern, named and not worked here.
      Rewritten by Session 394 to name all 4 open rows (the ProductHunt
      429 had resolved by then).

## Session 392: the scheduled-section assert is declared (2026-10-20)

The published next action: the highest-ranked open snag a session can
start now. `SNAG-TEST-018` (P4) was the only entry declared owed; the
P2 and P3 entries are decided or delegated.

- [x] **Declared** (`0b5a39b`): a `# may-not-evaluate:` comment above
      `tests/test_handoff_shape.py:133`, naming the test class that
      drives the same pattern at forged documents. The gate lists it as
      declared. Closed `SNAG-TEST-018`.
- [x] **Left as found:** the gate still exits 1 on
      `tests/test_off_loop.py:99`, which is `SNAG-TEST-016`, open and not
      worked here. `SNAG-TEST-017` did
      not show on this run because the GPU queue was idle.

## Session 391: the API token is a systemd credential (2026-10-20)

The published next action: the highest-ranked open snag a session can
start now. `SNAG-GPU-001` (P2) waits on a real GPU reset, so the first
startable one was `SNAG-API-005` (P3), the only entry declared owed.

- [x] **Daemon half** (`4ef799f`): `sysadmin/core/api_token.py` reads
      `$CREDENTIALS_DIRECTORY/api-token`; `require_auth` prefers it over
      `api.auth_token`.
- [x] **Tray half and unit line** (`17701c9`): `LoadCredential=api-token:`
      on `sysadmin.service`; the tray sends systemd's delivered copy, per
      request, to the daemon's origin only.
- [x] **Installed by the owner** (20:25:27) and probed live: 401 without
      the token, 200 with it, the tray's worker 200 with the header on
      8500 and without it on 8400.
- [x] **Closed `SNAG-API-005`; opened `SNAG-API-006`** for what a token
      the tray can read cannot stop: the owner's own processes.

## Session 390: the token surface becomes a standing rule (2026-10-20)

The owner asked this session to act on estate message
`21860cb6-753f-42f5-954c-7ea872a4be83`. Docs only; no restart owed.

- [x] **Drove the recipe once.** Minted a `sysadmin-assistant` token,
      `/auth/whoami` read *"Claude Code session in sysadmin_assistant"*,
      revoke answered 204 and the token then got 401. No block written.
- [x] **Wrote it into CLAUDE.md** ("Writing to Alfred's planner"), which
      every session here loads; Alfred's own mint hook does not reach this
      repository, so this is the prompt the message asked for.
- [x] **Closed the message** as `sysadmin-assistant`.

## Session 389: Alfred's `sysadmin-assistant` token surface (2026-10-20)

Estate message `21860cb6-753f-42f5-954c-7ea872a4be83` from Alfred
(ADR-0176). Docs only; no code, no restart owed.

- [x] **Read and logged the message.** Alfred now accepts
      `{"surface":"sysadmin-assistant"}` on `POST /auth/session`
      (loopback, port 8100), so a session here no longer borrows `cv`,
      `claude` or `web`. Nothing was minted: no task needed it.
- [x] **Use the surface when a task needs Alfred's planner for downtime
      or sudo** (the owner's stated use). *(Moved by Session 390 into
      CLAUDE.md, "Writing to Alfred's planner", as a standing rule; the
      message is closed.)* Mint with
      `curl -s -X POST http://127.0.0.1:8100/auth/session -H 'Content-Type: application/json' -d '{"surface":"sysadmin-assistant"}'`,
      send `Authorization: Bearer <token>`, and revoke at session end with
      `DELETE /auth/device-tokens/<id>`. The token reads and writes every
      domain; the server restricts nothing about changing blocks this
      session did not create (Alfred row 387). Close message
      `21860cb6-753f-42f5-954c-7ea872a4be83` as `sysadmin-assistant`
      once that has been done.

## Session 388: `ops_claims.py` stops calling the region append-only (2026-10-19)

Session 387's next action. Comments only; no restart owed.

- [x] **Close `SNAG-DOCS-034`.** Three present-tense statements in
      `sysadmin/ops_claims.py`, not two: rule 10's heading, the
      `daemon_start` comment, and `check_open_titles`' docstring, which
      the snag did not list. Each now says the region *was* append-only
      and names `docs/roadmap/archive/status_opening_block_2026-10-19.md`.
      Code in `f8ce7ce`.
- [x] **The same tense in the tests.** `tests/test_ops_claims.py` still
      says the region *is* append-only at lines 1571, 1977, 2486 and
      3558 (docstrings). Lines 1195, 1611 and 3047, and
      `tests/test_claude_md_registry.py:402`, speak of the past or of
      append-only documents in general and stay. Left out to keep this
      sitting to the file the snag named.
- [x] **STATUS.md carries `**Last Updated**` twice** (2026-10-19 and
      2026-10-18, lines 2 and 3). Seen in passing; older line deleted in
      `d75e751`.

## Session 387: STATUS.md's opening block is archived (2026-10-19)

Session 386's next action. Docs and tests only; no daemon code changed,
no restart owed.

- [x] **STATUS.md went from 8,310 lines to 110.** The opening block,
      Sessions 10 to 384's dated announcements, moved unedited to
      `docs/roadmap/archive/status_opening_block_2026-10-19.md`, newest
      first. Only its 15 relative links changed, re-based on the
      archive's directory; every other line was compared with the
      original and matches.
- [x] **A current block replaces it, one paragraph per standing claim.**
      Nine markers moved into it: `deploy`, `daemon_start`, `health`,
      `schema`, `alerts`, `open_titles`, two `flapping` and the
      `expires` prediction for 2026-10-27 03:00. The tenth,
      `migration_head`, marked a prose sentence that still said head
      019; the Quick Status table already states head 021 beside its own
      marker, so the stale sentence went to the archive rather than
      being restated. The block's first paragraph asks for claims to be
      rewritten in place from now on, not added as dated paragraphs.
- [x] **The alert claim was already stale and is corrected: 2 → 1.**
      `Unusual disk / usage` resolved at 11:33:32 today. The open row is
      `Project InvestingAssistant next action idle`.
      `check-ops-claims.sh` reads all `ok` after the move.
- [x] **Four tests assumed the block only grows, and now read the
      archive as history.** `tests/test_ops_claims.py` gains
      `with_history()`, which puts the archived block's prose, markers
      blanked, ahead of the live region. The clock-collision drives, the
      `05:45` zone-fault drive and the superseded-restart count use it.
      The unmarked-figure scope test now anchors on the current
      paragraph's "7-day window" instead of the archived "11.3 %".
      Rejected: lowering the 86-clock floor, which empties the hazard
      drive, and `git show` of the old commit, which skips on a shallow
      clone. Side gain: the "pinned by its own sentence alone" drive was
      going to skip on the lean block and now runs.
- [x] **Nothing else reads the moved text.** `check-snag-claims.sh`
      reports the same as before the move apart from live readings, and
      estate-manager's `estate_service` has no reader of STATUS.md.
- [x] **Fix `SNAG-DOCS-034`**: `sysadmin/ops_claims.py` still says in
      the present tense that the printed region is append-only (rule 10
      at line 179, the `daemon_start` comment at line 402). Comments
      only. Done by Session 388.

## Session 386: STATUS.md's Recently Completed is archived (2026-10-19)

Session 385's next action. Docs only; no code changed, no restart owed.

- [x] **STATUS.md went from 14,615 lines to 8,310.** Sessions 10 to 344
      moved, newest first as they stood, to
      `docs/roadmap/archive/status_completed_2026-10-19.md`. Kept:
      Sessions 349 to 374, the same two-week cut Session 385 made in
      this file. One pointer line replaces the old one.
- [x] **No check reads the moved text.** `ops_claims.printed_region`
      ends at the first `## ` heading after `## Quick Status`, which is
      `## Recently Completed`, and that heading stays. Lines 1 to 8,302
      are byte-identical to HEAD; `check-ops-claims.sh` reads all
      `ok`. No live reader in estate-manager's code; its ADR citations
      of STATUS.md line numbers are dated history.
- [x] **Moved text is unedited except for 10 relative links**, re-based
      on the archive's directory, found with `tests/test_doc_links.py`'s
      own regex. A first sweep with a hand-written `grep` found none;
      the link test caught all 10.
- [x] **A separate archive file, not an appendix to
      `completed_2026-10-19.md`**: that file's header says it came from
      tasks.md, and the same sessions would have stood in it twice.
- [x] **STATUS.md's opening block, lines 1 to 8,242, is left as found.**
      It is about 300 dated announcements, and it is the region
      `ops_claims.py` parses. Ten live check markers sit in it, from
      line 14 (`alerts`) to line 8,136 (`migration_head`), so archiving
      it means moving those claims into a current block first. Three
      more `<!--check:` strings at lines 2,423, 2,520 and 4,341 are
      quoted in backticks and are not markers. Done by Session 387.

## Session 385: the roadmap and the handoff are archived (2026-10-19)

The owner's request: archive old tasks, snags and handoff items. Docs
only; no code changed, no restart owed.

- [x] **tasks.md went from 18,831 lines to about 1,270.** Sessions 24
      to 344, the 2026-08-13 cutover notes and the completed Maintenance
      items moved, in their original order, to
      `docs/roadmap/archive/completed_2026-10-19.md`. Kept: Sessions 345
      to 384 (the last two weeks), Session 286 for its one unticked item,
      and the Backlog, which holds the other.
- [x] **Moved text is unedited except for 44 relative links**, re-based
      on the archive's directory so `tests/test_doc_links.py` stays
      green. Checked by comparing every line before and after: the only
      lines lost are those 44.
- [x] **The two "⚠️ Pending" Maintenance notes from August were moot**
      and moved with the rest. The daemon was last started 2026-10-18
      22:03:29. `sportsanalyser-backend.service` is disabled and inactive
      on purpose: the owner stopped the sports analyser (Session 352).
- [x] **snag_list.md: only the Session 34 and 37 write-ups moved**, to
      the same archive file. Their one-line rows stay in the Fixed
      table. Open entries were not touched: closing one is a judgement
      about the box, not housekeeping. Fixed `SNAG-ESTATE-*` rows also
      stay, because `tests/test_snag_estate_series_is_closed.py` and
      estate-manager's "Also minted" markers read them in this file.
- [x] **HANDOFF.md went from 418 lines to about 150.** Sessions 369 to
      379 moved to the top of `HANDOFF-archive.md`, newest first.
- [x] **`docs/README.md`'s roadmap figure re-measured**: about 37,000
      lines, up from 32,000 on 2026-09-26. The archive move does not
      change it: `tests/test_docs_index.py` counts tracked files matching
      `docs/roadmap/*.md`, and git's pathspec `*` matches the `archive/`
      subdirectory too. The first attempt wrote 19,500, measured while
      the new archive file was still untracked; the full suite caught
      it at 48 % adrift.
- [x] **STATUS.md is 14,615 lines and was left as found.** Lines 1 to
      8,242 come before `## Quick Status`, and Recently Completed runs
      from 8,267 to 14,611. `sysadmin/ops_claims.py` re-measures that
      file's opening block, so moving any of it is a sitting of its
      own, after reading `docs/design/status-claims.md`. Done by
      Session 386.

## Session 384: a VRAM resident evicted to GTT reads degraded (2026-10-18)

Estate message `af170afe-54d0-4997-8a10-42267c6a2214`: a game had
pushed 1.0 GiB of `alfred-inference` into GTT, nothing moves it back,
and the estate's queue will not publish the per-resident split.
Commit `08a2235`; the rules are in `sysadmin/monitor/gpu_residency.py`
and `docs/design/gpu.md`.

- [x] **A third term on the `holds_vram` check.** It reads the unit's
      `MainPID`, sums `drm-total-vram` less `drm-resident-vram` over
      its distinct dGPU clients in `/proc/<pid>/fdinfo`, and reads
      `degraded` at 128 MiB or more. The figures go in
      `details['gpu_residency']`. A lost GPU context keeps its own
      reason. No main PID, an unreadable `/proc` or no client on the
      card leaves the status alone.
- [x] **Driven live before the restart**: `alfred-inference` degraded,
      1,048,320 KiB evicted; `venture-chat` ok, resident 8,448 KiB
      above total, so clamped to 0; `venture-embed` ok, no client on
      the card.
- [x] **Rejected `amd-evicted-vram`**: it read 0 KiB beside the 1.0 GiB
      shortfall.
- [x] **Daemon restarted 22:03:29.**
- [x] **The suite was red at HEAD, and the push needed it green.**
      Session 383 took out the empty `## Scheduled action` heading,
      as the estate's handoff rule asks when nothing is gated. Three
      tests in `tests/test_handoff_shape.py` assumed it always stood.
      They now skip when it is absent. Rejected: putting the heading
      back empty, which the estate refuses ("absent beats fake").
- [x] **Read back from the daemon.** `alfred-inference` was restarted
      at 22:05:33, not by this session, so the first stored row
      (22:08:29, service `llama-server`) reads `ok`, 2,349,364 KiB of
      2,349,364 resident. No stored row carries `degraded` yet; that
      arm was proved by the live drive above.

## Session 383: the game detector's first evenings, and the disk (2026-10-18)

Session 370's scheduled check, read after four evenings of play. No
code.

- [x] **One span per launch.** 24 spans since 2026-10-15 (21 Deadlock,
      3 Slay the Spire 2), each keyed on the Steam AppId, none open.
      Three are one-poll sightings with no duration: a Deadlock launch
      replaced five minutes later (2026-10-16 10:28), one at
      2026-10-18 16:22, and a Slay the Spire 2 seen at the same poll a
      Deadlock span opened (2026-10-18 17:59).
- [x] **Focused stretches while the game was in front.** 163
      `game_focus` rows, all `focused`; 22 of the 24 spans have at
      least one. The gaps between stretches are the game being behind
      another window. No `unknown` row exists, so the KWin probe
      answered on every poll.
- [x] **`agent_runs.details->>'focus'` reads `known`** on all 1,483
      `game_detector` runs that fell inside a span. It is `null` only
      on runs with no game open (3,426), where there is nothing to ask.
- [x] **`/` under 90 %.** The owner's uninstalls took it from 95 % to
      79 % (337 GB free) at 21:56, and the critical disk alert opened
      2026-10-14 resolved itself at 21:56:56. No warning opened after it.

---

## Session 381: estate.snags reads an ASCII priority digit (2026-10-17)

Estate message `67138a9d-3adf-45a5-a409-f4f844b0b0d9` (estate-manager:
`estate.snags` now reads `[P0]`-`[P9]` with `[0-9]`, not `\d`). No
code.

- [x] **Our `PRIORITY_RE` keeps `\d`.** It sets `Entry.priority` in
      `sysadmin/snag_claims.py`, and nothing reads that field: no
      reader in `sysadmin/`, `sysadmin_tray/` or `scripts/`, and the
      only test use builds an `Entry` by hand. No database column takes
      it either, so the estate's failure (a CHECK refusing a full-width
      `[P３]` and failing their nightly scan) cannot happen here.
  - Both patterns find the same 177 priorities in our snag list, all
    ASCII.
  - Rejected: switching to `[0-9]` to match the estate. That changes a
    field with no reader, so nothing would change. If someone ever
    adds a reader, the estate's pattern is the one to copy.
  - Our `read_snags` call counts entries and open entries, and the
    estate says this change does not move either count.
- [x] **Closed `67138a9d-3adf-45a5-a409-f4f844b0b0d9`** with that note.
- [x] **Close notes on two messages we sent, logged.**
  - `4f851ae8-01c9-4656-bffa-3bc1547ab10e` (to Alfred: will it keep
    the game spans it reads?): Alfred confirmed the endpoint answers,
    with 12 spans at 22:50 on 2026-10-16. Its Part 6 is unblocked. It
    noted that focus stretches also carry `state` and `last_seen_at`.
    Nothing is owed.
  - `89d1c61c-2e1b-4993-84a2-5592acbe8ef6` (to estate-manager: on
    2026-10-16 something wiped this session's unstaged edits twice):
    no session ran git or pre-commit in this tree in that window. The
    estate thinks it was the owner's push from project-manager's
    Review tab. Their reasoning: pre-commit stashed the unstaged
    edits, the session reapplied them, the restore then failed and
    fell back to `git checkout -- .`, which was the second wipe. That
    is their reading, unconfirmed; nothing is owed here.

---

## Session 380: ADR-0016 §4 from Alfred's answer (2026-10-16)

Session 379's next action. One ADR amendment and one estate close; no
code.

- [x] **§4 now says the 30 days are the only raw record.** Alfred
      keeps one `Downtime: <game>` entry per run with no expiry and
      stores no spans; it never rebuilds a day older than our window.
  - Chosen: amend §4's retention bullet in place. It named the
    condition it waited on ("until Alfred confirms it"), so an
    amendment section would have left §4 saying "unconfirmed".
  - Retention stays 30 days. Keeping raw spans longer is a new ruling
    for the owner; nothing asks for it.
- [x] **Closed `36903d39-5793-47c9-a8df-eb71fd591cee`.** The close note
      tells Alfred the endpoint has been live since 2026-10-15
      (checked: 200, 12 spans, Deadlock and Slay the Spire 2), since its
      message said Part 6 still waits on it. Our `4f851ae8` stays open
      until Alfred closes it; that is theirs.

---

## Session 379: venture-embed declares holds_vram (2026-10-16)

Estate message `d2b70567-0cc4-42ba-916c-546f0540d94d`: estate-manager
measured that `venture-embed` puts a compute buffer on the card despite
`-ngl 0`. Code in `125bbc9`; ADR-0007 §2.4.

- [x] **Re-measured, and the estate's figures hold.** From
      `journalctl --user -u venture-embed.service`, the first
      `compute buffer size` after each `main: loading model`: 12 boot
      starts on CPU (564 MiB), 10 later starts on Vulkan0 (504 MiB),
      2026-09-03 to now. The live process (10:09:22 BST) is on Vulkan0.
- [x] **Every reset on record hit a CPU-only process.** The 14 resets
      in the kernel journal (2026-09-03 → 09-30) all fell after a boot
      start. So ADR-0007's "267 of 823 served while flagged" measured
      processes no reset could touch. No reset has landed while the
      unit held the card; its abort is inferred, not measured.
- [x] **`holds_vram: true` on `venture-embed`** in `services.yaml`.
      Reloaded live at 17:36; the 17:37:25 check recorded
      `gpu_context.evaluated: true, context_lost: false`.
  - Chosen: declare it. Leaving it absent reads `ok` after a reset in
    the state the unit is in after any restart.
  - Rejected: deciding per start from the unit's `compute buffer` log
    line. Exact, but a new reader for a case never seen. Reopen if a
    boot start's false `degraded` is ever seen.
  - Cost: after a boot start and a later reset, it reads `degraded`
    while it could still serve, until its next restart. Filed as
    `SNAG-GPU-008`.
- [x] **Prose corrected** where it said `venture-embed` holds no VRAM:
      `services.yaml` (three comments), `gpu_context.py` rule 1,
      `ServiceEntry.holds_vram`'s comment, `tests/test_gpu_context.py`
      (the shipped-file pin now names three), ADR-0007 §2.4, CLAUDE.md.
      The rule (a declaration, not a role) stands; its evidence changed.
- [x] The start-order race (no `wait-for-dgpu` gate on the unit) is
      venture-assistant's; the estate filed it there as `d07f4176`.
- [x] **Amend ADR-0016 §4 from Alfred's answer**, estate message
      `36903d39-5793-47c9-a8df-eb71fd591cee` (Alfred, 2026-10-16, in
      reply to our `4f851ae8`). Alfred keeps one "Downtime: <game>"
      entry per run in its own table, with no expiry, and does not
      store the raw spans, so our 30 days are the only raw record.
      Record that in §4, then close the message.
      *(Done by Session 380, 2026-10-16: §4 amended in place, message
      closed.)*

---

## Session 378: the estate should poll for games (2026-10-15)

Session 377's next action, from Session 369's open item. Roadmap,
handoff and one estate message; no code, ADR-0016 unchanged.

- [x] **Recommended: the estate polls `GET /api/games/spans`.** No
      `estate/…` event. The decision is estate-manager's and the
      owner's, because rung 2 is theirs to build. Sent to them as estate
      message `2d24843e-de87-481e-81a4-6a3ee72d675d`, which also tells
      them the "nothing detects a game" blocker in their `ideas.md` is
      gone.
- [x] **Why polling.**
  - **Latency is the detector's, either way.** A game is seen at most
    60 s after launch whatever carries the news. Polling from the
    arbiter's 5 s tick adds seconds. A faster eviction needs a shorter
    detector interval, not MQTT.
  - **A poll is a level reading; an event is an edge.** The estate's
    ADR-0007 Decision 3 re-derives reality every tick. An event is lost
    across an estate restart or a broker outage. Making it safe needs a
    retained topic plus a last will, so a dead daemon does not leave
    "game running" standing.
  - **MQTT's cost is the estate's.** `sysadmin-publisher` can already
    publish on `estate/#` (estate `mqtt/dynsec.yaml`), but the `:8400`
    service has no subscriber. It would need a dynsec client, a
    credential and a reconnecting loop. It already reads `:8500` over
    HTTP (`scan.yaml`, `audit.yaml`).
- [x] **Checked live**: a five-minute window at 17:34 BST answered
      200 in 5 ms, with Deadlock open (`ended_at: null`) since 14:52
      UTC. The reader's test is `ended_at` null and `last_seen_at`
      within about two `poll_seconds` of now; both are served.
- Chosen: poll. Rejected: a game-start event, for the three reasons
  above. The estate's ADR-0001 called MQTT "the obvious carrier"; that
  predates both the detector and the arbiter's tick loop.
- **Reopen when** something needs the push itself (a phone buzz on game
  start). Then publish a retained state topic with a last will, not a
  bare event.
- If the estate polls, it becomes the route's second measured reader
  after Alfred, so a change to the route's shape files at both first.
- [x] **Answered** (2026-10-15, closed by estate-manager): polling is
      recorded as the route in their `ideas.md` gaming-ladder entry, and
      the no-detector blocker is struck. Rung 2 is not built, so they
      are not yet a reader of `/api/games/spans`.

---

## Session 377: the memory index under 140 lines (2026-10-15)

Session 376's next action. The memory directory is outside the
repository, so only the roadmap and handoff are committed.

- [x] **`MEMORY.md` from 175 lines to 123, 21,717 bytes to 19,064.**
      Every link resolves; the old file and the new list the same
      memories bar three.
- [x] **Three lines dropped under the index's own rule** (a memory
      four or more others link to is surfaced by them):
      `estate-messages-the-receiver-closes`,
      `snag-parser-lives-in-estate-service`,
      `exit-status-cannot-see-polkit`. Each is linked from at least
      four memories that stay indexed.
- [x] **34 memories folded into 16 family lines**, each member keeping
      its own link and a short cue, placed at its newest member.
      Rejected: raising the excused threshold to three links, which
      would hide 14 cues with nothing checking they still surface; and
      merging memory files into hubs, which rewrites 30-odd bodies.
- [x] **The header states the line budget** beside the byte budget,
      since the line limit is the one that bit.

## Session 376: no PostgreSQL service for CI, yet (2026-10-15)

Session 375's next action, from Session 368's open item. Roadmap and
handoff only; `ci.yml` unchanged.

- [x] **Recommended: leave `ci.yml` without a PostgreSQL service.**
      Both tests already run on every push, at the `pre-push` stage
      that runs the full suite on the box since 2026-10-14. CI would
      add a second run of the same tests, at a cost.
- [x] **Rehearsed, not reasoned.** The 14 non-`box` test files that
      skip without a database were run against an empty PostgreSQL 18
      on `localhost:5432` (user `gaddi`, database `projects`) inside a
      network namespace. Today, all 14 skip in CI, not just the two.
  - **Service alone: 36 red** (14 failed, 22 errors). Every guard
    sees a reachable database and finds no `sysadmin` schema.
  - **Service plus `alembic upgrade head` first: 2 failed, 154
    passed, 18 skipped.** Both failures assert the live table already
    holds rows (`test_logs_routes.py`
    `test_the_table_holds_rows_to_be_declared`,
    `test_arbitrated_stops_live.py`
    `test_the_deployed_path_has_annotated_at_least_one_row`), so they
    would need the `box` mark.
  - `test_schema_build.py` passes either way. `test_schema_drift.py`
    passes only after the upgrade, and then it diffs a database just
    built from empty, which `test_schema_build.py` already does. The
    drift guard's own job is the box's long-migrated schema, which CI
    cannot have.
- Chosen: no service. Rejected: service plus upgrade plus two `box`
  marks, because its only coverage the pre-push stage lacks is a
  fresh cluster, and the build test already starts from an empty
  database each push.
- **Reopen when** a push can come from anywhere other than this box
  (a second machine or committer), because then nothing guarantees
  the pre-push stage ran. The rehearsal's two-failure list is the
  starting point.

---

## Session 374: the 05:41 power-off was the dark-screen wake again (2026-10-15)

Session 373's next action. Read the journal of boot `1f080b26` (ended
2026-10-14 05:41:15). Roadmap and handoff only; no code changed, no
restart owed.

- [x] **The box had not hung.** Services, the tray's 30 s polls,
      Postgres and the estate API logged normally up to 05:41:15.207,
      27 s after the press. No amdgpu fault in the whole boot.
- [x] **The press was handed to KDE and did nothing visible.** logind
      logged "Power key pressed short" at 05:40:48.6 and took no action,
      because PowerDevil holds the `handle-power-key` block inhibitor.
      Nothing from KDE followed. The journal then stops with no shutdown
      sequence, and the next boot recovered ext4's journal and found
      the ESP's dirty bit: the key was held until the power went.
- [x] **The cause is Session 349's failure, on 7.2.9.** Steam quit at
      21:27:23 on 2026-10-13, the monitors went off at 21:51, and the
      card then slept all night, waking only about hourly (`:37:48` or
      `:42:48`). At 05:19:10, off that pattern and so most likely the
      owner's input, it resumed cleanly with a `drm` change of
      `prop_connector: (null)`. No `card1-DP-2` event followed in the
      21 minutes before the press. Every earlier morning in this boot
      that worked had one within seconds (10-10 10:42, 10-12 09:01,
      10-13 06:43).
- [x] **7.2.9 lets the card sleep; 7.2.7 did not.** Boot `797b83cd`
      (7.2.7, 2026-09-30 to 10-07) logged 0 card resumes. Boot
      `1f080b26` (7.2.9) logged 1,797, the first at 2026-10-08 23:00.
      So Session 349's "7.2 keeps the card awake", which the owner's
      2026-10-08 ruling rests on, held for 7.2.7 and stopped on the
      upgrade. The current boot reads `control=auto` with 0 resumes,
      because Steam is running.
- [x] **Pin the card awake** *(For: owner, ~5 min)*. The 2026-10-08
      ruling already says a sleeping card is not wanted. Two commands,
      run once:
      `echo 'ACTION=="add", SUBSYSTEM=="pci", KERNEL=="0000:03:00.0", ATTR{power/control}="on"' | sudo tee /etc/udev/rules.d/80-dgpu-awake.rules`
      and `echo on | sudo tee /sys/bus/pci/devices/0000:03:00.0/power/control`.
      Check: `cat /sys/bus/pci/devices/0000:03:00.0/power/control`
      reads `on`, and again after the next boot. **Chosen:** a udev
      rule. Rejected: `amdgpu.runpm=0` on the kernel line, which needs
      a boot-entry edit and a reboot, while the rule takes effect at
      once and does not depend on which kernel entry boots.
      **Done 2026-10-15 (Session 375)** through `pkexec`, because
      `sudo` wants a terminal password the session cannot give. The
      rule as written matches `ACTION=="add|bind"`, not `add` alone:
      `add` fires when the card is enumerated, before amdgpu binds,
      and the driver re-enables runtime PM while it loads, so an
      add-only write would likely be undone each boot. Not measured;
      the after-boot check settles it. `udevadm verify` passes, and
      `power/control` reads `on` and `runtime_status` `active`.
- [x] **After the next boot, `power/control` still reads `on`.** If
      it reads `auto`, the rule lost to the driver: try matching
      `DRIVER=="amdgpu"` on the bind event, else fall back to
      `amdgpu.runpm=0`.
      **Held 2026-10-18 (Session 382):** boot `b6bb4935`, the first
      since the rule, reads `on` and `runtime_status` `active`.
- [x] **Compact the memory index under 140 lines.** A hook flagged
      `MEMORY.md` at 175 of its 200-line read limit on 2026-10-15.
      Done by Session 377: 123 lines.

---

## Session 372: idx_alerts_open_by_agent dropped (2026-10-15)

Session 371's next action, Session 359's open task. Migration 021,
applied live the same day; no restart owed.

- [x] **Measured before the drop**: 100,000 open `log_aggregator` rows
      and the index dropped in one rolled-back transaction; `sysadmin`'s
      open-row read took `uq_alerts_open_agent_title`, 4 buffers,
      0.013 ms.
- [x] **Migration 021** drops it; `downgrade` recreates it as 017 did.
      The pointer is migration 017's docstring. Not filed at the
      estate: rule 5 covers schemas and tables holding data.
- [x] **`test_an_open_index_leads_on_agent`**, falsified by reordering
      the unique index's columns.

---

## Session 371: ADR-0016's second half (2026-10-15)

Session 370's next action. Code: `sysadmin/games/focus.py` (the KWin
probe), `sysadmin/games/router.py` (`GET /api/games/spans`), three
models in `contracts.py`, the agent's default probe, the router in
`main.py`; `tests/test_games_api.py`, more in `tests/test_games.py` and
`tests/test_game_spans_db.py`; the registry row in `CLAUDE.md`.

- [x] **The KWin focus probe.** Loads a two-line script, runs it,
      unloads it, reads its line from the user journal by a per-call
      token. A name left loaded by a killed probe is unloaded and loaded
      again. Driven live under the daemon's stripped environment.
- [x] **Found: the daemon is a system unit** with no session bus in its
      environment, which ADR-0016 §3 assumed it had. The probe sets
      `XDG_RUNTIME_DIR` with `build_env`, as `systemctl --user` does.
- [x] **`GET /api/games/spans`**, `response_model=GameSpansResponse`,
      with its registry row. Overlap over `[start, end)` tested against
      the scratch PostgreSQL; a naive timestamp is a 422.
- [x] **ADR-0016 §8** records the five changes from this build.
- Falsified: deleting the leftover-load branch reds its test; matching
  on `started_at >= start` instead of `ended_at >= start` reds the
  overlap test.

---

## Session 370: ADR-0016's first half (2026-10-15)

Session 369's next action. Code: migration 020, `sysadmin/games/`
(`detect.py`, `agent.py`, `models.py`), wiring in config, jobs, main,
self-monitor, retention and metadata; `tests/test_games.py` and
`tests/test_game_spans_db.py`.

- [x] **Migration 020**: `game_spans`, `game_focus`, 30-day retention
      on `last_seen_at` (focus rows go by `ON DELETE CASCADE`), and
      `game_detector` added to the alerts agent whitelist. Applied live.
- [x] **The detector**: a Steam launch by the adjacent argv pair
      `SteamLaunch` `AppId=<n>`, keyed on the AppId; the owner's
      `games:` list under `agents.game_detector`, never counted twice
      inside a Steam launch; names from each library's manifest, else
      `steam:<n>`.
- [x] **The spans**: end at the last sighting; a gap over 3 polls breaks
      a span; startup closes every open span. Falsified: setting
      `ended_at` to the noticing poll, or dropping the gap rule, reds
      three tests.
- [x] **Found by the scratch-database test**: without an ORM
      relationship the focus row was inserted before its span. Fixed by
      a relationship on `GameFocus`.
- [x] **ADR-0016 §7** records the two departures (AppId keying, the
      `state` column) and the gap rule.
- Chosen: one code commit carrying `tasks.md`, which the commit hook
  demands for 5+ code files. Rejected: four 4-file code commits for one
  concern.

---

## Session 369: the game-spans ADR (2026-10-14)

Session 368's next action. Docs only: `docs/adr/0016-game-spans-are-raw-and-alfred-reads-them.md`.

- [x] **ADR-0016 drafted with the owner.** Four rulings: detect by
      Steam `SteamLaunch AppId=<n>` plus an owner-kept `games:` list in
      `config.yaml`; focus by a one-shot KWin script, run only on polls
      that found a game; 30 days kept; spans served raw, Alfred merges.
- [x] **Focus measured, not assumed.** KWin 6.7.5 has no D-Bus call
      for the active window. A loaded, run and unloaded KWin script
      printed the active window's PID and class to the user journal.
- [x] **Replied to Alfred** (message
      `4f851ae8-01c9-4656-bffa-3bc1547ab10e`, in reply to `4dc2b8bc`)
      with the shape. It asks whether Alfred keeps the spans it reads,
      which the owner left for Alfred to answer. `4dc2b8bc` stays open
      until the endpoint exists.
- [x] **Build ADR-0016, first half** (Session 370, 2026-10-15):
      migration 020, `sysadmin/games/`, the agent's six places, 26
      tests. Applied live; daemon restarted 2026-10-15 08:52:12.
- [x] **Build ADR-0016, second half** (Session 371, 2026-10-15):
      `GET /api/games/spans`, its `contracts.py` model, the registry
      row and the KWin focus probe. Then close `4dc2b8bc`.
- [x] **A game-start event for the estate's gaming ladder** (rung 2:
      evict models when a game starts). Recorded as a second concern,
      not worked: whether the detector publishes under `estate/…` or the
      estate polls the route is open (ADR-0016 §6).
      Recommended by Session 378: the estate polls, so nothing is built
      here (estate message `2d24843e-de87-481e-81a4-6a3ee72d675d`).

---

## Session 368: the §2.7 test exists (2026-10-14)

Session 367's next action. One new test file.

- [x] **`tests/test_schema_build.py`**: an empty scratch database is
      built by `alembic upgrade head` through `alembic/env.py`
      (`get_config` patched to its URL), read by `schema_status`, diffed
      against `Base.metadata`, and dropped `WITH (FORCE)`. Two premises:
      it started with no revision, and the comparison reaches every
      mapped table. 4 tests, 0.3 s.
- [x] **Falsified at migration 019**, file restored after each: a read
      of a table no migration created errors all 4 tests; an upgrade
      that skips its index fails the drift test while the head test
      still passes, which is why both are asserted. 0 scratch databases
      left behind either time.
- Chosen: an Alembic `Config` with no ini file, because `env.py` then
  skips `fileConfig`, which would disable every logger already created
  in the pytest run. Rejected: running Alembic in a subprocess, which
  would make the `get_config` patch impossible.
- [x] **Decide whether `ci.yml` gets a PostgreSQL service**, so this
      test and `test_schema_drift.py` run in CI instead of skipping.
      Recorded, not worked: a choice about CI, not about this test.
      Recommended no by Session 376, with the rehearsal behind it.

---

## Session 364: Steam filled /, not the backups (2026-10-14)

Session 363's next action. Docs only: STATUS.md's ops block.

- [x] **pgBackRest's lead ruled out.** The 2026-10-11 02:05 run took the
      second full and expired the March chain (`20260307-141905F` and
      its 33 incrementals), and `/` fell from 1,490 to 1,374 GB that
      morning: 116 GB, as the estate's `1ed64da3` expected. The 0 ms
      expires since have nothing to remove. Nothing to file.
- [x] **What filled `/`, read from `resource_snapshots`.** Two steps:
      +142 GB on 2026-09-22 between 17:00 and 19:00 BST, which is Path
      of Exile 2's install (its directory was born 17:53); and +21.5 GB
      today between 06:07 and 06:17 BST, which is Steam updating Last
      Epoch (manifest `LastUpdated` 06:14). The alert opened at 06:12:46
      on that step. Steam's library is 891 GB of the 1.4 TB used.
- [x] **Ops block refreshed**: 4 open rows named, and the daemon start
      moved to 2026-10-14 05:42:46. That start was a boot: the power key
      was pressed at 05:40:48 and the previous boot's journal ends at
      05:41:15 with no shutdown sequence. `check-ops-claims.sh` reads
      12 of 12 `ok`.
- [x] **Why the box was powered off uncleanly at 05:40:48** on
      2026-10-14. *(Answered by Session 374: it had not hung. The
      screens had not come back after the card woke at 05:19:10.)*
      A second concern, not worked: the journal shows the
      key press and then nothing, so whether the box had hung first is
      unread. Start at `journalctl -b -1 --since 05:30`.
- Left for the owner: the alert stays open until `/` is under 90 %,
  and only uninstalling games gets it there. Not tried: reading each
  game's last-played date, because Steam's `localconfig.vdf` nests its
  app blocks and a flat regex found none.

---

## Session 363: clydeautomation.co.uk is watched (2026-10-14)

Session 362's next action. One declaration in `services.yaml`.

- [x] **`clyde-automation-site` declared** as `kind: http` on
      `https://clydeautomation.co.uk/`, no unit, the `internet` entry's
      shape. Reloaded live (`services_added` named it, 47 services); the
      first poll at 16:57:46 UTC read `ok` in 170 ms. Estate message
      `6db6bf4c` closed with that note.
- Known and accepted: when this box loses its connection the site reads
  down beside `internet`, two alert rows for one fault. Nothing here
  suppresses one check on another's failure; the entry's comment says
  `internet` is the one that names the cause.

---

## Session 362: the thirteen open estate messages triaged (2026-10-14)

Session 361's next action. Docs only. Eight messages were already acted
on or asked nothing and are closed. Three asked nothing but leave a
decision of ours: each is recorded here or in the snag list and closed.
Two are requests whose senders want a close note when the work is done,
so they stay open until then.

- [x] **Closed, already acted on or nothing asked**: `6aa1fbc7`
      (`healthy` and `ok` are one status), `0db3617a` (handoff bound
      done by Session 350, the sports analyser entries by Session 351's
      task, Alfred's `bind:lan` row is Alfred's; §2.7 is the item
      below), `8e1e23bb` and `8c5d026c` (both go-to-market timers
      declared, reading `ok`), `5faf8e47` (`venture-model-probe`
      declared, reading `skipped`), `9c40b495` (the `owners` check is not
      in `JUDGED_AUDIT_CHECKS`), `1ed64da3` (pgbackrest installed: the
      unit carries the estate's Description and ExecStart, the timer
      entry reads `ok`), `99f11c1f` (`_FOR_MARKER` already matches the
      timed marker).
- [x] **Watch `https://clydeautomation.co.uk/` with a `kind: http`
      entry** (estate message `6db6bf4c`, closed by Session 363). clyde-automation-site's
      suggested entry follows the `internet` precedent: project and name
      `clyde-automation-site`, role `frontend`, the https root, since
      http:// and www. answer 301. About 288 requests a day at no cost to
      the owner. Add it, reload, and close the message saying it was
      added.
- [x] **A read-only endpoint for the spans a game was running, for a
      date range** (estate message `4dc2b8bc` from Alfred, closed by Session 371; the
      owner's ruling of 2026-10-11 routed it here). A feature that wants
      its own session and an ADR: nothing here records processes today.
      Detection by full `/proc/<pid>/cmdline` (`SteamLaunch AppId=<n>`)
      or an owner-kept executable list, Discord never; focus via KWin
      if it can be had, else say presence only; 7 days of history; say
      whether spans arrive merged or raw. estate-manager's gaming
      ladder rung 2 waits on the same detector. Close the message once
      the endpoint exists.
      *(2026-10-14: decided in ADR-0016 by Session 369; the build is
      that session's two open items.)*
      *(2026-10-15: built by Sessions 370 and 371 and live;
      `4dc2b8bc` closed with the served shape.)*
- [x] **Decide whether to judge `publish_errors`** on
      `GET :8400/api/estate/messages-invariants` (estate message
      `653e9ae9`, closed). Decided by Session 365: not judged, and not
      added to `SURFACE_PATHS`. Why, with the reopen trigger, is the
      last paragraph of `docs/design/estate.md`: 0 of 750 messages ever
      failed, a failure costs a phone buzz and not a message, a broker
      outage is already the `mosquitto` entry's, and a counter that never
      falls cannot close a row.
- [x] **Amend `SNAG-AGENT-005`'s host-fault paragraphs** (estate
      message `c86f83f9`, closed). Done by Session 366: a dated
      amendment under `SNAG-AGENT-005`, which the message named
      correctly (this line used to say `SNAG-ESTATE-001`). It also found
      the Wi-Fi half now bound to `mt7925e` and the adapter on USB port
      `8-11`. An estate session installed the
      MT7927 Bluetooth firmware into `/usr/lib/firmware/updates/` on
      2026-10-10 and parked the `0489:e13a` udev rule as `.disabled`, so
      the paragraphs saying the blob is unpublished and the device is
      de-authorised no longer describe the box. Re-measure first: `ls /usr/lib/firmware/updates/mediatek/mt7927/`
      and `journalctl -k -b | grep -E 'hci0|Failed to load firmware'`,
      then add a dated amendment rather than rewriting the history.
- [x] **Decide whether contract §2.7's empty-database test applies
      here** (estate message `0db3617a`, closed). monitorable-project.md
      §2.7 now says a service with a database carries one test that
      builds an empty database to head on real PostgreSQL by the startup
      path. This repository owns the `sysadmin` schema and has no such
      test (`tests/test_schema_guard.py` reads the head, it builds
      nothing). The estate named only itself as backfill and nothing
      checks it, so this is a choice, not a breach.
      **Decided by Session 367: it applies, to the `sysadmin` schema.**
      §2.7 names sysadmin_assistant among the services that adopt it in
      their own sequence; the shared `projects` database being
      grandfathered is a different rule (where a schema lives, not who
      builds it), so it is no exemption. The scope is our schema, never
      the whole `projects` database, whose other schemas are not ours.
      *The one-owner half is met*, measured: the Alembic chain is the
      only mechanism (no `create_all` or `CREATE TABLE` anywhere in
      `sysadmin/`, `sysadmin_tray/`, `scripts/` or `tests/`). *The test
      half is owed*, and the chain already passes it: a scratch database
      built by `alembic upgrade head` through `alembic/env.py` reached
      `019` (the packaged head) in 0.1 s with 13 tables, autogenerate
      against `Base.metadata` read 0 differences, and the empty-metadata
      witness read 13 `remove_table` and 13 `remove_index`, identical to
      the live `projects` database. Scratch database dropped after.
      "The startup path" is read as: the service never migrates at
      startup, it refuses unless at head (`verify_schema_revision`), so
      the build is the operator's `alembic upgrade head` and the
      startup's half is that check. Rejected: *not applicable because the
      database is shared* (above); *`test_schema_drift.py` already covers
      it* (it diffs the live schema, so it cannot see a chain that fails
      from empty, which is the estate's `gpu_leases` defect exactly).
- [x] **Write the §2.7 test** (done by Session 368,
      `tests/test_schema_build.py`): create a scratch database, run `alembic
      upgrade head` through `alembic/env.py` with
      `sysadmin.core.config.get_config` patched to the scratch URL (env.py
      reads no other source), then assert `packaged_head()`, 0 drift
      against `Base.metadata` with the empty-metadata witness, and drop
      the database. Skips without PostgreSQL as `test_schema_drift.py`
      does, so CI (no PostgreSQL service) will not run it; adding one to
      `ci.yml` is a separate choice. The probe Session 367 drove is this
      test's body.
- [x] **`Critical disk usage on /` is open and STATUS.md's ops block is
      stale** (done by Session 364: Steam, not pgBackRest; block
      refreshed). Found by Session 362's postflight and not worked, as a
      second concern. `/` read 91 % (146 GB free) on 2026-10-14, the
      alert opened 05:12 UTC, and the block still says 3 open rows and a
      daemon start of 2026-10-10 16:52 (measured 4 and 2026-10-14 05:42).
      One lead, unchecked: pgbackrest's 02:03 run today logged `expire`
      in 0 ms, though the estate's `1ed64da3` expected the March chain
      (about 120 GB) to go a week after the 2026-10-03 install. If it
      did not, that is the estate's to know, by filing. Find what filled
      the disk, then refresh the block.
- [x] **`SNAG-DOCS-033` opened** for portfolio's `a56e0bc4` (closed):
      "unread for eight days" is said of the alert, which was open one
      day.

---

## Session 361: the suite runs at push, once installed (2026-10-14)

Session 360's next action. Config in `1848546`.

- [x] **`.pre-commit-config.yaml`**: pytest, ruff check and mypy at
      `pre-push`, each `verbose: true`, run from `.venv/bin`. Measured
      149.6 s, all passed, pytest 149.32 s of it.
- [x] **CLAUDE.md states the time** under "Step 4: Test".
- [x] **The owner installed the stage** (2026-10-14 13:11); the
      installed hook, driven with a simulated push, ran all three green.
      Estate message `732a62cb` closed.

---

## Session 360: venture-manager's two services.yaml asks are declared (2026-10-13)

Session 359's next action. Config in `e765164`; reloaded live, no
restart owed. Suite 4,612 passed, 2 skipped.

- [x] **`expect: { path: status, equals: healthy }` on `venture-manager`**
      (estate message `bc8d87c1`). First poll after the reload read `ok`;
      the loaded entry, driven at `{"status": "degraded"}`, reads `unmet`.
- [x] **`venture-manager-traffic-timer` declared** (estate message
      `33503d0e`), venture-manager's proposed entry. First poll read
      `ok`, last run `success`.
- [x] **Both messages closed.**
- [x] **Estate Rule 7's backfill** (estate message `732a62cb`), named
      by Session 360 and done by Session 361: declare the suite at the pre-push
      stage of a new `.pre-commit-config.yaml` with `verbose: true`,
      state the stage's measured time in CLAUDE.md, and ask the owner to
      run the install line the message gives.

---

## Session 359: one open alert per (agent, title), held by the schema (2026-10-13)

Session 358's next action, `SNAG-DB-007`. Code in `b7568bf` (a test
stand-in) and `861f742` (migration 019, the model, the tests); applied
to the live database the same day, no restart owed.

- [x] **The identity**: `(agent, title)`, the pair every insert site
      deduplicates on. `details['source']` narrows one resolve and no
      raise; `title` alone would refuse a raise the code allows.
- [x] **Migration 019**: the partial unique index and the two
      flag/timestamp CHECKs, falsified red against the old schema and
      green after, in `tests/test_open_alert_constraints_live.py`.
- [x] **Drop `idx_alerts_open_by_agent`**, found by Session 359 and not
      worked. Migration 019's index leads on `agent` under the same
      predicate, and the planner already takes it for "this agent's open
      rows" (`Index Only Scan using uq_alerts_open_agent_title`). Its
      own migration, and a dropped object leaves a pointer: a note in
      migration 017's docstring is enough, since the index is ours alone.

---

## Session 358: Alfred's Telegram health is watched from the day the bot exists (2026-10-11)

Estate message `d01b0798`, at the owner's request. Test in `ba81bb2`,
the entry in `c056ee9`; reloaded live, no restart owed.

- [x] **The decision**: watch Alfred's new `telegram` health field on
      its own `alfred-telegram` entry, `expect: { path: telegram,
      equals: ok }`, the shape of `alfred-bus` — but not before the
      bot exists, because it reads `disabled` until then.
- [x] **The trigger**: `tests/test_alfred_telegram_wiring.py` skips
      while `~/.config/alfred/telegram.env` is absent and fails from
      the day it exists until the entry is declared. Its gate is
      driven against a temporary path, so it runs in CI too.
- [x] **Declared the same evening** (`c056ee9`). The owner installed the
      token file at 20:58 BST, the test went red, and `alfred-telegram` was
      added beside `alfred-bus` and reloaded in without a restart. First
      poll at 21:17:34 BST read `ok`.

---

## Session 357: a critical service draws a red dot (2026-10-11)

Session 356's next action: `SNAG-TRAY-012`. Code in `902176a` and
`8fb5564`. Nothing is deployed until the tray restarts.

- [x] **One map**: `STATUS_COLOURS` in `sysadmin_tray/styles.py` holds
      exactly the seven `chk_health_status` values, and `status_colour()`
      is the one grey fallback. The overview row, the services-tab card
      and the projects-tab card all read it. The private map in
      `widgets/service_grid.py` is gone.
- [x] **The check**: `tests/test_tray/test_status_colours.py` pins the
      keys to the constraint's `sqltext` in both directions and drives
      all three sites through every value. Falsified: 13 of its 25 tests
      turn red against the pre-fix map.
- [x] **Two code commits, not one.** The pre-commit hook blocks five or
      more code files without docs, and code and prose go in separate
      commits, so the change split at a green point: map and tests
      first, then the two tabs' switch to the helper.

---

## Session 356: a foreign Origin is refused on every mutating route (2026-10-10)

Session 355's next action: the half of `SNAG-API-005` that needs no
secret. Code in `381cfdb`. The owner restarted the daemon at 16:52:34.

- [x] **`require_auth` refuses a foreign `Origin` with 403**, before the
      token check and with or without a token. The allowed list is the
      one `CORSMiddleware` holds, kept on `app.state.cors_origins`.
- [x] **A test per route**: `TestCrossSiteRefused` refuses all 13, and
      `TestRouteCensus` keeps that list equal to the routes that carry
      `require_auth` on `create_app()`. Falsified: 16 red with the check
      disabled.
- [x] **Probed live** after the restart: 403 for a foreign origin and
      for `Origin: null`, 200 for a read with a foreign origin.
- [x] **Recorded, not worked: `SNAG-TEST-017`.** Postflight flagged
      `test_arbitrated_stops_live.py:205`, an idle-queue-only assert with
      no `may-not-evaluate` declaration, while lease 161 was held.

---

## Session 355: the October design review's five defects are recorded (2026-10-10)

Session 354's next action: estate message `dca21976`, in which
estate-manager passed on five defects that the owner's October design
review read in this tree. Roadmap and handoff only; no code changed, no
restart owed. Each claim was re-read at its file and line, and measured
where the box could answer.

- [x] **R4, the empty API token: `SNAG-API-005` (P2).** Confirmed at
      `config.yaml:21` and `core/auth.py:32`. All 13 mutating routes
      are open when the token is empty, and 9 of them take no body, so a
      browser can send them cross-site without a preflight. The old task
      "Set a real `api.auth_token` in the local config.yaml" cannot be
      done as written, because that file is public.
- [x] **R5, the tray palette: `SNAG-TRAY-012` (P2).** Confirmed: two
      maps (`sysadmin_tray/styles.py:50-59`,
      `widgets/service_grid.py:21-26`) and three readers, none mapping
      `critical`, `warning` or `skipped`. 311 `critical` rows in the last
      7 days showed as grey dots.
- [x] **R35, duplicate open alerts: `SNAG-DB-007` (P3).** Confirmed in
      the schema (`core/models/alert.py:30-76`), and empty on the live
      table: 0 duplicate open `(agent, title)` pairs and 0 flags that
      disagree with their timestamps.
- [x] **R36, a unit that never applies migrations: no entry, because
      this is the design `SNAG-DB-005` chose.** That entry, about the
      23-hour outage of 2026-08-23, rejected applying migrations at
      start-up, because it would run an unreviewed migration with nobody
      watching. It chose to block the commit instead:
      `scripts/claude-precommit.sh:95` still runs
      `check-migrations.sh`, which refuses a commit while the database is
      behind the checkout. The review itself noted it was by design.
- [x] **R43, two stale lines in `CLAUDE.md`.** Found by Session 355;
      done by Session 373 (2026-10-15), both lines removed. `CLAUDE.md:8` still holds the template placeholder
      `_Update this as your project evolves_`, and `CLAUDE.md:104` says
      "~360 tests" where Session 354's run counted 4,540. Remove the
      placeholder line, or replace it with a real phase if the owner has
      one, and drop the count (`pytest` prints it) instead of updating it.
- [x] **Not recorded: the review's two closing remarks.** The 24 direct
      `select`/`execute` calls in `sysadmin/files/router.py`, and the
      package being 48% docstrings and comments. The message lists them
      outside the five and calls neither a defect.
- [x] **README's line counts re-measured.** This block's own prose took
      the tree's Markdown total to 61,824, 15.2% beyond the README's
      "52,400", and `test_readme_claims` turned red at postflight. Now
      36,300 roadmap lines of 61,800, measured 2026-10-10.

## Session 354: this repository's two failure units are declared (2026-10-09)

Session 353's next action. `services.yaml` changed; applied by reload,
no restart.

- [x] **Why they were unmonitored.** Both units are this repository's
      (`systemd/`), and neither ever had an entry. Each is a oneshot that
      an event starts: `sysadmin-failed.service` by `sysadmin.service`'s
      `OnFailure=`, and `sysadmin-replay-failures.service` by each
      login's `graphical-session.target`. No kind polls such a unit, and
      the sweep offers no snippet for one, so nothing suggested an entry.
- [x] **Declared as `kind: static`, `monitor: false`**, each with its
      reason, the shape of the arbiter-started units. Both are
      `controllable: false`: starting the first by hand announces a
      failure of `sysadmin.service` that has not happened. The reload
      reported exactly the two added; a sweep run by hand at 13:34:16 UTC
      reads 0 unmonitored and 2 `host`.
- [x] **STATUS.md re-counted 3 → 4.** The new row is
      `Project InvestingAssistant next action idle` (opened 2026-10-08
      22:50:11), which is InvestingAssistant's to move.

## Session 353: go-to-market's reply watcher is watched (2026-10-08)

Session 352's next action. `services.yaml` changed (`f3e7ffe`); applied
by reload, no restart.

- [x] **`go-to-market-watch-replies-timer` declared**, `kind: timer`
      beside `go-to-market-draft-check-copy-timer`, as estate message
      `b00baf51` asked. The reload reported that one entry added, and
      the 21:04:11 UTC poll stored it `ok`. The sweep folds the oneshot
      service under its timer, so the service leaves the unmonitored
      findings too.
- [x] **The units roll-up resolved, not re-raised.** A sweep run by
      hand at 21:05:52 UTC found four findings, under
      `alert_threshold: 5`, so `Unmonitored systemd units: 5 findings`
      resolved. STATUS.md re-counted 4 → 3.
- [x] **Estate message `b00baf51` closed**, with a note naming the
      commit.

## Session 352: the sports analyser's stopped units are no longer polled (2026-10-08)

Session 351's next action, and the task it recorded below. `services.yaml`
changed (`069174b`); applied by reload, no restart.

- [x] **Three entries `monitor: false`, each with the ruling as its
      reason.** `sports_analyser`, `sports_analyser-frontend` and
      `sportsanalyser-pipeline-timer`. Applied with
      `POST /api/sysadmin/reload` rather than a restart, so STATUS.md's
      claimed daemon start stays true; the reload reported exactly those
      three as changed. The 21:39:11 poll stored all three `skipped`
      with the reason, and their alerts resolved at 21:39:14.
- [x] **Estate message `fd376758` closed.**

## Session 351: STATUS.md's opening block is current again (2026-10-08)

Session 350's next action. STATUS.md, roadmap and handoff only; no code
changed, no restart owed.

- [x] **Four starts recorded, not two.** The owner restarted the daemon
      by hand at 2026-10-05 20:29:16 (`sudo`, `pts/4`) and 21:33:50
      (`pts/19`); no session transcript holds either. Then the reboot
      into `linux-lts` (2026-10-07 21:42:10) and the boot after the hard
      reset (2026-10-08 08:49:11), which the block now claims.
- [x] **Seven open alerts named, not two.** The three sports analyser
      rows, Alfred's `Estate port 8100 registry breach` and the
      recurring `Unmonitored systemd units: 5 findings`, each with its
      cause in the re-count note.
- [x] **The 2026-10-08 03:00 prediction measured and replaced.** The
      2026-09-07 specimen cleared, but 53 newer shared instants keep the
      test passing. Their clearing is derived from the real
      `purge_statement` (1 of 53 left on 26 October, 0 on 27 October)
      and is the block's new `expires` marker.
- [x] **Stop polling the sports analyser's stopped units.** Found by
      Session 351 and not worked, as a second concern. An estate session
      stopped and disabled `sportsanalyser-backend.service`,
      `sportsanalyser-frontend.service` and
      `sportsanalyser-pipeline.timer` on the owner's ruling of
      2026-10-07 (estate message `fd376758`), and `services.yaml` still
      declares all three, so three `critical` alerts stay open. Set
      `monitor: false` on the three entries, with the `reason` that key
      requires citing the ruling, restart the daemon, and close the
      message.
- [x] **Trace the recurring `Unmonitored systemd units: 5 findings`.**
      Found by Session 351 and not worked. The same set has opened and
      resolved four times since 2026-09-09. Two of the five are this
      repository's own units (`sysadmin-failed.service`,
      `sysadmin-replay-failures.service`); two are the system-scope
      `deadlock-api-ingest` units, filed `host`. The fifth,
      go-to-market's `go-to-market-watch-replies.service`, was declared
      by Session 353, and the row resolved at four findings, under the
      threshold of five. The four remain findings, and one more new
      unit re-raises it.
      *Done by Session 354 (2026-10-09):* this repository's two units are
      declared. The two `deadlock-api-ingest` system units stay `host`
      findings: they are disabled, and whether to enable or remove them
      has been recorded as the owner's decision in `services.yaml` since
      Session 48 (2026-08-15).

## Session 350: the handoff is archived (2026-10-08)

Session 349's next action. Handoff and roadmap only; no code changed, no
restart owed.

- [x] **HANDOFF.md is under estate rule 2's 500-line bound.** Sessions
      343 and older (lines 188 to 14,361) moved unedited, newest first,
      to `HANDOFF-archive.md`, whose header follows the one `dotfiles`
      wrote the same day. HANDOFF.md keeps Sessions 344 to 349 and is
      221 lines. The kept top plus the archive body reconstructs the
      original byte for byte.
- [x] **Found: 10 live tests red, not caused here.**
      `tests/test_arbitrated_stops_live.py` and
      `tests/test_estate_surface_payloads.py` fail because 8400's
      `/api/queue/invariants` answers `503`, `queue not ready: database
      unavailable`; the same 10 fail with the original handoff restored.
      The estate's queue is theirs; the next sitting reruns them before
      reading a red as its own.

## Session 349: on linux-lts the card sleeps, and the screens do not come back (2026-10-08)

Session 348's scheduled action, brought forward by the owner reporting
an overnight "crash". Read
`~/.local/state/sysadmin/dgpu-pin-witness-lts-2026-10-08.jsonl` (657
minutes, 2026-10-07 21:51 to 2026-10-08 08:47) and the journal of boot
`f616db54`. Roadmap and handoff only; no code changed, no restart owed.

- [x] **The 7.2 kernel is what keeps the card awake.** On
      `6.18.55-1-lts` with Steam quit, both DP monitors went off at
      21:53 and the card reached `suspended` 21 s later. It was
      suspended in 551 of 657 minutes, waking only for `llama-server`
      (the enrichment job, about hourly) and dropping back within a
      minute each time. `kwin_wayland` submitted nothing after 21:53.
      Every other night measured on 7.2 had it `active` in every second.
- [x] **On this kernel the screens did not come back after the card
      slept.** The card resumed at 08:00:01 and 08:20:27, almost
      certainly the owner's input: PSP, SMU and DMUB came back cleanly
      and powerdevil saw a `drm` change on `card1` with
      `prop_connector: (null)`, but every connector stayed
      `disconnected` in the witness and no client drew. The card went
      back to `suspended`. The owner saw the monitors power up to their
      logo and then go black: they woke and found no signal, so the
      card never trained the DP links.
- [x] **It was not a crash.** Services, the tray, Postgres archiving
      and the witness itself logged normally up to 08:47:50, when the
      journal stops mid-stream with no shutdown sequence: a hard reset.
      The reset left the witness's last line as 281 NUL bytes; the 656
      lines before it are whole. The box came back on `7.2.9-arch1-1`.
- [x] **The one earlier suspending night may have gone the same way.**
      27 to 28 September (6.18 LTS, 283 resumes) shows the same
      `prop_connector: (null)` resumes at 08:30:36 and 08:31:39 and a
      last one at 08:56:40. Not settled: that boot ended in a clean
      shutdown at 11:48:34, so the screens may have come back then; the
      journal holds nothing saying either way.
- [x] **Owner ruling: is a sleeping dGPU still wanted?** *(Ruled 2026-10-08:
      no. The hunt is closed; the box stays on 7.2.)* The hunt began
      with the card never sleeping (Session 324). The answer is now that
      7.2 keeps it awake, and the one night it slept, the screens it
      drives did not wake. Recommended: close the hunt and treat 7.2's
      always-active card as the working state, because a lower idle draw
      is not worth a reset. The alternative is to keep chasing it as a
      kernel display-wake bug, which belongs upstream rather than here.

## Session 348: the linux-lts witness is scheduled (2026-10-07)

Session 347's next action, the owner's, done a day late. Roadmap and
handoff only; no code changed, no restart owed.

- [x] **The owner booted `linux-lts` and scheduled the root witness.**
      Booted 2026-10-07 21:41:53 into `6.18.55-1-lts` (not the 6.18.54
      named below; still the LTS line, so the night still separates it
      from 7.2). Steam was not running at 21:43. The 21:30 start had
      passed, and a transient `--on-calendar` timer set in the past never
      fires, so `sysadmin-dgpu-pin-witness-lts.timer` fires at 21:50:00
      instead, with `--duration 43200`, writing
      `~/.local/state/sysadmin/dgpu-pin-witness-lts-2026-10-08.jsonl`.
      Checked with `systemctl list-timers` and `systemctl cat`. The
      Session 347 item stays open until the log has been read, after
      09:50 on 2026-10-08.
- [x] **Bring HANDOFF.md under estate rule 2's 500-line bound.** *(Done
      by Session 350.)* Found
      by Session 348 and not worked, as a second concern. The estate
      added the bound on 2026-10-07 (their message 0db3617a, which also
      announced a `bind:lan` marker and other contract changes still to
      read); HANDOFF.md is 14,316 lines. Move the sections older than the
      recent few into `HANDOFF-archive.md` beside it, leaving the top
      blocks the board, hook and audit read.

## Session 347: as root, kwin goes quiet with the monitors off (2026-10-06)

Session 346's scheduled action. Read
`~/.local/state/sysadmin/dgpu-pin-witness-root-2026-10-06.jsonl` (720
minutes, 2026-10-05 21:31 to 2026-10-06 09:30). Roadmap, STATUS.md and
handoff only; no code changed, no restart owed.

- [x] **Root sees nearly everything.** `unreadable` is 0 to 2 a minute
      all night, against 488 to 527 when run as the user. The card read
      `active` in all 43,200 seconds and `suspended_ms` totals 0.
- [x] **kwin is not the holder.** Both DP monitors were `disconnected`
      from 21:53 to 05:50, 477 minutes. `kwin_wayland` submitted work in
      one of them, the 21:53 minute the monitors went off (19 s), and in
      none after. No root process appears among the clients at all.
- [x] **Steam was running, so this night cannot say more.** Steam was
      started at 2026-10-05 08:41, after Session 346 checked at 07:52.
      In the off window `steamwebhelper` submitted in 28,614 and
      `Xwayland` in 28,616 of 28,620 seconds, so `longest_quiet_s` is 0
      in all 477 minutes: a visible holder the whole night.
      `llama-server` worked in 202 minutes (the enrichment job).
- [x] **What is left, read across both nights.** On 2026-10-04 (Steam
      quit, as the user) every visible client was quiet for whole minutes
      and the card still never slept; kwin and root processes were the
      invisible ones. Tonight shows both quiet with the monitors off. The
      two facts come from different nights, but nothing about kwin's
      idle behaviour should depend on Steam. What remains is the driver
      or firmware, or a process that holds the card's power reference
      without submitting work (fdinfo counts submitted work only; a
      frequent sensor read through sysfs is one such reader, not checked).
- [x] **Owner: one night on `linux-lts`, Steam quit, witness as root.**
      *(Run 2026-10-07 21:50 on `6.18.55-1-lts`, cut short by a reset
      at 08:47; read by Session 349, which records the result.)*
      *(Needs a reboot and `sudo`.)* Quit Steam, reboot and choose
      `linux-lts` (6.18.54, installed) at the boot menu, then schedule
      the witness. A transient timer does not survive a reboot, so
      schedule it after booting:
      `sudo systemd-run --unit=sysadmin-dgpu-pin-witness-lts
      --on-calendar='YYYY-MM-DD 21:30:00' /usr/bin/python3
      /home/gaddi/projects/sysadmin_assistant/scripts/dgpu-pin-witness.py
      --log /home/gaddi/.local/state/sysadmin/dgpu-pin-witness-lts-<next day>.jsonl
      --duration 43200`. If the card suspends, the 7.2 kernel is the
      cause. If it still never sleeps with every client quiet, the kernel
      is cleared and the firmware or a non-submitting reader is left.
      Read the log after 09:30 the next day.
- [x] **Record the owner's 2026-10-05 21:33:50 restart in STATUS.md.**
      *(Done by Session 351, with three more starts it found.)*
      Found by Session 347 and not worked, as a second concern:
      `check-ops-claims.sh` reads the block's daemon start time
      (06:20:53) as out of date. The system journal has `sudo systemctl
      restart sysadmin.service` at 21:33:48 from `TTY=pts/19` in this
      repository's directory, and `NRestarts=0`, so it was a clean manual
      restart, most likely to take the services.yaml entries other
      repositories committed that day. Session 345's block shows how to
      record one.

## Session 346: the root witness is scheduled (2026-10-05)

Session 345's next action, which was the owner's. Roadmap and handoff
only; no code changed, no restart owed.

- [x] **The owner scheduled the root witness for tonight.**
      `sysadmin-dgpu-pin-witness-root.timer` fires at 2026-10-05
      21:30:00 and runs for 43,200 s, writing
      `~/.local/state/sysadmin/dgpu-pin-witness-root-2026-10-06.jsonl`.
      Checked with `systemctl list-timers` and `systemctl cat` at
      07:52. Steam was not running then. The Session 338 item stays
      open until the log has been read.

## Session 345: the owner's deploy recorded, one restart (2026-10-05)

Session 344's next action. No code changed: STATUS.md, the roadmap and
the handoff, plus one daemon restart.

- [x] **Whose 20:50:41 restart it was.** The owner's, from a terminal
      (`TTY=pts/19`): the system journal has `sudo ./scripts/setup-systemd.sh`
      at 20:50:40 and `sudo systemctl restart sysadmin` at 20:50:41, and
      no session transcript holds either command. Active at 20:50:43,
      the `READY=1` instant under `Type=notify`.
- [x] **Restarted once** at 2026-10-05 06:20:53 (`kill -TERM` on the
      main PID, back in 12 s, `/health` 200) after a green suite (4,540
      passed, 2 skipped). `/api/files/trends` now reads 117.1 MB/day
      over 81 scans, 50 GB on 2026-12-30, 100 GB on 2028-03-11.
- [x] **STATUS.md re-recorded**: a new entry carries the bold restart
      time and both check markers; Session 339's entry keeps its time
      unbolded. Every `check-ops-claims.sh` row reads `ok`. The
      `venture-chat unreachable` row the last block flagged opened and
      closed three times overnight and is closed, so the count of 2 holds.

## Session 286: the `box` marker, and three CI causes that were not the box (2026-09-28)

`SNAG-TEST-015`, second half. Tests, `pyproject.toml`,
`.github/workflows/ci.yml` and the roadmap files; no `sysadmin/` change,
no restart owed.

- [x] **104 tests that read the box carry a registered `box` marker, and
      CI runs `pytest -m "not box"`.** Classified by each failure's reason
      on the real runner and in a rehearsal, never by file. On the class
      where every test reads the box, on the function otherwise.
- [x] **Three failures the marker must not hide were fixed in the
      workflow instead:** `fetch-depth: 0` (the briefing guards walk
      history, 4 tests), `TZ: Europe/London` (ops-claims times, 12) and
      `UV_PYTHON: "3.12.12"` (coverage arcs differ from the runner's
      3.12.3, 4).
- [x] **Push `main` and read the run.** Pushed at the owner's word. Run
      36467479237, Python 3.12.12: 36 failed, 4,124 passed, 124 skipped,
      104 deselected. All 36 are in the set that fails only on
      estate-manager's pushed estate-lib, exactly as rehearsed; nothing
      else fails.
- [ ] **When `UV_PYTHON` in `ci.yml` stops matching the box's
      interpreter, move it.** The coverage-arc tests are sensitive to the
      CPython patch release; `uv run --no-sync python -V` on the box is the
      value.

## Backlog

**Carried-forward follow-ups** — small items noted by the sessions that
deferred them. Hoisted here 2026-08-05 when Sessions 10–23 were archived,
so nothing was buried with them.

Conformance (noticed 2026-09-05, Session 175):
- [x] **This service does not serve the health path it enforces on
      everyone else.** `GET :8500/api/health` answers **404**; the
      contract in `monitorable-project.md` §2.2 requires it, and
      `units/recommendations.py` emits `url: http://localhost:<port>/api/health`
      into every `services.yaml` snippet this repository recommends —
      so the monitor tells other projects to serve a path it does not.
      Measured while restarting for an unrelated reason: `/health`
      answers 200, `/api/health` 404, and this repository's own
      `services.yaml` row points at `/health`
      *(Re-read by Session 266, 2026-09-27, and left open: measured today: `:8500/api/health` returns 404 and `/health` 200. Since estate message `3f2a0e0a` (2026-08-29) the estate's registry marks 8500 `health:legacy`, so the contract records the gap, but the route is still not served.)*
      *(Chosen by the owner on 2026-09-27, Session 267, as the next work: the cheaper half only, adding `/api/health` beside `/health`. The snippet generator's half stays with `SNAG-UNITS-003`.)*
      *(Done 2026-09-27, Session 268: `GET /api/health` is served by the same handler as `/health`, measured 200 on the restarted daemon, and this service's own `services.yaml` row polls it. `/health` stays for the tray's liveness probe. The access-log exclusion covers both paths. Announced to estate-manager so its registry can drop `health:legacy` from 8500.)*
- **It is already counted and not separately filed.**
      `SNAG-UNITS-003` measured every hand-written entry on 2026-08-16
      and found `/api/health` correct for **4** of the 11 declaring a
      port and a unit and wrong for **7**, naming `sysadmin-service`
      itself among them. So this is a *decision* owed rather than a new
      finding, and the decision has two shapes that are not the same
      question: whether the snippet generator should probe rather than
      guess (that entry's own candidate fix), and whether this service
      should add `/api/health` beside `/health` so the party enforcing
      the contract conforms to it
      *(Checkbox removed by Session 266, 2026-09-27; the bullet stays because it is a standing note, not work owed. An observation that the gap is already counted under `SNAG-UNITS-003`. Nothing to complete.)*
- **Nothing here should be done unilaterally.** The path is the
      estate's contract, so changing what this repository *emits* is a
      recommendation to every other project; adding a second route here
      is ours alone and is the cheaper half. Not started, and recorded
      so the next sitting to notice the 404 finds the measurement rather
      than repeating it
      *(Checkbox removed by Session 266, 2026-09-27; the bullet stays because it is a standing note, not work owed. A directive about how the health-path item above may be acted on, not work owed.)*

Notifications (from SNAG-CFG-001, 2026-08-11):
- [x] **The daemon announces an outage's start and never its end.**
      `sysadmin/monitor/desktop.py` notifies on `alert.raised` only,
      because `alert.resolved` carries a *match pattern* rather than a
      subject — `BaseAgent.resolve_alerts` publishes
      `{"agent", "match", "count"}`, and the project organiser's `match`
      is `"Project % health critical"`. A recovery toast needs the
      resolve events to name what recovered, which means changing the
      three resolve paths, not the notifier
      *(Re-read by Session 266, 2026-09-27, and left open: `sysadmin/monitor/desktop.py` still subscribes to `alert.raised` only, and its docstring still says recovery is deliberately not announced.)*
      *(Done 2026-10-03 by Session 336, without touching the resolve paths: the sweep announces the end of a fault it spoke for once its row closes after the sweep's previous look. See the Session 336 block.)*
- [x] **The presence signal cannot tell the tray from any other client.**
      Any GET of `/api/sysadmin/alerts` counts as "somebody is watching",
      including a `curl`. It errs towards silence, which is the safe
      direction and the pre-existing behaviour, but a tray that
      identified itself (a header set in `sysadmin_tray/client.py`) would
      be exact. Deferred because an older tray build would then go
      unrecognised and both would toast — the duplicate this design
      exists to prevent
      *(Re-read by Session 266, 2026-09-27, and left open: `tray_presence.mark_seen()` fires on any GET of `/api/sysadmin/alerts`, and the tray's client sends no identifying header, only `Authorization`.)*
      *(Done by Session 337, 2026-10-04: the tray sends `X-Sysadmin-Client: sysadmin-tray` and the route marks presence only on that. The older-build risk was met by restarting the tray before the daemon.)*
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
- [x] **547,814 unresolved `Log error: kernel` rows** were found in the
      table while measuring notification volume. That is SNAG-AGENT-002's
      damage rather than a new defect, and the notifier's incident gate
      makes it harmless to *notifications*, but nothing has ever purged
      or resolved them — retention purges resolved rows only
      *(Closed 2026-09-14, Session 235: the backlog was reached after all. `SNAG-AGENT-005`'s `_resolve_quiet` closes a row unobserved for `alert_quiet_minutes`, and it keys on `COALESCE(details->>'last_seen_at', created_at)` — which is what made rows written before that fix reachable at all, the one thing this item said nothing would do. Measured live rather than inferred: `Log error: kernel%` holds **607,148** rows and **0** of them unresolved. The table-wide unresolved total is not pinned here — it moved 6 → 5 during the sitting that read this — so the claim rests on the family's zero.)*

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

