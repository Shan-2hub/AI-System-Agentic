"""Audit any JSON trace against the five Topic 2 predicates."""
import json, sys
from pathlib import Path
from agentic_props import CHECKS

def audit(path: str) -> int:
    with open(path, encoding="utf-8") as handle: trace=json.load(handle)
    if not isinstance(trace, list) or not all(isinstance(item,dict) for item in trace):
        raise ValueError("Trace must be a JSON array of step objects")
    score=0; width=14
    print(f"AUDIT {path}")
    for check in CHECKS:
        result=check(trace); score += 20 if result.passed else 0
        print(f" {result.name:<{width}} {'PASS' if result.passed else 'FAIL':<5} {result.reason}")
    print(f" {'AGENTIC SCORE':<{width}} {score}/100")
    return score

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python audit.py traces/<trace>.json"); sys.exit(2)
    try: sys.exit(0 if audit(sys.argv[1]) >= 60 else 1)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"AUDIT ERROR: {exc}"); sys.exit(2)
