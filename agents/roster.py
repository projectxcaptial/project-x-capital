"""Fixed ten-agent order for meetings and the reputation board."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agents.base_agent import BaseAgent

ROSTER = (
    "eyes",
    "macro",
    "factors",
    "teacher",
    "strategist",
    "risk",
    "execution",
    "memory",
    "reputation",
    "governance",
)


def assemble() -> dict[str, BaseAgent]:
    from agents.execution import ExecutionAgent
    from agents.eyes import EyesAgent
    from agents.factors import FactorsAgent
    from agents.governance import GovernanceAgent
    from agents.macro import MacroAgent
    from agents.memory import MemoryAgent
    from agents.reputation import ReputationAgent
    from agents.risk import RiskAgent
    from agents.strategist import StrategistAgent
    from agents.teacher import TeacherAgent

    agents: dict[str, BaseAgent] = {
        "eyes": EyesAgent(),
        "macro": MacroAgent(),
        "factors": FactorsAgent(),
        "teacher": TeacherAgent(),
        "strategist": StrategistAgent(),
        "risk": RiskAgent(),
        "execution": ExecutionAgent(),
        "memory": MemoryAgent(),
        "reputation": ReputationAgent(),
        "governance": GovernanceAgent(),
    }
    return agents


def board(agents: dict) -> dict[str, float]:
    return {name: float(getattr(agents[name], "reputation", 0.0)) for name in ROSTER}
