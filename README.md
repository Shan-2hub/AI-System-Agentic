# Topic 2 — What Makes an AI System Agentic?

A self-contained implementation of the five assessment tasks: executable property checks, a stateful 5×5 gridworld, a JSON audit harness, an autonomy-ladder experiment, and a comparison of three candidate systems.

## Requirements
- Python 3.10+
- pytest 8.3.5 (pinned in `requirements.txt`)

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run all tasks
```bash
python -m pytest -q
python gridworld.py
python audit.py traces/topic1_agent_example.json
python compare.py
python experiment.py
```

The gridworld agent first calls `look()` to obtain the external layout, then computes a shortest safe path and reaches `(4, 4)` in fewer than 15 moves. The boxes are not read directly by the path planner; they are represented in the environment observation.

## Audit any trace
Provide a JSON array of step objects with fields such as `goal`, `observation_source`, `observation`, `action`, `args`, and `human_input`:
```bash
python audit.py traces/topic1_agent_example.json
```
The harness prints five PASS/FAIL checks and a score out of 100. It exits `0` for scores of at least 60, `1` for scores below 60, and `2` for usage/trace errors. Example shell verification:
```bash
python audit.py traces/topic1_agent_example.json
# expected: exit 0 when score >= 60
python audit.py traces/plain_chatbot.json
# expected: exit 1 when score < 60
```

## Evidence generated
- `traces/`: structured JSON traces for the grid agent, chatbot, fixed workflow and three autonomy settings.
- `results/`: audit scorecards, comparative ranking and autonomy metrics.
- `tests/`: positive and negative predicate tests plus gridworld tests.

Run `python compare.py` and `python experiment.py` to regenerate the result files. Wall-clock times are measured locally and can vary slightly between runs. The autonomy experiment is deliberately deterministic and makes no LLM/API calls, so token usage is 0; this is reported explicitly rather than inventing token consumption. In the write-gated run, the write is approved, so blocked writes are 0. The unattended scenario includes one simulated recoverable validation incident to record the incident/recovery fields.

## Predicate design and falsifiability
- **Goal:** passes only if every trace step contains the same non-empty goal. Missing or changing goals fail.
- **Environment:** passes only if at least one non-empty observation is explicitly attributed to the environment. Prompt-only traces fail.
- **Observation:** passes only if a later step's arguments or thought explicitly refer to a previous observation. Merely storing observations is insufficient.
- **Action:** passes only if a recognized mutating operation appears. A response-only trace fails.
- **Autonomy:** passes only if the human-input fraction is no more than 0.25. The empty trace fails rather than receiving a free pass.

## Autonomy ladder recommendation (approximately 200 words)
I would ship the write-gated setting for this assessment's example workflow. Supervised execution offers the strongest immediate human oversight because every step is confirmed, but it creates the highest operator burden: four confirmations for the four-step task and 32 seconds of modeled human time. Fully unattended execution removes that burden and is fastest to operate, but it accepts the greatest risk because a mutation can proceed without a human approval boundary. The experiment deliberately records one recoverable validation incident in the unattended run to make that trade-off visible; this is a simulated incident, not a claim about production reliability. Write-gated execution keeps observation and planning automatic while requiring approval for the world-changing write. It therefore preserves human control at the point where an error can have an external effect, while avoiding unnecessary confirmation for read-only and reasoning steps. In this run, the write is approved, no writes are blocked, and the task completes in four steps. The risk I accept is that a human may approve an incorrect write, or may delay the workflow while reviewing it. Before production use, the approval screen should show the intended change and its evidence. This is a practical middle ground between excessive supervision and unrestricted autonomy.

## Reflection (approximately 300 words)
This assessment implements agentic properties as observable checks rather than subjective descriptions. The property module returns a `Check` object for each of the five required properties. Each predicate can fail: a missing or inconsistent goal fails the goal check; prompt-only observations fail the environment check; a later step that does not reference earlier evidence fails the observation check; response-only activity fails the action check; and a human-input ratio above the configured threshold fails autonomy. Empty traces also fail, preventing a vacuous passing score.

The gridworld provides a small stateful environment outside the agent. Its `look()` method returns a 5×5 representation containing the agent, boxes and target. The agent observes that representation before selecting movement actions. Its shortest-path planner parses only the returned observation string; it does not read the grid object’s internal agent, box or target fields. It then treats observed boxes as obstacles and reaches the target in fewer than 15 moves. The trace records the goal, observation source, observation, action, arguments, result and human-input status. The later movement arguments include the preceding observation, making feedback use inspectable.

The audit harness accepts a JSON trace rather than depending on one specific agent implementation. It reports an individual result and reason for every property, totals the score out of 100, and uses distinct exit codes for passing, failing and malformed/incorrectly invoked audits. The comparative task runs the same checks against an agent-style trace, a plain chatbot and a fixed if/else workflow. A fixed workflow can outperform a weak agent in production when its task is stable, its rules are well tested and its outputs are predictable; agentic flexibility is not automatically a quality guarantee.

The autonomy experiment compares confirmation at every step, confirmation only for writes, and no confirmation. It reports steps, measured wall time, token count, human time, blocked writes, incidents and recoveries. Because this implementation is a deterministic local simulation, token use and model cost are zero and the unattended incident is explicitly simulated. The main limitation is that these results do not benchmark a live language model or external tools. The project therefore demonstrates reproducible assessment mechanics, not production-scale performance. Tests cover positive and negative property traces, grid movement, pushing and target completion.

## Scope and limitations
Only the requirements in the Topic 2 assessment are implemented. No external API, credentials, paid service, or personal data is required. The Topic 1 candidate is represented by a clearly named agent-style example trace; replace it with your actual Topic 1 trace if available before final submission.
