# 2026-12-13: the second work after the freeze

Record: Session 516, on the handoff's Next action, "pick with the owner
the next post-freeze work". Written before asking, except where a
section says otherwise: the question and options were rewritten after
the pick to quote the dialog word for word; the lean, its reason and
its draw are as written before asking.

## Q1: what goes next

Question, as asked: "Post-freeze, what should sysadmin_assistant build
next? (None of these moves one of your aims; this is estate tooling
that keeps the machine working for the rest.)"

Options, in the order shown, each with its description as shown:

1. **Unseen database tests**: "SNAG-TEST-023: a test that skips when
   the database is absent, with no `box` mark, runs in neither push
   half. One stayed red for 13 days unnoticed. Make the push gate force
   the mark."
2. **Certificate expiry alert**: "v2 idea: read the certificate served
   on port 443 and raise an alert before it expires, as a second check
   beside the estate's cert-renewal timer."
3. **True duplicate figures**: "SNAG-FILES-003: the duplicate-file
   report counts hardlinks, so its 'frees at least 7.9 GB' overstates
   what a clean would free. The root disk is at 84%."
4. **Journal flood detector**: "SNAG-LOG-023: Steam wrote 13.4M journal
   lines in three nights, and the alert came only after the journal's
   history had shrunk. A per-program flood alert would warn hours
   earlier."

Session's lean: 4, Journal flood detector. Why: it is the one that
bit, three nights ago, the fix extends one existing module
(`sysadmin/monitor/journal_horizon.py`), and the
Steam drop-in only stops that one program.
Lean at: 4 of 4 (drawn with shuf).

His pick: 4, Journal flood detector.
His reason, asked before the lean was told: "It already bit" (one of
two reasons offered in the dialog; the other was "Earlier warning").
Result: agree.
