import pytest
from agentic_props import has_goal, senses_environment, observation_feedback, takes_action, autonomy

PASS=[
 {"step":1,"goal":"reach target","observation_source":"environment","observation":"A.B","action":"look","args":{},"human_input":False},
 {"step":2,"goal":"reach target","observation_source":"environment","observation":"moved","action":"move","args":{"based_on_observation":"A.B"},"human_input":False}
]
FAIL=[{"step":1,"goal":"one goal","observation_source":"prompt","observation":"hello","action":"respond","args":{},"human_input":True},
      {"step":2,"goal":"different goal","observation_source":"prompt","observation":"bye","action":"respond","args":{},"human_input":True}]

@pytest.mark.parametrize('fn',[has_goal,senses_environment,observation_feedback,takes_action,autonomy])
def test_each_predicate_passes_on_positive_trace(fn): assert fn(PASS).passed
@pytest.mark.parametrize('fn',[has_goal,senses_environment,observation_feedback,takes_action,autonomy])
def test_each_predicate_fails_on_negative_trace(fn): assert not fn(FAIL).passed

def test_empty_trace_fails_all_properties():
    for fn in (has_goal,senses_environment,observation_feedback,takes_action,autonomy): assert not fn([]).passed

def test_autonomy_threshold_is_enforced():
    trace=[{"human_input":True},{"human_input":False},{"human_input":False}]
    assert not autonomy(trace,threshold=0.25).passed
