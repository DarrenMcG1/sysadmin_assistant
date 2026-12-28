"""The estate's visible text cut, under this package's name.

A cut that is invisible is worse than a long line, so every surface that
shortens a title or a signature uses the one that marks it.
"""

from estate.text import TRUNCATION_MARKER, truncate_at_word

__all__ = [
    "TRUNCATION_MARKER",
    "truncate_at_word",
]

# It moved to ``estate.text`` in estate-manager Session 4
# (its ADR-0008): the briefing rows that cut with them moved to the
# estate while the log signatures here kept using them — mechanism
# needed on both sides of a seam lives in the library, and a copy held
# here would drift exactly the way the marker itself once did
# (estate-manager ADR-0006). This module re-exports so existing
# importers keep working; the implementations are the library's.
