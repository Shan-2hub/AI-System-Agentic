"""A deterministic if/else workflow used as the comparative baseline."""
import json
from pathlib import Path

def run():
    goal="Answer the user's question."
    input_exists=True
    trace=[{"step":1,"goal":goal,"observation_source":"environment","observation":"Input file exists" if input_exists else "Input file missing","action":"read_file","args":{"path":"input.txt"},"thought":"Fixed rule: check whether the input file exists.","human_input":False}]
    if input_exists:
        trace.append({"step":2,"goal":goal,"observation_source":"environment","observation":"Input validated","action":"write_file","args":{"path":"output.txt","based_on_observation":trace[-1]["observation"]},"thought":f"The previous observation was {trace[-1]['observation']}; because input exists, write the output.","human_input":False})
    else:
        trace.append({"step":2,"goal":goal,"observation_source":"environment","observation":"Workflow stopped: missing input","action":"respond","args":{"reason":"missing input"},"thought":"Stop when the input is absent.","human_input":False})
    Path('traces').mkdir(exist_ok=True)
    Path('traces/fixed_workflow.json').write_text(json.dumps(trace,indent=2),encoding='utf-8')
    return trace

if __name__=='__main__':
    print(json.dumps(run(),indent=2))
