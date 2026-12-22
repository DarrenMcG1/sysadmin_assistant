# 2026-12-12: stopping Steam's journal flood

Record: Session 511, on the handoff's Next action and Session 507's
owner row in `docs/roadmap/tasks.md`.
Written before asking, except where a section says otherwise.

## What was measured first

- The flood is `eglGetMscRateANGLE: glXGetMscRateOML failed` from
  Steam's web helper, through Steam's logger `srt-logger`
  (`_COMM=srt-logger`, `SYSLOG_IDENTIFIER=steam`, priority 6), under the
  transient unit `app-steam@<id>.service`. Lines a day: 4.6 M on
  2026-12-05, 5.5 M on 12-06, near none 12-07 to 12-10, 2.1 M on 12-11,
  0.67 M on 12-12 by 19:00 (367,206 in the 17:00 hour). It is not only
  overnight; its trigger is not established.
- Every test below ran on a throwaway transient unit
  `app-floodtest@<id>.service`, with its template drop-in removed after:
  - A template drop-in loads on a transient instance (`DropInPaths`
    names it).
  - `LogRateLimitIntervalSec=30s` and `LogRateLimitBurst=50`: loaded,
    ignored, 2,000 of 2,000 lines stored.
  - `LogLevelMax=notice`: loaded, ignored, 500 of 500 info lines stored.
  - `StandardOutput=null` and `StandardError=null` on a plain shell: 0
    of 50 stored. On the real `srt-logger`: 200 of 200 stored, because
    it opens a journal stream of its own. `SRT_LOGGER_USE_JOURNAL=0`,
    `SRT_LOG_TO_JOURNAL=0` and `=1` change nothing (200 of 200 each).
  - `Environment=STEAM_RUNTIME_LOGGER=0` (which `steam.sh` line 199
    reads to skip the logger) with the two null lines, on a shell
    mimicking that line: 0 of 200 stored, and no log file written.

## Q1: how to stop it

Question, as asked: "Steam's web helper logs one GL error about 5
million times on a flood day, and a flood day takes about a third of
the journal's 8G, so the journal falls under 7 days and `Short journal
window` opens. How should it stop?"

Options, in the order shown:

1. **Leave it**: the journal holds fewer days after a flood, and the
   window alert opens and closes on its own. Costs nothing.
2. **Steam setting**: switch off "Enable GPU accelerated rendering in
   web views" in Steam, Settings, Interface, then restart Steam. Aims
   at the cause and keeps Steam's other log lines; not tested; Steam's
   interface may draw more slowly.
3. **Drop-in for Steam**: a three-line file,
   `~/.config/systemd/user/app-steam@.service.d/quiet.conf`, setting
   `STEAM_RUNTIME_LOGGER=0` and sending output to null, from the next
   Steam start. Tested on a stand-in: 0 of 200 lines stored. Steam's
   and its games' output is then kept nowhere, not even Steam's own
   `console-linux.txt`.
4. **Bigger journal**: raise journald's cap from 8G to 16G, your
   `sudo` edit as on 2026-10-24. Keeps everything; `/` is at 86 % with
   230 GiB free.

Session's lean: 2, Steam setting. Why: it is one switch you can undo,
it aims at the cause rather than hiding the output, and it keeps
Steam's other lines; if the next flood day still comes, option 3 is
tested and waiting. Lean at: 2 of 4 (drawn with shuf).

His pick: 3, Drop-in for Steam.
His reason, asked before the lean was told: "Don't need Steam logs"
(one of two reasons offered in the dialog; the other was "It was
tested").
Result: disagree.

What follows: the drop-in is his to place, since this repository does
not write Steam's or the session's unit config. The command handed
over, then quit and reopen Steam when no game is running:

    mkdir -p ~/.config/systemd/user/app-steam@.service.d && printf '[Service]\nEnvironment=STEAM_RUNTIME_LOGGER=0\nStandardOutput=null\nStandardError=null\n' > ~/.config/systemd/user/app-steam@.service.d/quiet.conf && systemctl --user daemon-reload

Not yet driven against real Steam: the stand-in mimicked `steam.sh`
line 199. The check is `systemctl --user show 'app-steam@*' -p
DropInPaths` naming the file, and no `glXGetMscRateOML` line in the
journal after Steam's restart.

## 2026-12-13: the check on real Steam (Session 512)

Written after his pick; everything above stands as written.

He placed the file with the command above at 05:52:30 UTC and opened
Steam at 05:52:59 (`app-steam@b349a5e2….service`).

- **It loaded.** `DropInPaths` names `quiet.conf`, the unit's
  environment holds `STEAM_RUNTIME_LOGGER=0`, and both outputs read
  `null`. Steam's logger was skipped: no `srt-logger` process, and 0
  lines under `SYSLOG_IDENTIFIER=steam`.
- **Lines still came.** 112 from the unit in its first 33 seconds and
  146 in five minutes, against 165 from the 20-second run at 05:40
  with no drop-in. Of 137 read at 05:54, 123 were on a journal stream
  named `pressure-vessel-wrap`, Steam's container launcher, 12 on one
  named `steam-runtime-launch-client`, and 2 were GTK-module warnings
  the web helper sent by the journal's own interface; they stopped
  too once standard error left the journal (below). 28 lines were the
  web helper's, the flood's source.
  The Dota 2 scope (`app-steam-app570-….scope`) stored 197 more.
- **Why.** Standard error of the Steam client and of the web helper
  was a journal socket (`/proc/<pid>/fd/2` reads `socket:`), while the
  start script's own was `/dev/null`. Somewhere in the launcher chain
  `/dev/null` is swapped for a journal stream.
- **Why the stand-in above passed.** It mimicked `steam.sh` line 199
  with a shell and never ran the launcher.

Driven on throwaway transient units (`systemd-run --user`, no drop-in
file, none left behind), each running a shell that writes 200 numbered
lines to standard error:

| What ran the shell | Settings | Stored |
|---|---|---|
| `steam-runtime-supervisor` | the file as placed | 0 of 200 |
| `pv-adverb` | the file as placed | 0 of 200 |
| `srt-client-container`, the launcher real Steam uses | the file as placed | 200 of 200, three times |
| the same | plus `SRT_LOG_TO_JOURNAL=0` | 200 of 200 |
| the same | `file:/dev/zero` for both outputs | 0 of 200 |
| a plain shell | null output | 0 of 200 |

The first two rows did not reproduce the fault, so they decide
nothing; only the launcher itself does it. The session's stale
`JOURNAL_STREAM` variable, which Steam inherits from the desktop, made
no difference (200 of 200 with and without it). A last pair, with 200
lines on each output: the file as placed stored 200 of 400, all of
standard error and none of standard output, as on real Steam; with
`file:/dev/zero` for both, 0 of 400, twice.

A reading of those counts, not read in the launcher's code: it swaps in
the journal only when it finds `/dev/null`. `/dev/zero` discards writes
the same way and is left alone.

The corrected command handed over, the same file with both outputs
changed, then quit and reopen Steam when no game is running:

    mkdir -p ~/.config/systemd/user/app-steam@.service.d && printf '[Service]\nEnvironment=STEAM_RUNTIME_LOGGER=0\nStandardOutput=file:/dev/zero\nStandardError=file:/dev/zero\n' > ~/.config/systemd/user/app-steam@.service.d/quiet.conf && systemctl --user daemon-reload

Not yet driven on real Steam: the launcher was run directly, not
through `steam.sh` and Steam's bootstrap, the same kind of gap the
first stand-in had. The check is the second row under Session 512 in
`docs/roadmap/tasks.md`. Dota 2 was running, so Steam could not be
restarted in the sitting.

### The corrected file on real Steam, the same morning

He placed the corrected file at 06:47:45 UTC, after Dota 2 closed, and
reopened Steam at 06:54:20 (`app-steam@220dd0ca….service`).

- `DropInPaths` names `quiet.conf`, and the unit's environment holds
  `STEAM_RUNTIME_LOGGER=0`.
- Standard output and standard error read `/dev/zero` on all 16
  processes read down the chain: the start script, both `steam`
  processes, the launcher's four helpers and nine web helpers. None
  reads `socket:`.
- The unit stored 0 lines in its first 64 seconds, against 112 in the
  first 33 seconds of the 05:52:59 run and 119 in its first 71. Nothing
  arrived under `pressure-vessel-wrap`, `steam-runtime-launch-client`
  or `steam` from any unit.
- One line a start is left, as at 05:40 and 05:52:
  `steam-runtime-steam-remote` sends "E: Steam is not running" by the
  journal's own interface.

So the whole chain, `steam.sh` and Steam's bootstrap included, is now
driven. Not read: a game scope, since no game was running, and a flood
day. The flood came on four of the eight days measured above, so the
later reading was a row under Session 512 in `docs/roadmap/tasks.md`,
read 2026-12-21 as 0 lines of each stream over 6 Steam starts; the
ticked row is in that file at `e7c9e5f`.
