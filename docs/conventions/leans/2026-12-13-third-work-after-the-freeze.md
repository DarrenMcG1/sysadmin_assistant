# 2026-12-13: the third work after the freeze

Record: Session 519, on the handoff's Next action, "pick with the owner
the next post-freeze work". Written before asking.

## Q1: what goes next

Question, as asked: "Post-freeze, what should sysadmin_assistant build
next? (None of these moves one of your aims; this is estate tooling
that keeps the machine working for the rest.)"

Options, in the order shown, each with its description as shown:

1. **True duplicate figures**: "SNAG-FILES-003: the duplicate-file
   report counts hardlinks and same-prefix files, so its 'frees at
   least 7.9 GB' overstates what a clean would free. Display only; the
   clean action itself is already correct."
2. **Unseen database tests**: "SNAG-TEST-023: a test that skips when
   the database is absent, with no `box` mark, runs in neither push
   half. One stayed red for 13 days unnoticed. Make the push gate force
   the mark."
3. **Silent failed-timer advice**: "SNAG-SVC-009: a timer run that
   failed before login now reads critical with an alert, but the advice
   list (/api/services/actions) still shows no row for it, because it
   reads systemd's reset Result."
4. **Certificate expiry alert**: "v2 idea: read the certificate served
   on port 443 and raise an alert before it expires, as a second check
   beside the estate's cert-renewal timer."

Session's lean: 2, Unseen database tests. Why: it is the only one that
has already hidden a real red (13 days), and the defect is in the push
gate every later change passes through, so fixing it protects the other
three; the others are display or second-witness work that has not
misled anyone yet.
Lean at: 2 of 4 (drawn with shuf).

His pick: 1, True duplicate figures.
His reason, asked before the lean was told: "It already bit" (one of
two reasons offered in the dialog; the other was "Smallest fix").
Result: disagree.
Note: the snag's own entry says it had not yet misled a decision; what
bit was the review that found it (`docs/review/bug-review.md`, H2) and
the 84 % root disk the figure is read against. Recorded as given.
