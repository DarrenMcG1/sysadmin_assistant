"""The shape all three weekly reviews open with."""

import pytest

from sysadmin.core.review_opening import NEEDS_PREFIX, NEEDS_SHOWN, build_opening


def test_the_first_line_is_the_first_need():
    """Alfred's digest card shows this line and nothing else."""
    text = build_opening(["llama-server degraded", "b"], "GET /x")
    assert text.splitlines() == ["Needs you: llama-server degraded", "Needs you: b"]


@pytest.mark.parametrize("count", [NEEDS_SHOWN, NEEDS_SHOWN + 1])
def test_a_list_that_fits_claims_no_remainder(count):
    """One over the limit is shown: "1 more" would be just as long."""
    text = build_opening([str(i) for i in range(count)], "GET /x")
    assert len(text.splitlines()) == count
    assert "more" not in text


def test_the_remainder_is_counted_and_says_where_it_is():
    text = build_opening([str(i) for i in range(NEEDS_SHOWN + 2)], "GET /x")
    assert text.splitlines()[-1] == f"{NEEDS_PREFIX}2 more, listed at GET /x"
    assert len(text.splitlines()) == NEEDS_SHOWN + 1
