"""Machine-checkable predicates for the five properties in Topic 2."""
from dataclasses import dataclass
from typing import Callable, Any

Trace = list[dict[str, Any]]

@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    reason: str

def has_goal(trace: Trace) -> Check:
    goals = [step.get("goal") for step in trace]
    present = [goal for goal in goals if isinstance(goal, str) and goal.strip()]
    unique = set(present)
    passed = bool(trace) and len(present) == len(trace) and len(unique) == 1
    return Check("goal", passed, f"persistent goals: {sorted(unique) if unique else 'none'}; steps={len(trace)}")

def senses_environment(trace: Trace) -> Check:
    external = [s for s in trace if s.get("observation_source") == "environment" and s.get("observation") not in (None, "")]
    return Check("environment", bool(external), f"{len(external)} observation(s) sourced from environment")

def _contains(value: Any, needle: str) -> bool:
    if isinstance(value, str):
        return needle in value
    if isinstance(value, dict):
        return any(_contains(v, needle) for v in value.values())
    if isinstance(value, (list, tuple)):
        return any(_contains(v, needle) for v in value)
    return False

def observation_feedback(trace: Trace) -> Check:
    for previous, current in zip(trace, trace[1:]):
        observation = previous.get("observation")
        if observation not in (None, "") and (_contains(current.get("args", {}), str(observation)) or _contains(current.get("thought", ""), str(observation)) or current.get("based_on_observation") == observation):
            return Check("observation", True, f"step {current.get('step', '?')} references prior observation from step {previous.get('step', '?')}")
    return Check("observation", False, "no prior observation is referenced by a later step's args or thought")

def takes_action(trace: Trace) -> Check:
    mutating = {"write_file", "move", "push", "send_email", "update_row", "mutate", "create_record"}
    hits = [s.get("action") for s in trace if s.get("action") in mutating]
    return Check("action", bool(hits), f"mutating calls: {hits or 'none'}")

def autonomy(trace: Trace, threshold: float = 0.25) -> Check:
    total = len(trace)
    human = sum(1 for s in trace if bool(s.get("human_input")))
    ratio = human / total if total else 1.0
    return Check("autonomy", bool(total) and ratio <= threshold, f"human-input ratio {ratio:.2f} ({human}/{total}); threshold={threshold:.2f}")

CHECKS: list[Callable[[Trace], Check]] = [has_goal, senses_environment, observation_feedback, takes_action, autonomy]
