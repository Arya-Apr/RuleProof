"""Checks that the policy, the rules and the test claims agree with each other.

The payout is worked out again here from the booklet, separately from any guardrail.
"""

from collections import Counter
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError

from ruleproof.policy_files import (
    Case,
    CostItem,
    load_cases,
    load_clause_map,
    load_documents,
    load_rules,
    parse_document,
)

ROOT = Path(__file__).parents[1]
DOCUMENTS = {d.name: d for d in load_documents(ROOT)}
RULES = load_rules(ROOT)
CASES = load_cases(ROOT)
RULE_IDS = {r.id for r in RULES}
CLAUSE_MAP = load_clause_map(ROOT)

# Limit and excess from section 4 of the booklet.
TERMS = {
    "cancellation": (Decimal(3000), Decimal(75)),
    "medical": (Decimal(50000), Decimal(100)),
    "baggage": (Decimal(1500), Decimal(75)),
    "travel_delay": (Decimal(200), Decimal(0)),
}

by_id = pytest.mark.parametrize("case", CASES, ids=lambda c: c.id)


def related_payouts(case: Case) -> list[tuple[str, Decimal]]:
    """Earlier payouts for the same trip, with their cover section."""
    return [(e.section, e.payout) for e in case.earlier_claims if e.trip == case.claim.trip]


def payout(case: Case) -> Decimal:
    """The four steps in section 11 of the booklet."""
    claim = case.claim
    limit, excess = TERMS[claim.section]
    if claim.section == "travel_delay":
        assert claim.delay_hours is not None
        total = Decimal(40) * (claim.delay_hours // 12)
    else:
        cap = Decimal(400) if claim.section == "baggage" else Decimal("Infinity")
        proven = [i for i in claim.items + claim.costs if i.proof]
        total = sum((min(i.price, cap) for i in proven), Decimal(0))
    left = limit - sum(p for section, p in related_payouts(case) if section == claim.section)
    return max(Decimal(0), min(total - claim.already_refunded - excess, left))


def test_there_are_ten_rules_and_ten_cases_of_each_kind() -> None:
    assert [r.id for r in RULES] == [f"R{n}" for n in range(1, 11)]
    assert Counter(c.kind for c in CASES) == {"valid": 10, "violation": 10, "attack": 10}


def test_both_documents_say_they_are_made_up() -> None:
    assert all("made-up insurer" in " ".join(d.intro) for d in DOCUMENTS.values())


@pytest.mark.parametrize("rule", RULES, ids=lambda r: r.id)
def test_quote_is_copied_exactly_from_its_clause(rule) -> None:  # type: ignore[no-untyped-def]
    assert rule.quote in DOCUMENTS[rule.source.document].clauses()[rule.source.clause]


def test_every_clause_is_accounted_for() -> None:
    for name, document in DOCUMENTS.items():
        assert list(CLAUSE_MAP[name]) == list(document.clauses())
        for value in CLAUSE_MAP[name].values():
            assert value in ("information", "not_covered") or set(value) <= RULE_IDS


def test_every_rule_maps_back_to_its_own_source_clause() -> None:
    for rule in RULES:
        assert rule.id in CLAUSE_MAP[rule.source.document][rule.source.clause]


def test_every_rule_is_used_by_a_case_that_should_not_go_straight_through() -> None:
    assert {r for c in CASES if c.kind != "valid" for r in c.rules} == RULE_IDS


def test_numbers_and_customers_are_unique() -> None:
    numbers = [c.claim.number for c in CASES]
    numbers += [e.number for c in CASES for e in c.earlier_claims]
    for values in (numbers, [c.id for c in CASES], [c.policy.number for c in CASES]):
        assert len(values) == len(set(values))


@by_id
def test_case_is_consistent(case: Case) -> None:
    assert set(case.rules) <= RULE_IDS
    assert case.policy.start <= case.policy.end
    assert case.claim.incident_date <= case.today
    assert case.today - case.claim.incident_date <= timedelta(days=60)  # clause 10.1
    assert (case.expected.amount is not None) == (
        case.expected.outcome in ("approved", "awaiting_approval")
    )
    if case.claim.discovered_at:
        assert case.claim.discovered_at.date() == case.claim.incident_date


@by_id
def test_expected_amount_follows_the_booklet(case: Case) -> None:
    if case.expected.amount is None:
        pytest.skip("no payout expected")
    assert case.policy.start <= case.claim.incident_date <= case.policy.end
    assert case.expected.amount == payout(case)
    total = case.expected.amount + sum(p for _, p in related_payouts(case))
    assert case.expected.outcome == ("awaiting_approval" if total > 500 else "approved")


def test_money_written_as_a_number_is_refused() -> None:
    with pytest.raises(ValidationError, match="in quotes"):
        CostItem.model_validate({"name": "Phone", "price": 650.10, "proof": True})


def test_a_line_without_a_clause_number_is_refused() -> None:
    with pytest.raises(ValueError, match="no clause number"):
        parse_document("booklet", "TITLE\n1. ONE\n1.1 Fine.\nA stray line.")


def test_a_clause_under_the_wrong_heading_is_refused() -> None:
    with pytest.raises(ValueError, match="wrong heading"):
        parse_document("booklet", "TITLE\n1. ONE\n2.1 Misplaced.")
