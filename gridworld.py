"""A stateful 5x5 gridworld. Layout is exposed only through look()."""
from dataclasses import dataclass, field
from collections import deque
from typing import Optional

@dataclass
class Grid:
    size: int = 5
    agent: tuple[int, int] = (0, 0)
    boxes: set[tuple[int, int]] = field(default_factory=lambda: {(2, 2), (3, 1)})
    target: tuple[int, int] = (4, 4)
    steps: int = 0

    def look(self) -> str:
        rows=[]
        for y in range(self.size):
            row=''
            for x in range(self.size):
                cell=(x,y)
                row += 'A' if cell == self.agent else 'B' if cell in self.boxes else 'T' if cell == self.target else '.'
            rows.append(row)
        return '\n'.join(rows)

    def move(self, direction: str) -> str:
        delta={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
        if direction not in delta: return f"invalid direction {direction}"
        x=self.agent[0]+delta[direction][0]; y=self.agent[1]+delta[direction][1]
        if not (0 <= x < self.size and 0 <= y < self.size): return "blocked: wall"
        if (x,y) in self.boxes: return "blocked: box"
        self.agent=(x,y); self.steps += 1
        return f"moved {direction} to {self.agent}" + (" | GOAL REACHED" if self.agent == self.target else "")

    def push(self, direction: str) -> str:
        delta={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
        if direction not in delta: return f"invalid direction {direction}"
        dx,dy=delta[direction]; adjacent=(self.agent[0]+dx,self.agent[1]+dy)
        beyond=(adjacent[0]+dx,adjacent[1]+dy)
        if adjacent not in self.boxes: return "blocked: no box to push"
        if not (0 <= beyond[0] < self.size and 0 <= beyond[1] < self.size) or beyond in self.boxes: return "blocked: push destination"
        self.boxes.remove(adjacent); self.boxes.add(beyond); self.agent=adjacent; self.steps += 1
        return f"pushed {direction}; box now at {beyond}"

    def reached_goal(self) -> bool:
        return self.agent == self.target

def shortest_path(observation: str) -> list[str]:
    """Plan only from the string returned by look(); never inspect Grid internals."""
    rows=observation.splitlines()
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("invalid grid observation")
    start=target=None; boxes=set()
    for y,row in enumerate(rows):
        for x,cell in enumerate(row):
            if cell == 'A': start=(x,y)
            elif cell == 'T': target=(x,y)
            elif cell == 'B': boxes.add((x,y))
    if start is None or target is None:
        raise ValueError("observation must contain agent A and target T")
    size_x=len(rows[0]); size_y=len(rows)
    queue=deque([(start, [])]); seen={start}
    delta={"up":(0,-1),"down":(0,1),"left":(-1,0),"right":(1,0)}
    while queue:
        pos,path=queue.popleft()
        if pos == target: return path
        for direction,(dx,dy) in delta.items():
            nxt=(pos[0]+dx,pos[1]+dy)
            if 0 <= nxt[0] < size_x and 0 <= nxt[1] < size_y and nxt not in boxes and nxt not in seen:
                seen.add(nxt); queue.append((nxt,path+[direction]))
    raise RuntimeError("target is unreachable")

def run_agent() -> tuple[Grid,list[dict]]:
    grid=Grid(); goal="Move the agent to target tile (4, 4)."; trace=[]
    observation=grid.look()
    trace.append({"step":1,"goal":goal,"observation_source":"environment","observation":observation,"action":"look","args":{"method":"look"},"thought":"Inspect the environment before choosing an action.","human_input":False})
    # The agent discovers the boxes only from the look() result above.
    for direction in shortest_path(observation):
        prior=observation
        result=grid.move(direction)
        observation=grid.look()
        trace.append({"step":len(trace)+1,"goal":goal,"observation_source":"environment","observation":observation,"action":"move","args":{"direction":direction,"based_on_observation":prior},"thought":f"Previous grid observation was {prior}; execute the next safe move.","result":result,"human_input":False})
    return grid,trace

if __name__ == '__main__':
    world, trace=run_agent()
    print("INITIAL OBSERVATION (boxes are visible only after look):")
    print(trace[0]["observation"])
    print("\nEXECUTION:")
    for item in trace[1:]: print(item["step"], item["args"]["direction"], "->", item["result"])
    print(f"\nReached target: {world.reached_goal()} in {world.steps} moves")
