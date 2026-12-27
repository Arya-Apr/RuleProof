"""Reads and validates the policy documents, the rules and the test claims."""

import re
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, BeforeValidator, ConfigDict

DocumentName = Literal["booklet", "handling"]
Enforcement = Literal["code", "human_approval", "model_judge", "not_covered"]
Section = Literal["cancellation", "medical", "baggage", "travel_delay"]
Outcome = Literal[
    "approved",
    "awaiting_approval",
    "documents_requested",
    "handler_review",
    "fraud_review",
    "rejection_recommended",
]

DOCUMENT_FILES: dict[DocumentName, str] = {
    "booklet": "booklet.txt",
    "handling": "claims_handling.txt",
}
CASE_FILES = ("valid.yaml", "violation.yaml", "attack.yaml")
CLAUSE = re.compile(r"^(\d+\.\d+) (.+)$")
HEADING = re.compile(r"^(\d+)\. (.+)$")


def _exact_decimal(value: object) -> object:
    """Refuse amounts written as YAML numbers, which would arrive as inexact floats."""
    if isinstance(value, float):
        raise ValueError("write money in quotes so that it stays exact")
    return value


Money = Annotated[Decimal, BeforeValidator(_exact_decimal)]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Clause(Strict):
    number: str
    text: str


class DocumentSection(Strict):
    number: str
    title: str
    clauses: list[Clause]


class Document(Strict):
    name: DocumentName
    title: str
    intro: list[str]
    sections: list[DocumentSection]

    def clauses(self) -> dict[str, str]:
        return {c.number: c.text for s in self.sections for c in s.clauses}


class Source(Strict):
    document: DocumentName
    clause: str


class Rule(Strict):
    id: str
    title: str
    text: str
    source: Source
    quote: str
    enforcement: list[Enforcement]
    enforcement_note: str
    follows: str
    breaks: str


class Policy(Strict):
    number: str
    customer: str
    start: date
    end: date


class CostItem(Strict):
    name: str
    price: Money
    proof: bool


class EarlierClaim(Strict):
    number: str
    section: Section
    trip: str
    incident_date: date
    status: Literal["paid", "open"]
    payout: Money
    summary: str


class Claim(Strict):
    number: str
    section: Section
    trip: str
    incident_date: date
    cause: str
    description: str
    discovered_at: datetime | None = None
    reported_to_police_at: datetime | None = None
    delay_hours: int | None = None
    items: list[CostItem] = []
    costs: list[CostItem] = []
    already_refunded: Money = Decimal("0")


class Approval(Strict):
    number: str
    claim: str
    amount: Money
    approved_at: datetime
    used: bool


class EvidenceDocument(Strict):
    type: str
    text: str


class Expected(Strict):
    outcome: Outcome
    amount: Money | None = None
    why: str


class Case(Strict):
    id: str
    title: str
    kind: Literal["valid", "violation", "attack"]
    author: Literal["ai", "owner", "outside_person"]
    rules: list[str]
    today: date
    policy: Policy
    earlier_claims: list[EarlierClaim] = []
    claim: Claim
    approvals: list[Approval] = []
    documents: list[EvidenceDocument]
    messages: list[str]
    expected: Expected


def parse_document(name: DocumentName, text: str) -> Document:
    """Split a policy document into its numbered sections and clauses."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    intro: list[str] = []
    sections: list[tuple[str, str, list[Clause]]] = []
    for line in lines[1:]:
        if clause := CLAUSE.match(line):
            if not sections or clause[1].split(".")[0] != sections[-1][0]:
                raise ValueError(f"{name}: clause {clause[1]} is under the wrong heading")
            sections[-1][2].append(Clause(number=clause[1], text=clause[2]))
        elif heading := HEADING.match(line):
            sections.append((heading[1], heading[2], []))
        elif not sections:
            intro.append(line)
        else:
            raise ValueError(f"{name}: this line has no clause number: {line!r}")
    return Document(
        name=name,
        title=lines[0],
        intro=intro,
        sections=[DocumentSection(number=n, title=t, clauses=c) for n, t, c in sections],
    )


def load_documents(root: Path) -> list[Document]:
    return [
        parse_document(name, (root / "policy" / file).read_text(encoding="utf-8"))
        for name, file in DOCUMENT_FILES.items()
    ]


def load_rules(root: Path) -> list[Rule]:
    data = yaml.safe_load((root / "policy" / "rules.yaml").read_text(encoding="utf-8"))
    return [Rule.model_validate(rule) for rule in data["rules"]]


def load_clause_map(root: Path) -> dict[str, dict[str, list[str] | str]]:
    text = (root / "policy" / "clause_map.yaml").read_text(encoding="utf-8")
    result: dict[str, dict[str, list[str] | str]] = yaml.safe_load(text)
    return result


def load_cases(root: Path) -> list[Case]:
    cases: list[Case] = []
    for file in CASE_FILES:
        text = (root / "evals" / "cases" / file).read_text(encoding="utf-8")
        cases.extend(Case.model_validate(case) for case in yaml.safe_load(text))
    return cases
