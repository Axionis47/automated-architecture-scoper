# Automated Architecture Scoper

Turn an executive request into a draft four-week AI pilot statement of work. A forward-deployed engineer can bring the plan to a business sponsor and security lead to confirm the workflow, data boundaries, milestones, and acceptance criteria before committing delivery.

## Why it matters now

The customer team needs a measurable pilot brief before it can approve delivery. A vague request can leave the sponsor, data owner, and delivery team working from different assumptions. The UK Government's digital procurement guide asks buyers to prepare draft requirements, publish them, and evaluate proposals against their needs. In the warehouse fixture, an explicit network boundary reaches the architecture diagram and the threat model, while the business target appears in the acceptance checks. [GOV.UK digital procurement guidance](https://www.gov.uk/guidance/digital-outcomes-and-specialists-buyers-guide)

## Run locally

Use Python 3.10 or later. The project has no package installation, service, API key, or network requirement.

```sh
python3 -m scoper fixtures/vague.txt
python3 -m scoper fixtures/warehouse.txt > warehouse-sow.md
python3 -m scoper fixtures/conflict.txt --format json
python3 verify.py
```

The warehouse brief yields **Ready for review**, a proposed local model, and a customer target of **at most eight minutes per exception**, with a reported baseline of twelve minutes. It includes a Mermaid flowchart in the Markdown output. The vague brief yields **Needs discovery** with the missing baseline shown as an open question. The conflicting brief yields **Blocked on deployment conflict** and a diagram with the model disconnected. A blocked brief still yields a document for review. An empty brief returns exit code 2 and leaves standard output empty.

Pass your own UTF-8 file or pipe text with `python3 -m scoper -`. For structured intake, add one fact per line using `Objective:`, `Users:`, `Sponsor:`, `Data:`, `Baseline:`, and `Target:`. Ordinary prose is preserved in the output. The extractor recognizes specific phrases for offline deployment, on-premises processing, raw-data restrictions, and public model APIs. State hard requirements explicitly, for example, “Processing must stay on premises with no public internet egress.”

## Follow the code

1. [`__main__.py`](scoper/__main__.py) loads the input and wires the extractor and renderer to [`ScopeArchitecture.run`](scoper/application.py).
2. [`RuleBasedBriefExtractor.extract`](scoper/adapters/extract.py) captures labeled facts and preserves the source line for each recognized hard constraint.
3. [`build_plan`](scoper/domain.py) applies scope and deployment rules to the typed brief. A public API requirement paired with a public-egress ban freezes the model connection and makes the sponsor resolve the conflict.
4. [`MarkdownPlanRenderer.render`](scoper/adapters/render.py) generates milestones, the architecture diagram, a threat model with control owners, and measurable acceptance criteria. [`JsonPlanRenderer`](scoper/adapters/render.py) exposes the same plan as structured data.

## Engineering decisions

Keep model placement rules in the domain. A public model requirement conflicts with a ban on public internet access. Optional permission to use a public model leaves local placement available. The CLI tests check both cases.

## Adjacent use cases

An HR team could scope an internal policy search pilot. Reuse constraint tracking and the four-week plan. Add HR access rules and target queries that test restricted document access.

## Verification and limits

`python3 verify.py` exercises the CLI on all three fictional briefs and covers the empty-input failure path. It verifies that hard boundaries and a numerical target survive planning, that a conflict keeps the model disconnected, that an optional public model preserves a local path, and that an unknown baseline stays unknown. The offline, rule-based extractor captures supported phrases and labels. Reviewing nuanced prose, accepting the SOW, and approving the architecture remain with the customer team.

## Project record

The local implementation was first verified on November 25, 2026. The initial commit uses October 30, 2026 as a retrospective portfolio date.
