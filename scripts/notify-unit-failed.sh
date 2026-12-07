#!/usr/bin/env bash
# Say out loud that a unit has entered `failed`.
#
# Session 39. Invoked by sysadmin-failed.service via OnFailure= on
# sysadmin.service, with the failed unit's name passed as $1 (systemd's %n).
#
# Three things about this script are deliberate.
#
# **It notifies rather than restarts.** systemd is already trying to
# restart; reaching `failed` means it gave up after StartLimitBurst. A
# handler that restarted again would loop round the limit that exists to
# stop the loop.
#
# **-t 0 (never expires) and -u critical.** The failure this whole session
# exists to fix was a transient toast nobody was in the room to see. An
# expiring notification about a dead monitor is the same miss with extra
# steps.
#
# **It exits non-zero when it cannot speak**, and since Session 125 it
# finds that out in milliseconds rather than discovering it by being
# killed. Returning 0 when nothing was shown would record "the failure was
# reported" in the journal when it was not. This handler failing is the
# honest outcome, and it is visible as `systemctl status sysadmin-failed`.
#
# **It fails fast rather than waiting, and that was settled by counting
# rather than argued.** SNAG-SYSD-004: the guard below used to test for the
# session bus *socket*, which `Linger=yes` creates at boot with nobody
# logged in, so all four firings since 2026-08-22 passed it, blocked inside
# notify-send and were killed at `TimeoutStartSec=30`. Waiting was measured
# before it was rejected. A pending call *is* delivered if a notification
# server appears — driven against a private bus, a server claiming the name
# at t+4 s received the notification intact and notify-send returned 0 —
# but the window is notify-send's own **60.08 s** bound, and at the four
# real firings the next login was **24 min** away at best and **6.1 h** at
# worst. Nought of four could ever have been delivered. The one firing that
# did complete, 2026-08-11, had a human already logged in. See
# notification-server-present.sh for the mechanism.
#
# **It names the cause when the cause is knowable.** SNAG-DB-005: on
# 2026-08-23 the fault was an unapplied migration and the remedy was one
# command, both of which `sysadmin/core/schema_guard.py` knew and wrote
# only to the journal. The daemon stayed dead 23 hours. The schema check
# below is asked first and its answer goes into the toast.
#
# That entry also records this handler as having *"fired correctly, with a
# persistent critical toast"* that day, and the journal refutes it: both
# 08-23 firings were killed with `Result=timeout`, having reached
# notify-send on a bus nobody was watching. The surviving summary line and
# alert row are what made the record look complete — a claim written from
# the mechanism rather than from counting its output.
#
# Off-box notification is the known gap, recorded in tasks.md rather than
# pretended closed: nothing here survives the machine being off.

set -uo pipefail

unit="${1:-sysadmin.service}"

# `systemctl show` is used rather than `is-failed` because the interesting
# part is *why*: Result distinguishes exit-code from timeout from OOM, and
# NRestarts says whether it thrashed or died once and stopped.
props=$(systemctl show "$unit" \
	--property=Result \
	--property=NRestarts \
	--property=ExecMainStatus \
	--property=ActiveEnterTimestamp 2>/dev/null)

result=$(printf '%s\n' "$props" | sed -n 's/^Result=//p')
restarts=$(printf '%s\n' "$props" | sed -n 's/^NRestarts=//p')
status=$(printf '%s\n' "$props" | sed -n 's/^ExecMainStatus=//p')

# The most common cause this handler has ever had, asked before anything
# is written, so every destination below carries the same answer.
#
# Three outcomes, and only two of them say anything: a mismatch names the
# remedy, an unreachable database says it could not look (which is itself
# a candidate cause of the failure), and a healthy schema adds nothing —
# a critical toast is not the place to rule things out one at a time.
#
# `|| schema_rc=$?` because `set -u -o pipefail` is in effect without
# `-e`; the explicit capture is so a future `-e` cannot silently turn a
# mismatch into a handler that never speaks.
schema_rc=0
schema_out=$("$(dirname "$0")/check-migrations.sh" --quiet 2>&1) || schema_rc=$?
schema_note=""
case "$schema_rc" in
0) ;;
1) schema_note="

CAUSE: ${schema_out#mismatch: }
  uv run alembic upgrade head
  systemctl reset-failed ${unit} && systemctl start ${unit}" ;;
*) schema_note="

The schema revision could not be checked, which may itself be why it died:
  ${schema_out}" ;;
esac

# `systemctl status` and `journalctl -u` are unprivileged here — verified
# as gaddi, exit 0 for both. The `sudo` this line used to carry was wrong
# and is the same defect as the missing remedy: a next step the reader
# cannot take, or can take more easily than they were told.
summary="FAILED: ${unit}"
body="systemd gave up restarting it (result=${result:-unknown}, exit=${status:-?}, restarts=${restarts:-?}).
Monitoring and all agents are DOWN until it is started.
  systemctl status ${unit}
  journalctl -u ${unit} -n 50 --no-pager${schema_note}"

# Journald first, and unconditionally. It is the one destination that does
# not depend on a graphical session existing, so the record survives even
# when the notification below cannot be delivered.
printf '%s | %s\n' "$summary" "${body//$'\n'/ | }" | systemd-cat -t sysadmin-failed -p err

# Then an alert row, so the failure is still visible on
# GET /api/sysadmin/alerts once the service is back — a toast expires and a
# journal entry is not a surface anyone opens unprompted, so without this a
# failure that happened overnight leaves no state behind.
#
# `|| true` is deliberate and load-bearing: the database may itself be why
# the service died, and this script's exit status is reserved for whether it
# could tell a *human*. A failed insert must not become a failed unit that
# then needs its own explanation. The row is filed under agent='sysadmin'
# with the real provenance in details.source — see
# sysadmin/core/unit_failure.py for why, and ADR-0002 for the migration that
# was considered instead.
# The venv beside this script, so the folder the unit names (the live folder
# since question 23's move, or the work folder on a rollback) is the one
# whose recorder runs.
venv="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/.venv/bin/sysadmin-record-failure"
if [[ -x "$venv" ]]; then
	"$venv" "$unit" \
		--result "${result:-}" \
		--exit-status "${status:-}" \
		--restarts "${restarts:-}" 2>&1 |
		systemd-cat -t sysadmin-failed -p warning || true
else
	echo "no sysadmin-record-failure at $venv — alert row not written" >&2
fi

# The session bus is not inherited by a system unit, so it is named
# explicitly. Hardcoded uid 1000 (gaddi) — this box has one human, and
# guessing the "current" session from a system unit is how a handler picks
# the wrong bus on the one day it matters. Stated once here and passed to
# both readers below, because two spellings of one path is how a guard
# comes to check a different bus from the one the call uses.
bus_path=/run/user/1000/bus
export DBUS_SESSION_BUS_ADDRESS="unix:path=${bus_path}"

# Ask whether anything is listening *before* speaking, because on this box
# speaking to nobody does not fail — it blocks for 60 s inside a D-Bus
# activation and is killed at 30. The question is answered by the bus
# daemon itself in about 4 ms and activates nothing; the answer is not.
# SNAG-SYSD-004, and notification-server-present.sh carries the mechanism.
#
# `|| listen_rc=$?` for the reason the schema capture above has one: `set
# -u -o pipefail` is in effect without `-e`, and an explicit capture is
# what stops a future `-e` turning "nobody is listening" into a handler
# that dies before writing the line saying so.
listen_rc=0
listen_out=$("$(dirname "$0")/notification-server-present.sh" "$bus_path") || listen_rc=$?

if [[ $listen_rc -ne 0 ]]; then
	# Both non-zero verdicts mean the same thing to this script — nothing
	# was shown to a human — and they are reported apart because the
	# operator reading this needs to know whether the box was merely
	# pre-login or actually broken. The journal line and the alert row
	# above have already been written, so the failure is not lost; only
	# the interruption is, and that is what this exit status records.
	echo "not notifying: ${listen_out}" >&2
	exit 1
fi

exec notify-send \
	--app-name=sysadmin \
	--urgency=critical \
	--expire-time=0 \
	--icon=dialog-error \
	"$summary" "$body"
