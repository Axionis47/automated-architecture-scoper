from dataclasses import dataclass
from typing import Protocol

from .domain import Brief, Plan, build_plan


class BriefExtractor(Protocol):
    def extract(self, text: str) -> Brief: ...


class PlanRenderer(Protocol):
    def render(self, plan: Plan) -> str: ...


@dataclass(frozen=True)
class ScopeArchitecture:
    extractor: BriefExtractor
    renderer: PlanRenderer

    def run(self, brief: str) -> str:
        if not brief.strip():
            raise ValueError("the brief is empty")
        requirements = self.extractor.extract(brief)
        return self.renderer.render(build_plan(requirements))
