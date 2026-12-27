"""How each weekly review opens: what needs the owner, one line each.

The owner asked for weekly pages that are "more concise when it needs to
be" (2026-12-25, estate message ``a01cc129``).  Alfred's digest card
shows a review's first line only, so the first line is the first thing
that needs them rather than the window and its counts.

Each review decides for itself what *needs the owner* and what its quiet
line says; the shape is stated once, here.  A week with nothing in the
list is stored as the quiet line alone and the model is not asked: its
figures stay in ``stats``, and prose about an empty list has nothing to
say.
"""

#: Lines shown before "and N more".  A list longer than this is read as a
#: wall, and the endpoint it names carries every one of them.
NEEDS_SHOWN = 3

#: Every line carries it, so the line a card cuts out still says what it is.
NEEDS_PREFIX = "Needs you: "


def build_opening(needs: list[str], more_at: str) -> str:
    """The opening block, most pressing first.

    ``more_at`` names where the rest are listed.  The remainder is counted
    rather than dropped, because three lines that read as all of them would
    hide the fourth.  One left over is shown, since the line saying "1 more"
    is as long as the line it would hide.
    """
    shown = needs if len(needs) == NEEDS_SHOWN + 1 else needs[:NEEDS_SHOWN]
    lines = [f"{NEEDS_PREFIX}{need}" for need in shown]
    rest = len(needs) - len(shown)
    if rest:
        lines.append(f"{NEEDS_PREFIX}{rest} more, listed at {more_at}")
    return "\n".join(lines)
