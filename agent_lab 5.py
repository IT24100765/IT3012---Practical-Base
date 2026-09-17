# agent.py
import random
import heapq
from logic_engine import KnowledgeBase

class DrowRangerAgent:
    """An agent that uses A* pathfinding with logic-based feasibility checking."""

    def __init__(self):
        self.actions_pool = ['Up', 'Down', 'Left', 'Right']
        self.kb = KnowledgeBase()
        
        # Define safety rules
        self.kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
        self.kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')

    def sense_and_act(self, percept: dict) -> str:
        """Use A* pathfinding with logic-based feasibility to determine next action."""
        pos = percept['agent_pos']
        opponent_positions = percept.get('opponent_positions', [])
        
        # Find nearest food using A* with feasibility checking
        path = self.astar_search(pos, opponent_positions, percept)
        
        if path and len(path) > 1:
            next_pos = path[1]
            return self.get_action(pos, next_pos)
        
        # Fallback to random if no path found
        return random.choice(self.actions_pool)
    
    def get_action(self, current_pos, next_pos):
        """Convert position difference to action string."""
        dx = next_pos[0] - current_pos[0]
        dy = next_pos[1] - current_pos[1]
        
        if dx == 1:
            return 'Right'
        elif dx == -1:
            return 'Left'
        elif dy == 1:
            return 'Up'
        elif dy == -1:
            return 'Down'
        return random.choice(self.actions_pool)
    
    def astar_search(self, start, opponent_positions, percept):
        """A* pathfinding with logic-based feasibility checking."""
        # For simplicity, we'll search towards a random food-like target
        # In a real implementation, this would use actual food positions
        target = (9, 9)  # Default target
        
        open_list = []
        heapq.heappush(open_list, (0, start))
        came_from = {}
        g_score = {tuple(start): 0}
        f_score = {tuple(start): self.heuristic(start, target)}
        
        while open_list:
            current = heapq.heappop(open_list)[1]
            
            if current == target:
                return self.reconstruct_path(came_from, current)
            
            # Generate neighbors
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                neighbor = [current[0] + dx, current[1] + dy]
                
                # Check bounds (assuming 10x10 grid)
                if neighbor[0] < 0 or neighbor[0] >= 10 or neighbor[1] < 0 or neighbor[1] >= 10:
                    continue
                
                neighbor_tuple = tuple(neighbor)
                
                # LOGIC-BASED FEASIBILITY CHECK
                # Clear KB facts for this tile
                self.kb.clear_facts()
                
                # Feed percepts for this specific tile into KB
                self.feed_tile_percepts(neighbor, opponent_positions, percept)
                
                # Run forward chaining
                self.kb.forward_chain()
                
                # If 'Retreat' is deduced, mark tile as Infeasible and skip it
                if 'Retreat' in self.kb.facts:
                    continue  # Skip this infeasible tile
                
                # Calculate tentative g_score
                tentative_g = g_score[current] + 1
                
                if neighbor_tuple not in g_score or tentative_g < g_score[neighbor_tuple]:
                    came_from[neighbor_tuple] = current
                    g_score[neighbor_tuple] = tentative_g
                    f_score[neighbor_tuple] = tentative_g + self.heuristic(neighbor, target)
                    heapq.heappush(open_list, (f_score[neighbor_tuple], neighbor_tuple))
        
        return None  # No path found
    
    def feed_tile_percepts(self, tile_pos, opponent_positions, percept):
        """Feed percepts for a specific tile into the KB."""
        # Check if target (food) is visible from this tile
        # Simplified: assume target is visible if not blocked
        self.kb.tell_fact('TargetVisible')
        
        # Check for dust (simplified percept)
        self.kb.tell_fact('HasDust')
        
        # Check if Bloodseeker (opponent) is missing from vicinity
        bloodseeker_nearby = False
        for op in opponent_positions:
            if abs(op[0] - tile_pos[0]) <= 2 and abs(op[1] - tile_pos[1]) <= 2:
                bloodseeker_nearby = True
                break
        
        if not bloodseeker_nearby:
            self.kb.tell_fact('BloodseekerMissing')
    
    def heuristic(self, pos, target):
        """Manhattan distance heuristic."""
        return abs(pos[0] - target[0]) + abs(pos[1] - target[1])
    
    def reconstruct_path(self, came_from, current):
        """Reconstruct path from came_from dictionary."""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        path.reverse()
        return path