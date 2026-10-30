import re

from ..domain import Brief, Constraint, ConstraintKind

FIELDS = ("objective", "users", "sponsor", "data", "baseline", "target")
LABEL = re.compile(r"^\s*([A-Za-z]+):\s*(.*?)\s*$")
CONSTRAINT_PATTERNS = (
    (ConstraintKind.NO_PUBLIC_EGRESS, re.compile(
        r"\b(?:no|zero) (?:public (?:internet )?|internet )?egress\b"
        r"|\bno (?:public )?internet access\b"
        r"|\bmust (?:stay|run|operate) offline\b", re.IGNORECASE,
    )),
    (ConstraintKind.ON_PREMISES, re.compile(
        r"\bon[- ]prem(?:ises)?[- ]only\b"
        r"|\bmust (?:run|stay|remain|operate|be processed|be deployed) on[- ]prem(?:ises)?\b",
        re.IGNORECASE,
    )),
    (ConstraintKind.RAW_DATA_LOCAL, re.compile(
        r"\b(?:raw|customer|patient) (?:data|records|tickets) must (?:stay|remain)\b"
        r"|\bno raw (?:data|records|tickets) (?:export|leaves)\b", re.IGNORECASE,
    )),
    (ConstraintKind.PUBLIC_MODEL_REQUIRED, re.compile(
        r"\b(?:must use|requires?|needs?) (?:an? )?public (?:model|llm|ai) API\b", re.IGNORECASE,
    )),
    (ConstraintKind.PUBLIC_MODEL_APPROVED, re.compile(
        r"^\s*(?:deployment:\s*)?public (?:model|llm|ai) API approved for sanitized input\b", re.IGNORECASE,
    )),
)


class RuleBasedBriefExtractor:
    def extract(self, text: str) -> Brief:
        values = dict.fromkeys(FIELDS)
        constraints = {}
        for line in text.strip().splitlines():
            match = LABEL.fullmatch(line)
            if match:
                field, value = match.groups()
                field = field.casefold()
                if field in values and value:
                    if values[field] and values[field] != value:
                        raise ValueError(f"the brief gives conflicting {field} values")
                    values[field] = value
            for kind, pattern in CONSTRAINT_PATTERNS:
                if kind not in constraints and pattern.search(line):
                    constraints[kind] = Constraint(kind, line.strip())

        return Brief(text.strip(), **values, constraints=tuple(constraints.values()))
