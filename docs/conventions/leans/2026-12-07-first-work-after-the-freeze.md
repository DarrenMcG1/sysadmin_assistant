# 2026-12-07: the first work after the freeze

Record: Session 497, after the owner's word that the feature freeze
"can be lifted if theres stuff we can do".
Written before asking, except where a section says otherwise.

## Q1: what goes first

Question, as asked: "The freeze can lift: sysadmin_assistant has 40
open snags (none above P3), 14 open tasks and 2 v2 ideas. None of it
moves one of your aims, since this is estate tooling. Which work goes
first?"

Options, in the order shown:

1. **Finish the live-folder move**: the tray and the failure replay
   still run the work folder, so a branch's code goes live when they
   restart; a migration merged before it is applied meets the schema
   guard; `SNAG-SYSD-012`, `live-update` reporting a first run as a
   failure.
2. **Make the disk figures true**: `SNAG-FILES-003`, the duplicate
   report counts hardlinks, so its "frees at least" figure overstates
   what a clean would free, while `/` sits near 85 % with its alert
   open since 2026-11-09.
3. **Build the two v2 ideas**: alert ahead of the 443 certificate's
   expiry, beside the estate's cert timer; and excuse Alfred's three
   timers while `alfred-live.service` updates it.
4. **Quiet the alert snags**: `SNAG-SVC-009`, a failed timer run whose
   state was reset gets no recommendation; `SNAG-AGENT-012`, a fault
   that outlives a GPU lease stays at the quiet rung.

Session's lean: 1, Finish the live-folder move. Why: it is a change
already in flight since this morning, bounded to named rows, and its
risk is live today (a tray restart runs whatever branch the work
folder holds); the others are known issues nothing has bitten on.
Lean at: 1 of 4 (drawn with shuf).

His pick: 1, Finish the live-folder move.
His reason, asked before the lean was told: "Finish what's started"
(one of two reasons offered in the dialog; the other was "Live risk").
Result: agree.
