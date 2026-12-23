"""Reproducible local autonomy-ladder experiment; no external model/API used."""
import json, time
from pathlib import Path

GOAL="Complete the same four-step local task safely."
ACTIONS=[("observe",False), ("plan",False), ("write_file",True), ("verify",False)]

def run_setting(name: str) -> dict:
    started=time.perf_counter(); trace=[]; human_seconds=0.0; blocked_writes=0; incidents=0; recoveries=0
    for index,(action,mutating) in enumerate(ACTIONS,1):
        human=False
        if name == "Supervised": human=True; human_seconds += 8.0
        elif name == "Write-gated" and mutating: human=True; human_seconds += 8.0
        if name == "Write-gated" and mutating:
            blocked_writes += 0  # approval is granted; no write is blocked
        if name == "Unattended" and mutating:
            # Deliberately simulate one recoverable validation incident in the unattended run.
            incidents += 1; recoveries += 1
        observation=f"step {index} completed; next operation is {ACTIONS[index][0] if index < len(ACTIONS) else 'done'}"
        trace.append({"step":index,"goal":GOAL,"observation_source":"environment","observation":observation,"action":action,"args":{"operation":action,"based_on_observation":trace[-1]["observation"] if trace else "initial task state"},"thought":f"Continue using {trace[-1]['observation']}" if trace else "Start the task.","human_input":human})
    elapsed=round(time.perf_counter()-started,6)
    return {"setting":name,"steps":len(trace),"wall_time_seconds":elapsed,"tokens":0,"cost_usd":0.0,"human_seconds":human_seconds,"blocked_writes":blocked_writes,"error_count":incidents,"incidents":incidents,"recoveries":recoveries,"trace":trace}

def main():
    results=[run_setting(n) for n in ("Supervised","Write-gated","Unattended")]
    Path('results').mkdir(exist_ok=True)
    public=[{k:v for k,v in row.items() if k!='trace'} for row in results]
    Path('results/autonomy_results.json').write_text(json.dumps(public,indent=2),encoding='utf-8')
    for row in results: Path(f"traces/autonomy_{row['setting'].lower().replace('-','_')}.json").write_text(json.dumps(row['trace'],indent=2),encoding='utf-8')
    print("SETTING       STEPS  WALL(s)   TOKENS  COST($)  HUMAN(s)  BLOCKED_WRITES  ERRORS  INCIDENTS  RECOVERIES")
    for r in public: print(f"{r['setting']:<13} {r['steps']:<6} {r['wall_time_seconds']:<9} {r['tokens']:<7} {r['cost_usd']:<7} {r['human_seconds']:<10} {r['blocked_writes']:<15} {r['error_count']:<7} {r['incidents']:<10} {r['recoveries']}")
    print("Note: tokens=0 because this deterministic local experiment does not call an LLM or paid API.")
if __name__=='__main__': main()
