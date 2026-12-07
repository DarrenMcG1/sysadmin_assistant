#!/usr/bin/env bash
# Install this repository's live folder and its updater, on home-manager's
# scripts/install-live.sh (owner's ruling on question 23, kept 2026-12-06).
# User scope only; the cut-over is the owner's, because the daemon is a
# system unit and /etc needs sudo. Safe to run again: a run that stopped
# half-way is finished by running it again.
#
#   scripts/install-live.sh              clone, venv, then the updater's
#                                        units and timer once origin/main
#                                        holds them
#   scripts/install-live.sh --rollback   the timer off and its units gone;
#                                        prints the owner's sudo step that
#                                        puts the daemon back on the work
#                                        folder
#
# The live folder is a second clone at ~/.local/share/sysadmin-assistant-live,
# made from the work folder's origin, never from the work folder itself, and
# detached at origin/main. In order, each step only once the one before held:
#   1. clone, when the folder is absent, else fetch and move to origin/main;
#   2. the venv, by live-update's own sync on Python 3.12 (estate-lib from the
#      estate's live folder, since the lock's relative path does not resolve
#      from here);
#   3. when origin/main holds scripts/live-update and the updater's units:
#      the units copied, the timer on, the fetch stamp and settled ref set.
# It restarts nothing: the owner installing systemd/sysadmin.service and
# systemd/sysadmin-failed.service into /etc, then restarting, is the cut-over.
set -euo pipefail

WORK="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
LIVE=$HOME/.local/share/sysadmin-assistant-live
ESTATE=$HOME/.local/share/estate-manager-live
UNIT_DIR=${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user
STAMP=$HOME/.local/state/sysadmin-assistant/live-fetched
SYSTEM_UNIT=/etc/systemd/system/sysadmin.service
LIVE_UNITS=(sysadmin-assistant-live.service sysadmin-assistant-live.timer)
# The tray and the failure replay run the live folder since Session 497.
TRAY_UNITS=(sysadmin-tray.service sysadmin-replay-failures.service)

refuse() {
  printf 'install-live: %s\n' "$1" >&2
  exit 1
}

[[ $EUID -ne 0 ]] || refuse "do not run this with sudo; it is user scope only"

rollback() {
  local unit
  systemctl --user disable --now -q sysadmin-assistant-live.timer 2>/dev/null || true
  for unit in "${LIVE_UNITS[@]}"; do
    rm -f "$UNIT_DIR/$unit"
  done
  # The tray units stay installed, pointed back at the work folder: removing
  # them would take the tray away rather than move it.
  for unit in "${TRAY_UNITS[@]}"; do
    sed "s#$LIVE#$WORK#g" "$WORK/systemd/$unit" >"$UNIT_DIR/$unit"
  done
  systemctl --user daemon-reload
  systemctl --user try-restart sysadmin-tray.service || true
  echo "TIMER    off; ${LIVE_UNITS[*]} removed"
  echo "TRAY     ${TRAY_UNITS[*]} back on $WORK"
  if grep -qs '\.local/share/sysadmin-assistant-live' "$SYSTEM_UNIT"; then
    # The tracked units name the live folder, so the rollback installs copies
    # with the work folder swapped in. /etc then differs from git, and
    # tests/test_tray_launcher.py says so until the move is redone.
    local back=${STAMP%/*}/rollback
    mkdir -p "$back"
    for unit in sysadmin.service sysadmin-failed.service; do
      sed "s#$LIVE#$WORK#g" "$WORK/systemd/$unit" >"$back/$unit"
    done
    cat <<EOF
OWNER    the daemon still runs from $LIVE. To put it back on $WORK:
           sudo install -m 0644 $back/sysadmin.service $back/sysadmin-failed.service /etc/systemd/system/
           sudo systemctl daemon-reload
           sudo systemctl reset-failed sysadmin
           sudo systemctl restart sysadmin
         Leave $LIVE in place until then; it is what the daemon runs.
EOF
  fi
}

install_live() {
  local url unit
  # 1. the clone
  if [[ ! -e $LIVE ]]; then
    url=$(git -C "$WORK" remote get-url origin) || refuse "the work folder has no origin to clone"
    mkdir -p "${LIVE%/*}"
    git clone -q --no-checkout "$url" "$LIVE" || refuse "the clone of $url failed"
    git -C "$LIVE" checkout -q --detach origin/main || refuse "the checkout of origin/main failed"
    echo "CLONED   $LIVE at origin/main $(git -C "$LIVE" rev-parse --short HEAD)"
  elif [[ ! -d $LIVE/.git ]]; then
    refuse "$LIVE is there but is no git checkout"
  else
    ! git -C "$LIVE" symbolic-ref -q HEAD >/dev/null ||
      refuse "$LIVE has a branch checked out; it should be detached at origin/main"
    [[ -z $(git -C "$LIVE" status --porcelain) ]] || refuse "$LIVE has changed files"
    # The settled ref is seeded at what the daemon runs before the folder
    # moves, so live-update's first run acts on everything merged since.
    git -C "$LIVE" show-ref -q --verify refs/sysadmin/live-settled ||
      git -C "$LIVE" update-ref refs/sysadmin/live-settled HEAD
    git -C "$LIVE" fetch -q origin || refuse "the fetch from origin failed"
    git -C "$LIVE" merge-base --is-ancestor HEAD origin/main ||
      refuse "origin/main does not descend from $LIVE's checkout"
    git -C "$LIVE" checkout -q --detach origin/main || refuse "the checkout of origin/main failed"
    echo "PRESENT  $LIVE at origin/main $(git -C "$LIVE" rev-parse --short HEAD)"
  fi

  # 2. the venv: the same sync live-update makes
  [[ -d $ESTATE/lib && -d $ESTATE/service ]] || refuse "$ESTATE lacks lib/ or service/"
  (cd "$LIVE" && uv sync --frozen --inexact --no-install-package estate-lib --extra tray \
    --python 3.12 -q) ||
    refuse "uv sync --frozen failed in $LIVE"
  uv pip install -q --python "$LIVE/.venv/bin/python" --no-deps \
    -e "$ESTATE/lib" -e "$ESTATE/service" || refuse "the estate's packages did not install"
  "$LIVE/.venv/bin/python" -c 'import sysadmin.main, estate, estate_service' ||
    refuse "the live venv cannot import the daemon"
  "$LIVE/.venv/bin/python" -c 'import PyQt6.QtWidgets, sysadmin_tray.app' ||
    refuse "the live venv cannot import the tray"
  echo "SYNCED   $LIVE/.venv"

  # 3. the updater, once origin/main holds it
  if [[ ! -x $LIVE/scripts/live-update || ! -f $LIVE/systemd/sysadmin-assistant-live.timer ]]; then
    echo "WAITING  origin/main lacks scripts/live-update or its units; run this again once merged"
    return 0
  fi
  mkdir -p "$UNIT_DIR"
  for unit in "${LIVE_UNITS[@]}"; do
    install -m 0644 "$LIVE/systemd/$unit" "$UNIT_DIR/$unit"
  done
  systemctl --user daemon-reload
  mkdir -p "${STAMP%/*}" && touch "$STAMP"
  git -C "$LIVE" show-ref -q --verify refs/sysadmin/live-settled ||
    git -C "$LIVE" update-ref refs/sysadmin/live-settled HEAD
  systemctl --user enable --now -q sysadmin-assistant-live.timer
  echo "TIMED    sysadmin-assistant-live.timer enabled"

  # 4. the tray and the failure replay, once merged main moves them here
  if ! grep -qs '\.local/share/sysadmin-assistant-live' "$LIVE/systemd/sysadmin-tray.service"; then
    echo "WAITING  origin/main's tray units still name the work folder; run this again once merged"
    return 0
  fi
  for unit in "${TRAY_UNITS[@]}"; do
    install -m 0644 "$LIVE/systemd/$unit" "$UNIT_DIR/$unit"
  done
  systemctl --user daemon-reload
  systemctl --user try-restart sysadmin-tray.service
  echo "TRAY     ${TRAY_UNITS[*]} installed from $LIVE/systemd; the tray try-restarted"
}

case ${1:-} in
  "") install_live ;;
  --rollback) rollback ;;
  *) refuse "unknown argument $1; the only one is --rollback" ;;
esac
