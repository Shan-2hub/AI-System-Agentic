"""Create three comparative traces and audit scorecards."""
import json, subprocess, sys
from pathlib import Path
from gridworld import run_agent
from fixed_workflow import run as run_fixed_workflow

def save(path, trace): Path(path).write_text(json.dumps(trace,indent=2),encoding='utf-8')
def main():
    Path('traces').mkdir(exist_ok=True); Path('results').mkdir(exist_ok=True)
    _,agent=run_agent(); save('traces/topic1_agent_example.json',agent)
    goal="Answer the user's question."
    chatbot=[{"step":1,"goal":goal,"observation_source":"prompt","observation":"User prompt received","action":"respond","args":{"prompt":"Explain the topic"},"thought":"Generate a direct answer.","human_input":True}]
    save('traces/plain_chatbot.json',chatbot)
    run_fixed_workflow()
    names=['topic1_agent_example.json','plain_chatbot.json','fixed_workflow.json']; scores=[]
    for name in names:
        result=subprocess.run([sys.executable,'audit.py',f'traces/{name}'],capture_output=True,text=True)
        print(result.stdout); scores.append((name, next((int(line.split()[-1].split('/')[0]) for line in result.stdout.splitlines() if 'AGENTIC SCORE' in line),0)))
        Path(f"results/{name.replace('.json','_scorecard.txt')}").write_text(result.stdout,encoding='utf-8')
    ranking=sorted(scores,key=lambda item:item[1],reverse=True)
    ranking_text = "# Comparative ranking\n\n| Rank | System | Score |\n|---:|---|---:|\n"
    ranking_text += "".join(f"| {i} | {name} | {score}/100 |\n" for i,(name,score) in enumerate(ranking,1))
    Path('results/comparison_ranking.md').write_text(ranking_text,encoding='utf-8')
    print('RANKING:',ranking)
if __name__=='__main__': main()
