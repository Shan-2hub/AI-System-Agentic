from gridworld import Grid, run_agent

def test_grid_is_5_by_5_and_look_discloses_boxes():
    grid=Grid(); view=grid.look(); assert len(view.splitlines())==5 and all(len(row)==5 for row in view.splitlines()); assert 'B' in view

def test_move_rejects_wall_and_box():
    grid=Grid(); assert grid.move('up')=='blocked: wall'; assert grid.move('right').startswith('moved right')

def test_push_moves_box():
    grid=Grid(agent=(1,2),boxes={(2,2)}); assert grid.push('right').startswith('pushed right'); assert (3,2) in grid.boxes

def test_agent_reaches_target_under_15_moves():
    grid,trace=run_agent(); assert grid.reached_goal(); assert grid.steps<15; assert trace[0]['action']=='look'; assert trace[1]['args']['based_on_observation']==trace[0]['observation']


def test_path_planner_uses_observation_string_only():
    from gridworld import shortest_path
    observation="A....\n...B.\n..B..\n.....\n....T"
    assert len(shortest_path(observation)) < 15
