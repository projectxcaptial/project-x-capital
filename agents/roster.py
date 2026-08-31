"""Firm roster — markets + control + support departments."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from agents.base_agent import BaseAgent

DEPARTMENTS = {
    "markets": ("eyes", "macro", "factors", "strategist", "execution"),
    "control": ("risk", "memory", "reputation", "governance"),
    "engineering": ("platform", "dataeng", "qa"),
    "learning": ("teacher", "playbook"),
    "hr": ("people", "conduct"),
    "mistakes": ("autopsy", "faults"),
}

ROSTER = tuple(name for names in DEPARTMENTS.values() for name in names)

DEPT_LABEL = {
    "markets": "MARKETS",
    "control": "CONTROL",
    "engineering": "ENGINEERING",
    "learning": "LEARNING",
    "hr": "HR",
    "mistakes": "MISTAKES",
}

LABEL = {
    "eyes": "Eyes",
    "macro": "Macro",
    "factors": "Factors",
    "strategist": "Strategist",
    "execution": "Execution",
    "risk": "Risk",
    "memory": "Memory",
    "reputation": "Reputation",
    "governance": "Governance",
    "platform": "Platform",
    "dataeng": "DataEng",
    "qa": "QA",
    "teacher": "Teacher",
    "playbook": "Playbook",
    "people": "People",
    "conduct": "Conduct",
    "autopsy": "Autopsy",
    "faults": "Faults",
}


def assemble() -> dict[str, BaseAgent]:
    from agents.autopsy import AutopsyAgent
    from agents.conduct import ConductAgent
    from agents.dataeng import DataEngAgent
    from agents.execution import ExecutionAgent
    from agents.eyes import EyesAgent
    from agents.factors import FactorsAgent
    from agents.faults import FaultsAgent
    from agents.governance import GovernanceAgent
    from agents.macro import MacroAgent
    from agents.memory import MemoryAgent
    from agents.people import PeopleAgent
    from agents.platform import PlatformAgent
    from agents.playbook import PlaybookAgent
    from agents.qa import QaAgent
    from agents.reputation import ReputationAgent
    from agents.risk import RiskAgent
    from agents.strategist import StrategistAgent
    from agents.teacher import TeacherAgent

    return {
        "eyes": EyesAgent(),
        "macro": MacroAgent(),
        "factors": FactorsAgent(),
        "strategist": StrategistAgent(),
        "execution": ExecutionAgent(),
        "risk": RiskAgent(),
        "memory": MemoryAgent(),
        "reputation": ReputationAgent(),
        "governance": GovernanceAgent(),
        "platform": PlatformAgent(),
        "dataeng": DataEngAgent(),
        "qa": QaAgent(),
        "teacher": TeacherAgent(),
        "playbook": PlaybookAgent(),
        "people": PeopleAgent(),
        "conduct": ConductAgent(),
        "autopsy": AutopsyAgent(),
        "faults": FaultsAgent(),
    }


def board(agents: dict) -> dict[str, float]:
    return {name: float(getattr(agents[name], "reputation", 0.0)) for name in ROSTER}
