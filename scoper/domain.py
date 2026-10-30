from dataclasses import dataclass
from enum import Enum
import re

NUMERIC_TARGET = re.compile(
    r"\bzero\b|\b\d+(?:[.,]\d+)?\s*(?:%|seconds?\b|minutes?\b|hours?\b|days?\b|cases?\b|"
    r"errors?\b|requests?\b|records?\b|items?\b|tickets?\b)",
    re.IGNORECASE,
)


class ConstraintKind(str, Enum):
    NO_PUBLIC_EGRESS = "No public internet egress"
    ON_PREMISES = "On-premises processing"
    RAW_DATA_LOCAL = "Raw data remains in the customer boundary"
    PUBLIC_MODEL_REQUIRED = "Public model API required"
    PUBLIC_MODEL_APPROVED = "Public model API approved for sanitized input"


class ModelPlacement(str, Enum):
    LOCAL = "Local model"
    PUBLIC = "Approved public model"
    HELD = "Model connection on hold"


@dataclass(frozen=True)
class Constraint:
    kind: ConstraintKind
    evidence: str


@dataclass(frozen=True)
class Brief:
    text: str
    objective: str | None
    users: str | None
    sponsor: str | None
    data: str | None
    baseline: str | None
    target: str | None
    constraints: tuple[Constraint, ...]


@dataclass(frozen=True)
class Milestone:
    week: int
    activity: str
    deliverable: str
    dependency: str


@dataclass(frozen=True)
class Threat:
    boundary: str
    risk: str
    mitigation: str
    owner: str


@dataclass(frozen=True)
class AcceptanceCheck:
    metric: str
    threshold: str
    method: str
    owner: str
    basis: str


@dataclass(frozen=True)
class Plan:
    brief: Brief
    status: str
    model_placement: ModelPlacement
    in_scope: tuple[str, ...]
    out_of_scope: tuple[str, ...]
    assumptions: tuple[str, ...]
    open_questions: tuple[str, ...]
    milestones: tuple[Milestone, ...]
    threats: tuple[Threat, ...]
    acceptance: tuple[AcceptanceCheck, ...]


def build_plan(brief: Brief) -> Plan:
    constraints = {constraint.kind for constraint in brief.constraints}
    public_required = ConstraintKind.PUBLIC_MODEL_REQUIRED in constraints
    public_approved = ConstraintKind.PUBLIC_MODEL_APPROVED in constraints
    public_prohibited = bool(constraints & {ConstraintKind.NO_PUBLIC_EGRESS, ConstraintKind.ON_PREMISES})
    conflict = public_prohibited and public_required
    needs_approval = public_required and not public_approved

    questions = [
        question
        for value, question in (
            (brief.objective, "Which single workflow and business outcome should the pilot address?"),
            (brief.users, "Which operators will review the pilot outputs?"),
            (brief.sponsor, "Who owns the workflow and signs off on the pilot?"),
            (brief.data, "What source can the data owner approve for evaluation?"),
            (brief.baseline, "What is the current effort, error rate, or turnaround time?"),
        )
        if not value
    ]
    measurable_target = brief.target if brief.target and NUMERIC_TARGET.search(brief.target) else None
    if not measurable_target:
        questions.append("Which numerical target and measurement method will the sponsor approve?")
    if conflict:
        questions.append("The public model conflicts with the deployment boundary. Which requirement will the sponsor revise?")
    elif needs_approval:
        questions.append("Which public endpoint and sanitized fields will the security owner approve?")

    placement = ModelPlacement.LOCAL
    if conflict or needs_approval:
        placement = ModelPlacement.HELD
    elif public_approved and not public_prohibited:
        placement = ModelPlacement.PUBLIC

    status = "Needs discovery" if questions else "Ready for review"
    if conflict:
        status = "Blocked on deployment conflict"
    sponsor = brief.sponsor or "Business sponsor (name pending)"
    model_dependency = (
        "Customer decision and security approval required before connecting a model."
        if placement == ModelPlacement.HELD
        else "Week 1 scope and security decisions approved."
    )
    milestones = (
        Milestone(1, "Define the workflow and evaluation set", "Signed scope, approved data sample, and measured baseline", "Sponsor and data owner participate."),
        Milestone(2, "Build a read-only prototype", "Runnable prototype and boundary diagram", model_dependency),
        Milestone(3, "Run evaluation and threat checks", "Case-level metrics, failure review, and control evidence", "Approved sample and working week 2 prototype."),
        Milestone(4, "Review evidence and hand off", "Evaluation report, runbook, and recorded go/no-go decision", "Sponsor and security owner review week 3 results."),
    )
    model_boundary = (
        "Send only approved sanitized fields and verify outbound traffic against the endpoint allowlist."
        if placement == ModelPlacement.PUBLIC
        else "Keep inference local or disconnected. Verify zero public egress with network logs."
    )
    threats = (
        Threat("Data source to pilot", "Sensitive data enters the wrong environment", model_boundary, "Security owner"),
        Threat("Untrusted input to model", "Content misdirects the model", "Isolate instructions from source text and test that output stays within the allowed response format.", "Delivery engineer"),
        Threat("Pilot to reviewer", "Reviewers trust incorrect output", "Require human review, record uncertain cases, and score against approved examples.", "Workflow owner"),
        Threat("Pilot to audit storage", "Sensitive fields leak into diagnostic records", "Log approved metadata and check access and retention before using live data.", "Platform owner"),
    )
    acceptance = (
        AcceptanceCheck(
            "Workflow outcome", measurable_target or "Numeric threshold pending sponsor approval",
            "Compare the pilot to the recorded baseline on an agreed holdout sample.", sponsor,
            "Customer target" if measurable_target else "Open decision",
        ),
        AcceptanceCheck(
            "Unapproved outbound requests", "0",
            "Review network logs during the staged pilot and test denied destinations.", "Security owner", "Proposed pilot gate",
        ),
        AcceptanceCheck(
            "Changes to customer systems of record", "0",
            "Compare pre-run and post-run records for the chosen test cases.", "Delivery engineer", "Proposed pilot gate",
        ),
    )
    return Plan(
        brief, status, placement,
        ("One workflow for a defined pilot group.", "A read-only prototype, evaluation set, and operational handoff."),
        ("Production rollout and autonomous writes.", "Use of data or external services outside approved boundaries."),
        ("Start with synthetic inputs until the data owner approves a representative sample.",),
        tuple(questions), milestones, threats, acceptance,
    )
