# Automated Architecture Scoper

Build a tool that turns an executive AI request into a four-week statement of work with a system diagram, threat model, and acceptance metrics.

- Capture the business objective, stakeholders, data sources, deployment constraints, and existing baseline. Make open questions and assumptions visible.
- Produce weekly milestones, deliverables, dependencies, and scope boundaries. Describe trust boundaries and threats, assign mitigation owners, and define measurable acceptance checks.
- Demonstrate a vague brief and a brief with hard constraints. Verify the resulting plan preserves confirmed constraints and flags missing information.

## Required architecture

Use hexagonal architecture (ports and adapters). Keep policy in the domain and coordinate use cases in the application. Keep external I/O in adapters. Dependencies point toward the domain.

Model requirements, assumptions, milestones, threats, and acceptance metrics as structured data. Keep plan validation in the core. Bind model-backed extraction and output rendering behind separate ports so the scoping use case can be exercised with fixtures.

## Test data

Write three fictional executive briefs covering a vague request, a deployment with a hard data boundary, and a request with conflicting goals. Use the public procurement guidance to shape the evaluation rubric for users, constraints, deliverables, and acceptance criteria. [GOV.UK digital procurement guidance](https://www.gov.uk/guidance/digital-outcomes-and-specialists-buyers-guide)

## Repository demos

Use synthetic fixtures. Keep credentials and customer data out of version control. Record which checks ran and which integrations require a live environment.
