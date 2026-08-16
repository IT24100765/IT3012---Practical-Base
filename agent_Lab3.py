# agent.py
import random
from collections import deque
import heapq
from typing import List, Tuple, Set


class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        # Fallback random sweep
        return random.choice(self.actions_pool)


class SearchAgent:
    """Agent that plans offline using BFS, DFS or UCS and executes a complete plan step-by-step."""

    ACTIONS = {
        'Up': (0, 1),
        'Down': (0, -1),
        'Left': (-1, 0),
        'Right': (1, 0),
    }

    def __init__(self, active_algo: str = 'BFS'):
        self.plan: List[str] = []
        self.active_algo = active_algo

    def in_bounds(self, state: Tuple[int, int], grid_size: Tuple[int, int]) -> bool:
        x, y = state
        w, h = grid_size
        return 0 <= x < w and 0 <= y < h

    def successors(self, state: Tuple[int, int], grid_size: Tuple[int, int], walls: Set[Tuple[int, int]]):
        for action, (dx, dy) in self.ACTIONS.items():
            nx, ny = state[0] + dx, state[1] + dy
            nstate = (nx, ny)
            if self.in_bounds(nstate, grid_size) and nstate not in walls:
                yield action, nstate

    def bfs_search(self, start: Tuple[int, int], goal: Tuple[int, int], walls, grid_size) -> List[str]:
        frontier = deque()
        frontier.append((start, []))
        reached = {start}

        wallset = set(tuple(w) for w in walls)
        while frontier:
            state, path = frontier.popleft()
            if state == goal:
                return path
            for action, nstate in self.successors(state, grid_size, wallset):
                if nstate not in reached:
                    reached.add(nstate)
                    frontier.append((nstate, path + [action]))
        return []

    def dfs_search(self, start: Tuple[int, int], goal: Tuple[int, int], walls, grid_size) -> List[str]:
        frontier = []
        frontier.append((start, []))
        reached = {start}

        wallset = set(tuple(w) for w in walls)
        while frontier:
            state, path = frontier.pop()
            if state == goal:
                return path
            for action, nstate in self.successors(state, grid_size, wallset):
                if nstate not in reached:
                    reached.add(nstate)
                    frontier.append((nstate, path + [action]))
        return []

    def ucs_search(self, start: Tuple[int, int], goal: Tuple[int, int], walls, grid_size) -> List[str]:
        # Uniform Cost Search: since all moves cost 1 this is similar to BFS but implemented with a heap
        heap = []  # entries: (cost, state, path)
        heapq.heappush(heap, (0, start, []))
        reached = {start: 0}

        wallset = set(tuple(w) for w in walls)
        while heap:
            cost, state, path = heapq.heappop(heap)
            if state == goal:
                return path
            if reached.get(state, float('inf')) < cost:
                continue
            for action, nstate in self.successors(state, grid_size, wallset):
                ncost = cost + 1
                if nstate not in reached or ncost < reached[nstate]:
                    reached[nstate] = ncost
                    heapq.heappush(heap, (ncost, nstate, path + [action]))
        return []

    def plan_to(self, start: Tuple[int, int], goal: Tuple[int, int], grid_size, walls) -> List[str]:
        if self.active_algo == 'BFS':
            return self.bfs_search(start, goal, grid_size, walls)
        elif self.active_algo == 'DFS':
            return self.dfs_search(start, goal, grid_size, walls)
        elif self.active_algo == 'UCS':
            return self.ucs_search(start, goal, grid_size, walls)
        else:
            return []

    def sense_and_act(self, percept: dict) -> str:
        # If no food left, just random-walk
        if percept.get('remaining_food', 0) == 0:
            return random.choice(list(self.ACTIONS.keys()))

        if not self.plan:
            start = tuple(percept['agent_pos'])
            grid_size = percept.get('grid_size')
            walls = set(tuple(w) for w in percept.get('walls', []))
            all_food = [tuple(f) for f in percept.get('all_food', [])]

            if not all_food:
                return random.choice(list(self.ACTIONS.keys()))

            # Choose the closest food by Manhattan distance
            def manhattan(a, b):
                return abs(a[0] - b[0]) + abs(a[1] - b[1])

            target = min(all_food, key=lambda f: manhattan(start, f))

            self.plan = self.plan_to(start, target, grid_size, walls)

        if not self.plan:
            return random.choice(list(self.ACTIONS.keys()))

        return self.plan.pop(0)