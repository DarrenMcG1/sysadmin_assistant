"""Tests for the weekly log review — Session 27, Tier 3.

Mirrors ``tests/test_disk_review.py``: the gather is mocked so the pure
banding, prompting and fallback can be driven without a database, and
inference is a ``MagicMock`` throughout — no test in this file touches
the GPU.

The figure-free guard is the one that has cost live debugging twice
(Sessions 23 and 24), so it is tested from both ends here: no digit may
reach the model, *and* the signature — which is the one string this tier
hands over verbatim — must be excluded the moment it carries one.
"""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from sysadmin.core.config import AgentsConfig, AppConfig, LogAggregatorConfig
from sysadmin.core.review_opening import build_opening
from sysadmin.core.text import TRUNCATION_MARKER, word_count
from sysadmin.monitor.log_actions import (
    NOISE_MIN_OCCURRENCES,
    SIGNATURE_DETAIL_CHARS,
    RecommendationKind,
)
from sysadmin.monitor.log_review import (
    CONDENSE_INSTRUCTIONS,
    NARRATIVE_WORD_LIMIT,
    REVIEW_INSTRUCTIONS,
    STORM_OCCURRENCES,
    _errors_in,
    _need_line,
    build_facts_section,
    build_fallback_narrative,
    build_review_prompt,
    confidence_phrase,
    direction_phrase,
    figure_free,
    gather_review_data,
    generate_review,
    occurrence_band,
    quiet_line,
)
from sysadmin.monitor.log_signature import signature_digest
from sysadmin.monitor.log_trends import (
    RATIO_MIN_COUNT,
    ChangeKind,
    Confidence,
    LogTrendReport,
    SignatureTrend,
)
from tests.review_prompts import (
    assert_no_figure_reaches_the_model,
    assert_the_digits_are_in_the_instructions,
)

MOD = "sysadmin.monitor.log_review"


def _config():
    return AppConfig(agents=AgentsConfig(log_aggregator=LogAggregatorConfig()))


def _llm(response):
    client = MagicMock()
    client.generate = AsyncMock(return_value=response)
    return client


#: Shaped on the live payload of 2026-08-18 — 11 recommendations, one of
#: them the mosquitto incident carrying six signatures, and the two
#: kernel Bluetooth rows at 39,885 apiece.
DATA = {
    "period_days": 7,
    "generated_at": "2026-08-18T09:00:00+00:00",
    "window_start": "2026-08-11T09:00:00+00:00",
    "confidence": "medium",
    "truncated": False,
    "declared_noise": 0,
    "needs_owner": [
        "mosquitto, new, 6 times across 6 signatures: Main process exited"
    ],
    "actions": {
        "total": 11,
        "by_kind": {"new_signature": 8, "surge": 1, "noise": 2},
        "risk_count": 9,
        "top": [
            {
                "kind": "new_signature",
                "severity": "risk",
                "title": "New incident: mosquitto.service then estate-broker-provision.service",
                "action": "Read the journal around the first sighting.",
                "source": "mosquitto.service",
                "signature": "Main process exited, code=dumped, status=N/ABRT",
                "alert_title": "Log error: mosquitto.service — Main process exited",
                "occurrences": 6,
                "member_count": 6,
                "members": ["Failed with result 'core-dump'."],
            },
            {
                "kind": "surge",
                "severity": "risk",
                "title": "venture-assistant-backend.service fault up 2.6x",
                "action": "Read the journal for this unit.",
                "source": "venture-assistant-backend.service",
                "signature": "Task exception was never retrieved",
                "alert_title": "Log warning: venture-assistant-backend.service",
                "occurrences": 26,
                "member_count": 0,
                "members": [],
            },
            {
                "kind": "noise",
                "severity": "advice",
                "title": "kernel: 39885 occurrences, unchanged",
                "action": "Add the block below to config.yaml, then reload.",
                "source": "kernel",
                "signature": "Bluetooth: hciN: Failed to set up firmware (-N)",
                "alert_title": "Log error: kernel — Bluetooth: hciN",
                "occurrences": 39885,
                "member_count": 0,
                "members": [],
            },
        ],
    },
    "signatures": {
        "distinct": 46,
        "by_change": {"new": 8, "returned": 2, "steady": 36},
        "new": 8,
        "groups_read": 56,
    },
    "sources": [
        {
            "source": "kernel",
            "current_errors": 79771,
            "previous_errors": 66,
            "error_delta": 79705,
            "current_warnings": 0,
            "previous_warnings": 0,
            "warning_delta": 0,
            "new_signatures": 1,
        },
        {
            "source": "sportsanalyser-frontend.service",
            "current_errors": 1,
            "previous_errors": 3,
            "error_delta": -2,
            "current_warnings": 5,
            "previous_warnings": 12,
            "warning_delta": -7,
            "new_signatures": 0,
        },
    ],
    "coverage": {
        "runs_observed": 7006,
        "runs_expected": 20160,
        "runs_truncated": 120,
        "runs_instrumented": 7006,
    },
}


class TestFigureFree:
    """Rule 3: the normalised signature is safe *because* it is normalised.

    Measured 2026-08-18 against the live table: 0 of 46 signatures carry
    a digit, because ``signature()`` maps every digit run to ``N``.  The
    exception is structural rather than statistical — ``_HEX`` rewrites
    a hex literal to ``0xN`` — so the guard is a filter, not a claim
    about this box.
    """

    def test_a_normalised_signature_passes(self):
        assert figure_free("Bluetooth: hciN: Failed to set up firmware (-N)")

    def test_a_hex_signature_is_refused(self):
        """``0xN`` is the one shape normalisation leaves a digit in."""
        assert not figure_free("BAR N: cannot reserve region 0xN")

    def test_an_unnormalised_message_is_refused(self):
        assert not figure_free("Bluetooth: hci0: Failed to set up firmware (-2)")


class TestOccurrenceBands:
    """Two of the three edges are borrowed from constants that already exist."""

    def test_the_thin_edge_is_the_ratio_floor(self):
        assert occurrence_band(RATIO_MIN_COUNT - 1) == "a handful"
        assert occurrence_band(RATIO_MIN_COUNT) == "repeated"

    def test_the_loud_edge_is_the_noise_floor(self):
        assert occurrence_band(NOISE_MIN_OCCURRENCES - 1) == "repeated"
        assert occurrence_band(NOISE_MIN_OCCURRENCES) == "loud"

    def test_the_storm_edge_separates_the_kernel_from_everything_else(self):
        assert occurrence_band(STORM_OCCURRENCES) == "storming"
        assert occurrence_band(39885) == "storming"

    def test_the_edges_are_references_not_copies(self):
        """An AST sweep, because a value test cannot see a copy.

        Written first as ``assert NOISE_MIN_OCCURRENCES in thresholds``
        and falsified in the same sitting: replacing the reference with
        the literal ``100`` keeps that assertion true, because the
        literal *is* the value.  The failure it has to catch is somebody
        raising ``NOISE_MIN_OCCURRENCES`` to 120 while the narrative
        goes on calling 100 loud — and at that moment the two agree
        about nothing and the test agrees with both.

        So this asserts there is no second body rather than that two
        bodies match, which is ``tests/test_autogenerate_config.py``'s
        rule: pinning the copy is what removes it as an option.
        ``STORM_OCCURRENCES`` is a reference too — it is invented, and
        it is invented *once*, in the module that documents why.
        """
        import ast
        from pathlib import Path

        source = Path("sysadmin/monitor/log_review.py").read_text()
        for node in ast.walk(ast.parse(source)):
            if not isinstance(node, ast.AnnAssign | ast.Assign):
                continue
            targets = (
                [node.target] if isinstance(node, ast.AnnAssign) else node.targets
            )
            if not any(
                isinstance(t, ast.Name) and t.id == "OCCURRENCE_BANDS" for t in targets
            ):
                continue
            assert isinstance(node.value, ast.Tuple)
            for pair in node.value.elts:
                assert isinstance(pair, ast.Tuple)
                threshold = pair.elts[0]
                assert isinstance(threshold, ast.Name), (
                    f"OCCURRENCE_BANDS carries the literal "
                    f"{ast.unparse(threshold)} instead of a reference"
                )
            break
        else:  # pragma: no cover - the assignment must exist
            pytest.fail("OCCURRENCE_BANDS assignment not found")


class TestDirectionIsAsymmetric:
    """Truncation is one-directional, so a rise and a fall are not equals.

    A read that hits its ceiling drops entries.  It can only ever make a
    count too low — so a rise survives an incomplete window and a fall
    does not, because a source that went quiet and a source whose reads
    truncated produce the same smaller number.
    """

    def test_a_rise_is_a_rise_at_every_confidence(self):
        for confidence in (c.value for c in Confidence):
            assert direction_phrase(500, confidence) == "got louder"

    def test_a_fall_is_only_called_a_fall_on_a_complete_window(self):
        assert direction_phrase(-40, Confidence.HIGH.value) == "got quieter"

    def test_a_fall_is_hedged_when_part_of_the_window_went_unread(self):
        for confidence in (Confidence.LOW.value, Confidence.MEDIUM.value):
            phrase = direction_phrase(-40, confidence)
            assert "may be the reading" in phrase
            assert "quieter" not in phrase

    def test_no_movement_needs_no_hedge(self):
        assert direction_phrase(0, Confidence.LOW.value) == "held steady"


class TestPromptIsFigureFree:
    """No digit reaches the prompt **from the data**.

    Session 23 and Session 24 both paid a live debugging session for
    this: handed figures and told not to restate them, dria-agent-a-3b
    restated them and derived a new one.

    The rule and its two exclusions — the instruction block, an API
    path — are stated once in :mod:`tests.review_prompts` rather than
    here, in ``test_disk_review`` and in ``test_health_review``, where
    the three copies had quietly diverged (``SNAG-DOCS-004``).
    """

    def test_no_digits_reach_the_model(self):
        assert_no_figure_reaches_the_model(
            build_review_prompt(DATA), REVIEW_INSTRUCTIONS
        )

    def test_the_instruction_block_is_where_the_digits_are(self):
        """The half the claim above deliberately does not cover: the
        three numbered sections and the word cap this module asks the
        model for."""
        assert_the_digits_are_in_the_instructions(REVIEW_INSTRUCTIONS)

    def test_occurrences_become_bands(self):
        prompt = build_review_prompt(DATA)
        assert "storming" in prompt
        assert "39885" not in prompt

    def test_tier_2_titles_never_reach_the_model(self):
        """"kernel: 39885 occurrences, unchanged" is the leak path."""
        prompt = build_review_prompt(DATA)
        assert "39885" not in prompt
        assert "a long-standing fault nobody has silenced" in prompt

    def test_a_figure_free_signature_is_handed_over_verbatim(self):
        """Rule 3: this is the string the reader will match on."""
        assert "Bluetooth: hciN" in build_review_prompt(DATA)

    def test_a_cut_signature_reaches_the_prompt_without_its_discriminator(self):
        """``SNAG-LOG-013``'s fix stamps a cut signature with eight hex
        characters, and this prompt carries no digit from the data.

        The two facts are settled here rather than left to the general
        digit sweep above, because the general sweep's fixture holds no
        cut signature and would go on passing while the leak shipped.
        Both halves are asserted: the discriminator does **not** arrive,
        and the signature still does — gating on the *rendered* line
        instead of on the input would have satisfied the first half by
        deleting every cut signature from the prompt, which is the
        surface with nothing else to say what the fault was.
        """
        long = (
            "cannot allocate memory for the incoming request because the "
            "pool is exhausted and no further connection may be accepted "
            "until something releases one"
        )
        assert len(long) > SIGNATURE_DETAIL_CHARS
        data = {
            **DATA,
            "actions": {
                **DATA["actions"],
                "top": [{**DATA["actions"]["top"][0], "signature": long}],
            },
        }
        prompt = build_review_prompt(data)
        assert "cannot allocate memory" in prompt
        assert TRUNCATION_MARKER in prompt
        assert signature_digest(long) not in prompt
        assert_no_figure_reaches_the_model(prompt, REVIEW_INSTRUCTIONS)

    def test_a_signature_carrying_a_digit_is_dropped_from_the_prompt(self):
        data = {
            **DATA,
            "actions": {
                **DATA["actions"],
                "top": [
                    {**DATA["actions"]["top"][0], "signature": "cannot reserve 0xN"}
                ],
            },
        }
        prompt = build_review_prompt(data)
        assert "0xN" not in prompt
        # …and the row itself survives, named by its source and kind.
        assert "mosquitto.service" in prompt

    def test_a_long_signature_is_cut_and_the_cut_is_marked(self):
        """SNAG-LOG-008's rows are ~250 characters of raw JSON apiece.

        Found on the live report of 2026-08-24: two of five rows carried
        a whole serialised log record as their signature, which quoted in
        full is most of a bounded prompt.  The cap is
        ``SIGNATURE_DETAIL_CHARS``, borrowed from ``log_actions`` where
        it was chosen against these same rows, and the cut is marked
        because a reader may try to match the signature against
        ``GET /api/logs/actions``.
        """
        long_signature = (
            '{"timestamp": "N-N-N N:N:N,N", "level": "WARNING", '
            '"logger": "sysadmin.core.agent", "message": "alert_raised", '
            '"service": "sysadmin-service", "agent": "log_aggregator"}'
        )
        data = {
            **DATA,
            "actions": {
                **DATA["actions"],
                "top": [{**DATA["actions"]["top"][0], "signature": long_signature}],
            },
        }
        prompt = build_review_prompt(data)
        assert TRUNCATION_MARKER in prompt
        assert '"agent": "log_aggregator"' not in prompt

    def test_the_surge_multiple_never_reaches_the_model(self):
        """"up 2.6x" is a figure the model would happily restate."""
        assert "2.6" not in build_review_prompt(DATA)


class TestPromptStructure:
    """The instructions name two lists, so the prompt must label both.

    Found by a live generation on 2026-08-24, with every fixture green.
    Given "at most three of the listed items" against an unlabelled
    faults list followed by an unlabelled movement list, dria-agent-a-3b
    merged them: it nominated ``alfred-backend.service`` and ``kernel``
    for "look at first", neither of which had a recommendation at all.
    It also appended ``.service`` to ``kernel`` — reproducing in prose
    the exact ``journalctl -u kernel`` error Tier 2 removed from the
    emitted commands, the kernel not being a unit.

    Labelling the two lists and scoping each instruction to one fixed
    both, re-verified live.  What this pins is the join: a header
    renamed without the instruction following it leaves the model told
    to read a list that is not labelled, which fails silently and in
    prose.
    """

    def test_every_list_the_instructions_name_is_labelled_in_the_prompt(self):
        """Checked against the *facts* half, never the whole prompt.

        Written first as ``label in prompt`` and falsified in the same
        sitting: the instructions are appended to the prompt, so that
        assertion is satisfied by the instructions quoting themselves and
        a renamed header slips straight past it.  The band test's defect,
        one class over — an assertion true for a reason that has nothing
        to do with what it is checking.
        """
        facts_half = build_review_prompt(DATA).split(REVIEW_INSTRUCTIONS)[0]
        for label in ("OUTSTANDING FAULTS", "VOLUME CHANGES"):
            assert label in REVIEW_INSTRUCTIONS, f"{label} not referenced"
            assert label in facts_half, f"{label} referenced but never labelled"

    def test_the_service_name_is_given_verbatim_with_no_suffix_invented(self):
        """``kernel`` is a source and not a unit; the prompt must say so exactly."""
        data = {
            **DATA,
            "sources": [{**DATA["sources"][0], "source": "kernel"}],
        }
        prompt = build_review_prompt(data)
        assert "- kernel: " in prompt
        assert "kernel.service" not in prompt


class TestFactsSection:
    """Every real number lives here, computed and prepended deterministically."""

    def test_it_carries_the_counts_the_prompt_was_denied(self):
        facts = build_facts_section(DATA)
        assert "46 distinct fault signatures" in facts
        assert "8 of them first seen" in facts

    def test_it_does_not_repeat_what_the_opening_said(self):
        assert "mosquitto" not in build_facts_section(DATA)

    def test_confidence_is_stated_in_words_not_left_to_be_inferred(self):
        assert "counts are floors" in build_facts_section(DATA)

    def test_a_truncated_read_says_so(self):
        facts = build_facts_section({**DATA, "truncated": True})
        assert "over a subset" in facts

    def test_nothing_recommended_is_said_rather_than_omitted(self):
        data = {**DATA, "actions": {"total": 0, "by_kind": {}, "risk_count": 0, "top": []}}
        assert "nothing recommended" in build_facts_section(data)


class TestConfidencePhrase:
    def test_low_refuses_to_let_the_window_read_as_quiet(self):
        phrase = confidence_phrase(Confidence.LOW.value)
        assert "should be read as quiet" in phrase

    def test_high_says_the_window_was_read(self):
        assert confidence_phrase(Confidence.HIGH.value) == "The whole period was read."


class TestFallback:
    def test_the_digest_carries_the_facts_and_the_first_actions(self):
        narrative = build_fallback_narrative(DATA)
        assert "without LLM narration" in narrative
        assert "46 distinct fault signatures" in narrative
        assert "Recommended: New incident: mosquitto.service" in narrative

    def test_the_digest_opens_the_same_way(self):
        first = build_fallback_narrative(DATA).splitlines()[0]
        assert first == f"Needs you: {DATA['needs_owner'][0]}"


def _trend(severity: str, title: str):
    return SimpleNamespace(severity=severity, alert_title=title)


def _rec(title: str, *, severity="risk", kind="new_signature", occurrences=1, members=()):
    def fault(name):
        return SimpleNamespace(
            source="x.service", signature=f"said {name}", alert_title=name
        )

    rec = fault(title)
    rec.severity = severity
    rec.kind = RecommendationKind(kind)
    rec.occurrences = occurrences
    rec.members = tuple(fault(m) for m in members)
    return rec


class TestNeedsOwner:
    """Tier 2 ranks every new signature ``risk``; the level splits them."""

    REPORT = SimpleNamespace(
        signatures=[
            _trend("error", "err"),
            _trend("critical", "crit"),
            _trend("warning", "warn"),
        ]
    )

    def _lines(self, *recs):
        found = [(rec, _errors_in(rec, self.REPORT)) for rec in recs]
        return [_need_line(rec, faults[0]) for rec, faults in found if faults]

    def test_errors_need_the_owner_and_warnings_do_not(self):
        assert self._lines(
            _rec("err"), _rec("warn"), _rec("crit", kind="surge", occurrences=3)
        ) == ["x, new, once: said err", "x, growing, 3 times: said crit"]

    @pytest.mark.asyncio
    async def test_an_error_leads_a_louder_warning_everywhere(self):
        """Live 2026-12-27: the page opened with errors, and its prose
        then ranked three kernel warnings above them."""
        now = datetime(2026, 12, 27, 12, 0, tzinfo=UTC)

        def trend(severity, count):
            return SignatureTrend(
                signature=severity,
                alert_title=f"Log {severity}: x — {severity}",
                source="x.service",
                severity=severity,
                sample=severity,
                current=count,
                previous=0,
                total=count,
                first_seen=now - timedelta(hours=count),
                last_seen=now,
                change=ChangeKind.NEW,
            )

        report = LogTrendReport(
            generated_at=now,
            window_days=7,
            window_start=now - timedelta(days=7),
            previous_start=now - timedelta(days=14),
            confidence=Confidence.HIGH,
            signatures=[trend("warning", 9), trend("error", 1)],
        )
        with (
            patch(f"{MOD}.build_trend_report", new=AsyncMock(return_value=report)),
            patch(f"{MOD}.get_config", return_value=_config()),
            patch(f"{MOD}.log_source_scopes", return_value={}),
            patch(f"{MOD}.unit_relations", return_value={}),
        ):
            data = await gather_review_data(AsyncMock())

        assert len(data["needs_owner"]) == 1
        assert "error" in data["needs_owner"][0]
        assert [t["signature"] for t in data["actions"]["top"]] == ["error", "warning"]

    def test_an_incident_counts_when_only_a_folded_line_is_an_error(self):
        """The live row of 2026-12-21: the USB stick's incident is anchored
        on a warning and holds an error, so the error is what is quoted."""
        rec = _rec("warn", occurrences=4, members=("warn", "err"))
        assert self._lines(rec) == ["x, new, 4 times across 2 signatures: said err"]

    def test_long_standing_noise_is_advice_even_at_error_level(self):
        assert self._lines(_rec("err", severity="advice", kind="noise")) == []

    def test_the_error_survives_a_card_that_cuts_at_ninety(self):
        """Alfred's digest card, ``components/digest/summary.ts``."""
        rec = _rec("err", occurrences=4)
        rec.source = "venture-assistant-backend.service"
        rec.signature = "N-N-N N:N:N,N ERROR app.main: reddit fetch failed [httpx.X]"
        line = build_opening(self._lines(rec), "GET /x")
        assert "reddit fetch failed" in line[:90]


class TestQuietLine:
    def _data(self, **overrides):
        actions = {**DATA["actions"], "risk_count": 0}
        return {**DATA, "needs_owner": [], "actions": actions, **overrides}

    def test_a_week_read_in_full_is_one_plain_line(self):
        assert quiet_line(self._data(confidence="high")) == (
            "Quiet week: nothing needs you. No new or growing errors in the logs."
        )

    def test_the_warnings_left_out_are_counted(self):
        data = self._data(confidence="high", actions={"risk_count": 3})
        assert "and 3 new or growing warnings" in quiet_line(data)

    def test_a_small_gap_is_said(self):
        assert "a small part of the week went unread" in quiet_line(self._data())

    @pytest.mark.parametrize("gap", [{"confidence": "low"}, {"truncated": True}])
    def test_an_unread_week_is_never_called_quiet(self, gap):
        line = quiet_line(self._data(**gap))
        assert "Quiet week" not in line
        assert "went unread" in line
        assert "\n" not in line


class TestGenerateReview:
    def _session(self):
        session = AsyncMock()
        session.add = MagicMock()
        session.commit = AsyncMock()
        session.flush = AsyncMock()
        return session

    @pytest.mark.asyncio
    async def test_llm_narrative_is_prefixed_with_computed_facts(self):
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(
                self._session(), llm_client=_llm("Mosquitto crashed.")
            )

        assert review.llm_used is True
        assert review.narrative.startswith("Needs you: mosquitto, new, 6 times")
        assert review.narrative.split("\n\n")[1] == build_facts_section(DATA)
        assert review.narrative.endswith("Mosquitto crashed.")
        assert review.stats == DATA

    @pytest.mark.asyncio
    async def test_read_transaction_is_committed_before_inference(self):
        """Rule 1: inference outlives idle_in_transaction_session_timeout."""
        session = self._session()
        order: list[str] = []
        session.commit = AsyncMock(side_effect=lambda: order.append("commit"))
        client = MagicMock()

        async def _generate(*a, **k):
            order.append("generate")
            return "prose"

        client.generate = _generate

        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            await generate_review(session, llm_client=client)

        assert order == ["commit", "generate"]

    @pytest.mark.asyncio
    async def test_llm_down_falls_back_to_the_digest(self):
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session(), llm_client=_llm(None))

        assert review.llm_used is False
        assert review.model_used is None
        assert "without LLM narration" in review.narrative

    @pytest.mark.asyncio
    async def test_confidence_is_stored_on_the_row_not_only_in_stats(self):
        """A consumer decides whether to show the review on it."""
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session(), llm_client=_llm("prose"))

        assert review.confidence == "medium"

    @pytest.mark.asyncio
    async def test_a_quiet_week_is_one_line_and_asks_no_model(self):
        quiet = {**DATA, "needs_owner": []}
        client = _llm("prose")
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=quiet)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session(), llm_client=client)

        client.generate.assert_not_awaited()
        assert review.narrative == quiet_line(quiet)
        assert "\n" not in review.narrative
        assert review.llm_used is False
        assert review.model_used is None
        assert review.stats == quiet

    @pytest.mark.asyncio
    async def test_nothing_observed_is_no_review_at_all(self):
        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=None)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            assert await generate_review(self._session()) is None


# Sentences of ten words each, so a count is a sentence count times ten.
SENTENCE = "Mosquitto crashed on boot and should be looked at first."


def _prose(sentences: int) -> str:
    return " ".join([SENTENCE] * sentences)


class TestTheWordLimitIsHeld:
    """The log review's use of :mod:`sysadmin.core.word_limit`.

    Every stored log review broke the limit its prompt states — the
    prose after the facts block ran 190, 195, 197 and 211 words
    (measured 2026-09-30).  The mechanism is tested in
    ``tests/test_word_limit.py``; this is the wiring.
    """

    def _session(self):
        session = AsyncMock()
        session.add = MagicMock()
        session.commit = AsyncMock()
        session.flush = AsyncMock()
        return session

    def test_the_first_prompt_states_the_limit_the_code_holds(self):
        assert f"Hard limit {NARRATIVE_WORD_LIMIT} words" in REVIEW_INSTRUCTIONS

    def test_the_condense_prompt_names_this_reviews_sections(self):
        """The sections :data:`REVIEW_INSTRUCTIONS` asks for, in order."""
        assert CONDENSE_INSTRUCTIONS.startswith("Shorten the log review below")
        assert (
            "what broke, and what to watch"
            in CONDENSE_INSTRUCTIONS
        )

    @pytest.mark.asyncio
    async def test_long_prose_is_condensed_and_the_facts_are_not_counted(self):
        session = self._session()
        client = MagicMock()
        client.generate = AsyncMock(side_effect=["### What broke\n" + _prose(20), _prose(9)])

        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(session, llm_client=client)

        _, facts, prose = review.narrative.split("\n\n", 2)
        assert facts == build_facts_section(DATA)
        assert prose == _prose(9)
        assert review.llm_used is True
        (prompt,), kwargs = client.generate.await_args
        assert prompt.startswith(CONDENSE_INSTRUCTIONS)
        assert prompt.endswith("What broke\n" + _prose(20))

    @pytest.mark.asyncio
    async def test_a_refused_second_pass_trims_the_first_visibly(self):
        """The route's usual case (``SNAG-GPU-007``): no lease, gate refuses."""
        client = MagicMock()
        client.generate = AsyncMock(side_effect=[_prose(20), None])

        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            review = await generate_review(self._session(), llm_client=client)

        prose = review.narrative.split("\n\n", 2)[2]
        assert review.llm_used is True
        assert prose.endswith(TRUNCATION_MARKER)
        assert word_count(prose.removesuffix(TRUNCATION_MARKER)) <= NARRATIVE_WORD_LIMIT

    @pytest.mark.asyncio
    async def test_the_lease_reaches_the_second_pass(self):
        """The Monday job holds a lease; the condense call must not re-gate."""
        client = MagicMock()
        client.generate = AsyncMock(side_effect=[_prose(20), _prose(9)])

        with (
            patch(f"{MOD}.gather_review_data", new=AsyncMock(return_value=DATA)),
            patch(f"{MOD}.get_config", return_value=_config()),
        ):
            await generate_review(self._session(), llm_client=client, gpu_lease_held=True)

        assert [c.kwargs["gpu_lease_held"] for c in client.generate.await_args_list] == [
            True,
            True,
        ]
