# agent.py
import math
import heapq
import random
from collections import deque


class SimpleReflexAgent:
    """A simple reflex agent reacting directly to immediate percepts."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        if percept.get('food_here', False):
            return 'Stay'
        if percept.get('wall_ahead', False):
            return random.choice(['Left', 'Right', 'Down', 'Up'])
        return 'Up'


class ModelBasedAgent:
    """A model-based agent maintaining internal state/memory to escape loops."""

    def __init__(self):
        self.actions_pool = ['Left', 'Right', 'Down', 'Up']
        self.last_action = None

    def sense_and_act(self, percept: dict) -> str:
        if percept.get('food_here', False):
            return 'Stay'
        if percept.get('wall_ahead', False):
            choices = [a for a in self.actions_pool if a != self.last_action]
            action = random.choice(choices)
            self.last_action = action
            return action
        action = 'Up'
        self.last_action = action
        return action


class GreedyGridAgent:
    """A simple agent that tries to move around systematically to clear the grid."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']

    def sense_and_act(self, percept: dict) -> str:
        return random.choice(self.actions_pool)


class SearchAgent:
    """An informed and uninformed search agent for 2D grid environments."""

    def __init__(self, active_algo='AStar'):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']
        self.active_algo = active_algo
        self.plan = []

    # ==========================================
    # Step 1.1: Heuristic Functions
    # ==========================================
    def manhattan_distance(self, pos, goal) -> int:
        """
        Calculates Manhattan distance on a 2D grid.
        Formula: h(n) = |x1 - x2| + |y1 - y2|
        """
        return int(abs(pos[0] - goal[0]) + abs(pos[1] - goal[1]))

    def euclidean_distance(self, pos, goal) -> float:
        """
        Calculates straight-line Euclidean distance on a 2D grid.
        Formula: h(n) = sqrt((x1 - x2)^2 + (y1 - y2)^2)
        """
        return float(math.sqrt((pos[0] - goal[0]) ** 2 + (pos[1] - goal[1]) ** 2))

    # ==========================================
    # Step 1.2: A* Search Implementation
    # ==========================================
    def astar_search(self, start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan'):
        """
        A* Search algorithm using a priority queue (heapq).
        Evaluation function: f(n) = g(n) + h(n).
        Priority queue tuple format: (f_cost, g_cost, current_pos, path_taken).
        """
        start = tuple(start_pos)
        goal = tuple(goal_pos)
        walls_set = set(tuple(w) for w in walls)
        width, height = grid_size

        # Select heuristic function
        if heuristic_type == 'euclidean':
            h_func = lambda p: self.euclidean_distance(p, goal)
        else:
            h_func = lambda p: self.manhattan_distance(p, goal)

        # Initialize priority queue and reached states set
        frontier = []
        reached_states = set()

        # Initial node: g = 0, f = g + h
        g_start = 0
        h_start = h_func(start)
        f_start = g_start + h_start
        heapq.heappush(frontier, (f_start, g_start, start, []))

        # Movement vectors matching grid_game coordinate system:
        # Up: y + 1, Down: y - 1, Left: x - 1, Right: x + 1
        moves = [
            ('Up', (0, 1)),
            ('Down', (0, -1)),
            ('Left', (-1, 0)),
            ('Right', (1, 0))
        ]

        while frontier:
            f_cost, g_cost, current_pos, path_taken = heapq.heappop(frontier)

            # Goal test
            if current_pos == goal:
                return path_taken

            if current_pos in reached_states:
                continue
            reached_states.add(current_pos)

            # Node expansion: check 4 adjacent cells
            for action_name, (dx, dy) in moves:
                neighbor = (current_pos[0] + dx, current_pos[1] + dy)

                # Check bounds
                if 0 <= neighbor[0] < width and 0 <= neighbor[1] < height:
                    # Check walls and reached states
                    if neighbor not in walls_set and neighbor not in reached_states:
                        g_new = g_cost + 1
                        h_new = h_func(neighbor)
                        f_new = g_new + h_new
                        heapq.heappush(frontier, (f_new, g_new, neighbor, path_taken + [action_name]))

        return []

    # ==========================================
    # Breadth-First Search (for backwards compatibility)
    # ==========================================
    def bfs_search(self, start_pos, goal_pos, walls, grid_size):
        """
        Breadth-First Search (BFS) returning the shortest path.
        """
        start = tuple(start_pos)
        goal = tuple(goal_pos)
        walls_set = set(tuple(w) for w in walls)
        width, height = grid_size

        queue = deque([(start, [])])
        visited = {start}

        moves = [
            ('Up', (0, 1)),
            ('Down', (0, -1)),
            ('Left', (-1, 0)),
            ('Right', (1, 0))
        ]

        while queue:
            current_pos, path_taken = queue.popleft()

            if current_pos == goal:
                return path_taken

            for action_name, (dx, dy) in moves:
                neighbor = (current_pos[0] + dx, current_pos[1] + dy)
                if 0 <= neighbor[0] < width and 0 <= neighbor[1] < height:
                    if neighbor not in walls_set and neighbor not in visited:
                        visited.add(neighbor)
                        queue.append((neighbor, path_taken + [action_name]))

        return []

    # ==========================================
    # Step 1.3: Agent's Perception and Action Loop
    # ==========================================
    def sense_and_act(self, percept: dict) -> str:
        """
        Connects search algorithms to agent decision loop.
        """
        # Execute remaining steps in planned path
        if self.plan:
            return self.plan.pop(0)

        if self.active_algo == 'AStar':
            agent_pos = tuple(percept['agent_pos'])
            raw_food = percept.get('food_positions', [])

            if not raw_food:
                return random.choice(self.actions_pool)

            walls = percept.get('walls', [])
            grid_size = percept.get('grid_size', (10, 10))

            # Find the closest food item to act as goal_pos
            food_items = [tuple(f) for f in raw_food]
            closest_food = min(food_items, key=lambda f: self.manhattan_distance(agent_pos, f))

            # Call A* search and store returned actions in self.plan
            path = self.astar_search(agent_pos, closest_food, walls, grid_size, heuristic_type='manhattan')
            if path:
                self.plan = list(path)
                return self.plan.pop(0)
            else:
                return random.choice(self.actions_pool)

        elif self.active_algo == 'BFS':
            agent_pos = tuple(percept['agent_pos'])
            raw_food = percept.get('food_positions', [])

            if not raw_food:
                return random.choice(self.actions_pool)

            walls = percept.get('walls', [])
            grid_size = percept.get('grid_size', (10, 10))

            food_items = [tuple(f) for f in raw_food]
            closest_food = min(food_items, key=lambda f: self.manhattan_distance(agent_pos, f))

            path = self.bfs_search(agent_pos, closest_food, walls, grid_size)
            if path:
                self.plan = list(path)
                return self.plan.pop(0)
            else:
                return random.choice(self.actions_pool)

        return random.choice(self.actions_pool)


if __name__ == '__main__':
    # Testing Checkpoint (Step 1.1)
    agent = SearchAgent()
    start = (0, 0)
    goal = (3, 4)
    print("=== Testing Checkpoint (Step 1.1) ===")
    print(f"Start: {start}, Goal: {goal}")
    print(f"Manhattan Distance: {agent.manhattan_distance(start, goal)}")
    print(f"Euclidean Distance: {agent.euclidean_distance(start, goal)}")