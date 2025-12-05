"""
A* Search algorithm implementations.
Uses f(n) = g(n) + h(n) where g(n) is path cost and h(n) is heuristic.
Guarantees optimal solution with admissible heuristics.
"""
import heapq
import math
from typing import List, Optional, Dict
from models import GridData, Point, Node, State
from .generic_search import GenericSearch


class SearchTreeNode:
    """Node in the search tree for visualization."""
    def __init__(self, node: Node, parent: Optional[Node]):
        self.node = node
        self.parent = parent


class AStarSearch1(GenericSearch):
    """
    A* Search with Manhattan distance heuristic (AS1).
    
    Uses f(n) = g(n) + h(n) where:
    - g(n) is the path cost from start to current node
    - h(n) is Manhattan distance heuristic (admissible)
    
    Guarantees finding the optimal (lowest-cost) solution.
    """
    
    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize A* Search with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []
        self.counter = 0  # For tie-breaking in priority queue
    
    def heuristic(self, state: State) -> int:
        """
        Manhattan distance heuristic (admissible).
        
        Args:
            state: Current state
            
        Returns:
            Manhattan distance from current position to target
        """
        pos = state.position
        target = state.target
        
        # Direct Manhattan distance
        manhattan_dist = abs(pos.x - target.x) + abs(pos.y - target.y)
        
        # Consider tunnel if available
        tunnel_exit = self.grid_data.get_tunnel_exit(pos)
        if tunnel_exit is not None:
            # Manhattan distance via tunnel
            tunnel_cost = abs(tunnel_exit.x - pos.x) + abs(tunnel_exit.y - pos.y)
            tunnel_to_target = abs(tunnel_exit.x - target.x) + abs(tunnel_exit.y - target.y)
            tunnel_total = tunnel_cost + tunnel_to_target
            # Use minimum of direct and tunnel path (still admissible)
            return min(manhattan_dist, tunnel_total)
        
        return manhattan_dist
    
    def search(self) -> Optional[Node]:
        """
        Execute A* Search.
        
        Uses priority queue ordered by f(n) = g(n) + h(n).
        
        Returns:
            Node representing goal state with optimal cost, None if no path
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)
        
        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node
        
        # Priority queue: (f(n), counter, node)
        # f(n) = g(n) + h(n) = path_cost + heuristic
        frontier = []
        initial_heuristic = self.heuristic(initial_state)
        initial_f = 0 + initial_heuristic  # g(n) = 0 for root
        heapq.heappush(frontier, (initial_f, self.counter, root_node))
        self.counter += 1
        
        # Track best known cost to each state
        # Key: (x, y), Value: best f(n) value
        best_f: Dict[tuple, float] = {}
        initial_key = (initial_state.position.x, initial_state.position.y)
        best_f[initial_key] = initial_f
        
        while frontier:
            # Pop node with lowest f(n)
            current_f, _, node = heapq.heappop(frontier)
            state = node.state
            
            # Create state key
            state_key = (state.position.x, state.position.y)
            
            # Skip if we've found a better path to this state
            if current_f > best_f.get(state_key, float('inf')):
                continue
            
            # Track for statistics and visualization
            self.nodes_expanded += 1
            self.explored_positions.append(state.position)
            
            # Goal check
            if self.is_goal(state):
                return node
            
            # Expand successors
            children = self.expand(node)
            
            for child in children:
                child_state = child.state
                child_g = child.path_cost  # g(n) = path cost
                child_h = self.heuristic(child_state)  # h(n) = heuristic
                child_f = child_g + child_h  # f(n) = g(n) + h(n)
                child_key = (child_state.position.x, child_state.position.y)
                
                # Only add if this is a better path (lower f(n))
                if child_f < best_f.get(child_key, float('inf')):
                    best_f[child_key] = child_f
                    heapq.heappush(frontier, (child_f, self.counter, child))
                    self.counter += 1
                    
                    # Track for visualization
                    self.search_tree.append(SearchTreeNode(child, node))
        
        # No path found
        return None
    
    def get_search_tree(self) -> List[SearchTreeNode]:
        """Get search tree for visualization."""
        return self.search_tree
    
    def get_explored_positions(self) -> List[Point]:
        """Get list of explored positions."""
        return self.explored_positions


class AStarSearch2(GenericSearch):
    """
    A* Search with Euclidean distance heuristic (AS2).
    
    Uses f(n) = g(n) + h(n) where:
    - g(n) is the path cost from start to current node
    - h(n) is Euclidean distance heuristic (admissible)
    
    Guarantees finding the optimal (lowest-cost) solution.
    """
    
    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize A* Search with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []
        self.counter = 0  # For tie-breaking in priority queue
    
    def heuristic(self, state: State) -> int:
        """
        Euclidean distance heuristic (admissible).
        
        Args:
            state: Current state
            
        Returns:
            Euclidean distance from current position to target (as integer)
        """
        pos = state.position
        target = state.target
        
        # Direct Euclidean distance
        dx = pos.x - target.x
        dy = pos.y - target.y
        euclidean_dist = int(math.sqrt(dx * dx + dy * dy))
        
        # Consider tunnel if available
        tunnel_exit = self.grid_data.get_tunnel_exit(pos)
        if tunnel_exit is not None:
            # Euclidean distance via tunnel
            tunnel_dx = tunnel_exit.x - pos.x
            tunnel_dy = tunnel_exit.y - pos.y
            tunnel_cost = int(math.sqrt(tunnel_dx * tunnel_dx + tunnel_dy * tunnel_dy))
            
            exit_to_target_dx = tunnel_exit.x - target.x
            exit_to_target_dy = tunnel_exit.y - target.y
            exit_to_target = int(math.sqrt(exit_to_target_dx * exit_to_target_dx + exit_to_target_dy * exit_to_target_dy))
            
            tunnel_total = tunnel_cost + exit_to_target
            # Use minimum of direct and tunnel path (still admissible)
            return min(euclidean_dist, tunnel_total)
        
        return euclidean_dist
    
    def search(self) -> Optional[Node]:
        """
        Execute A* Search.
        
        Uses priority queue ordered by f(n) = g(n) + h(n).
        
        Returns:
            Node representing goal state with optimal cost, None if no path
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)
        
        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node
        
        # Priority queue: (f(n), counter, node)
        # f(n) = g(n) + h(n) = path_cost + heuristic
        frontier = []
        initial_heuristic = self.heuristic(initial_state)
        initial_f = 0 + initial_heuristic  # g(n) = 0 for root
        heapq.heappush(frontier, (initial_f, self.counter, root_node))
        self.counter += 1
        
        # Track best known cost to each state
        # Key: (x, y), Value: best f(n) value
        best_f: Dict[tuple, float] = {}
        initial_key = (initial_state.position.x, initial_state.position.y)
        best_f[initial_key] = initial_f
        
        while frontier:
            # Pop node with lowest f(n)
            current_f, _, node = heapq.heappop(frontier)
            state = node.state
            
            # Create state key
            state_key = (state.position.x, state.position.y)
            
            # Skip if we've found a better path to this state
            if current_f > best_f.get(state_key, float('inf')):
                continue
            
            # Track for statistics and visualization
            self.nodes_expanded += 1
            self.explored_positions.append(state.position)
            
            # Goal check
            if self.is_goal(state):
                return node
            
            # Expand successors
            children = self.expand(node)
            
            for child in children:
                child_state = child.state
                child_g = child.path_cost  # g(n) = path cost
                child_h = self.heuristic(child_state)  # h(n) = heuristic
                child_f = child_g + child_h  # f(n) = g(n) + h(n)
                child_key = (child_state.position.x, child_state.position.y)
                
                # Only add if this is a better path (lower f(n))
                if child_f < best_f.get(child_key, float('inf')):
                    best_f[child_key] = child_f
                    heapq.heappush(frontier, (child_f, self.counter, child))
                    self.counter += 1
                    
                    # Track for visualization
                    self.search_tree.append(SearchTreeNode(child, node))
        
        # No path found
        return None
    
    def get_search_tree(self) -> List[SearchTreeNode]:
        """Get search tree for visualization."""
        return self.search_tree
    
    def get_explored_positions(self) -> List[Point]:
        """Get list of explored positions."""
        return self.explored_positions

