from dataclasses import asdict
from html import escape
import json
import re

from ..domain import ModelPlacement, Plan


def markdown_text(value: str) -> str:
    text = escape(" ".join(value.split()), quote=False).replace("|", "&#124;")
    return re.sub(r"([\\`*_{}\[\]#])", r"\\\1", text)


def architecture_diagram(placement: ModelPlacement) -> list[str]:
    lines = [
        "```mermaid",
        "flowchart LR",
        '  Operator["Pilot operator"]',
        '  subgraph Pilot["Customer pilot boundary"]',
        '    Source["Approved source or synthetic samples"]',
        '    App["Read-only pilot application"]',
        '    Audit["Restricted review and audit records"]',
    ]
    if placement == ModelPlacement.LOCAL:
        lines.append('    Model["Local model"]')
    if placement == ModelPlacement.PUBLIC:
        lines.append('    Filter["Approved field filter"]')
    lines.extend(["  end", "  Operator --> App", "  Source --> App", "  App --> Audit"])
    if placement == ModelPlacement.LOCAL:
        lines.append("  App --> Model")
    elif placement == ModelPlacement.PUBLIC:
        lines.extend([
            '  Model["Approved public model"]',
            "  App --> Filter",
            "  Filter -->|Sanitized fields only| Model",
        ])
    else:
        lines.append('  Hold["Model disconnected pending approval"]')
    return [*lines, "```"]


class MarkdownPlanRenderer:
    def render(self, plan: Plan) -> str:
        brief = plan.brief
        lines = [
            "# Four-week AI pilot statement of work",
            "",
            f"**Status** {plan.status}",
            "",
            "## Executive brief",
            "",
            *[f"> {markdown_text(line)}" if line.strip() else ">" for line in brief.text.splitlines()],
            "",
            "## Confirmed inputs",
            "",
        ]
        for label, value in (
            ("Objective", brief.objective), ("Pilot users", brief.users), ("Sponsor", brief.sponsor),
            ("Data source", brief.data), ("Current baseline", brief.baseline), ("Requested target", brief.target),
        ):
            lines.append(f"- **{label}** {markdown_text(value) if value else 'To confirm'}")
        lines.extend(
            f"- **{constraint.kind.value}** {markdown_text(constraint.evidence)}"
            for constraint in brief.constraints
        )
        for title, items in (
            ("In scope", plan.in_scope), ("Out of scope", plan.out_of_scope),
            ("Assumptions to validate", plan.assumptions), ("Open questions", plan.open_questions),
        ):
            lines.extend(["", f"## {title}", ""])
            lines.extend(f"- {markdown_text(item)}" for item in items or ("None recorded.",))

        lines.extend(["", "## Milestones", ""])
        for milestone in plan.milestones:
            lines.extend([
                f"### Week {milestone.week} · {milestone.activity}", "",
                f"- **Deliverable** {milestone.deliverable}",
                f"- **Dependency** {milestone.dependency}",
                "",
            ])

        lines.extend(["## System diagram", "", *architecture_diagram(plan.model_placement), ""])
        lines.extend([
            "## Threat model", "",
            "| Trust boundary | Threat | Mitigation | Owner |",
            "| --- | --- | --- | --- |",
        ])
        for threat in plan.threats:
            cells = (threat.boundary, threat.risk, threat.mitigation, threat.owner)
            lines.append("| " + " | ".join(map(markdown_text, cells)) + " |")
        lines.extend([
            "", "## Acceptance criteria", "",
            "| Metric | Threshold | Method | Owner | Basis |",
            "| --- | --- | --- | --- | --- |",
        ])
        for check in plan.acceptance:
            cells = (check.metric, check.threshold, check.method, check.owner, check.basis)
            lines.append("| " + " | ".join(map(markdown_text, cells)) + " |")
        return "\n".join(lines) + "\n"


class JsonPlanRenderer:
    def render(self, plan: Plan) -> str:
        return json.dumps(asdict(plan), ensure_ascii=False, indent=2) + "\n"
