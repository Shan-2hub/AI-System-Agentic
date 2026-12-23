# Topic 2 Demo Video Script (about 6 minutes)

## 0:00-0:35 | Introduction
**Show:** Project folder and README.

**Say:** “Hello, this is my implementation of Topic 2: What Makes an AI System Agentic? The assessment focuses on five properties: goal, environment, observation, action and autonomy. I implemented the requested tasks in Python: executable predicates, a 5 by 5 gridworld, a JSON audit harness, an autonomy-ladder experiment and comparative analysis.”

## 0:35-1:20 | Setup and tests
**Run:**
```powershell
python -m pytest -q
```
**Say:** “The project uses Python 3.10 or later and pytest 8.3.5. The test suite includes passing and failing traces for all five properties, empty-trace behavior, the autonomy threshold, and gridworld movement and pushing. My local run reports 17 tests passed.”

## 1:20-2:15 | Gridworld environment
**Run:**
```powershell
python gridworld.py
```
**Say:** “The grid is 5 by 5 and contains an agent, two boxes and a target. The agent first calls look() to observe the environment. The planner derives the layout from the returned observation string rather than reading the grid's internal state. It then selects safe movement actions. The output shows four moves down and four moves right, reaching the target in eight moves, which is below the required 15.”

## 2:15-3:10 | Five-property audit
**Run:**
```powershell
python audit.py traces/topic1_agent_example.json
python audit.py traces/plain_chatbot.json
```
**Say:** “The audit harness reads a JSON trace and evaluates each property independently. It reports a reason for every PASS or FAIL and adds 20 points per passing property. The agent-style example scores 100. The chatbot scores 20 because it has a goal but does not observe an external environment, use observation feedback, mutate the environment or run autonomously. Note that this agent-style file is an example trace for this assessment; it is not a claim that the original Topic 1 implementation was imported.”

## 3:10-4:00 | Comparative analysis
**Run:**
```powershell
python compare.py
```
**Say:** “The comparison evaluates three systems: the agent-style example, a plain chatbot and a fixed if/else workflow. In this trace-based assessment, the example and fixed workflow each score 100, while the chatbot scores 20. This demonstrates that a reliable fixed workflow can outperform a weak agent for stable, rule-driven tasks.”

## 4:00-5:00 | Autonomy ladder
**Run:**
```powershell
python experiment.py
```
**Say:** “The experiment compares supervised confirmation at every step, write-gated confirmation only for mutations, and unattended execution. The same four-step local task is run for each. Human time is modeled, while wall time is a local measurement. Token and API cost are zero because this deterministic experiment does not call an LLM or paid API. The unattended incident is deliberately simulated for the exercise. I recommend write-gated execution because it preserves human approval for the world-changing write while allowing the observation and planning steps to run automatically.”

## 5:00-5:40 | Evidence and conclusion
**Show:** `traces/`, `results/`, `tests/`, `requirements.txt`, `.github/workflows/tests.yml`, and README.

**Say:** “The project includes structured traces, scorecards, autonomy results, test outputs, dependency pins, setup instructions and a GitHub Actions test workflow. No API keys or credentials are required. This completes the requested Topic 2 implementation. The external submission steps are the public GitHub push and this demonstration video upload.”

## 5:40-6:00 | GitHub and close
**Show:** Public repository and Actions tab after pushing.

**Say:** “The source code and evidence are available in my public GitHub repository. Thank you.”
