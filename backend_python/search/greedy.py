"""
Greedy Search algorithm implementations.
Uses heuristics only (no path cost) to guide search.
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


class GreedySearch1(GenericSearch):
    """
    Greedy Search with Manhattan distance heuristic (GR1).
    
    Always expands the node with the lowest heuristic value.
    Uses a priority queue ordered by heuristic only (h(n)).
    Does not guarantee optimal solution but is fast.
    """
    
    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize Greedy Search with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []
        self.counter = 0  # For tie-breaking in priority queue
    
    def heuristic(self, state: State) -> int:
        """
        Manhattan distance heuristic.
        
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
            # Use minimum of direct and tunnel path
            return min(manhattan_dist, tunnel_total)
        
        return manhattan_dist
    
    def search(self) -> Optional[Node]:
        """
        Execute Greedy Search.
        
        Uses priority queue ordered by heuristic value only.
        
        Returns:
            Node representing goal state if found, None otherwise
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)
        
        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node
        
        # Priority queue: (heuristic, counter, node)
        # Counter ensures FIFO for same-heuristic nodes
        frontier = []
        initial_heuristic = self.heuristic(initial_state)
        heapq.heappush(frontier, (initial_heuristic, self.counter, root_node))
        self.counter += 1
        
        # Track explored states
        explored: Dict[tuple, int] = {}
        initial_key = (initial_state.position.x, initial_state.position.y)
        explored[initial_key] = initial_heuristic
        
        while frontier:
            # Pop node with lowest heuristic
            current_heuristic, _, node = heapq.heappop(frontier)
            state = node.state
            
            # Create state key
            state_key = (state.position.x, state.position.y)
            
            # Skip if we've already explored this state with better heuristic
            if state_key in explored and current_heuristic > explored[state_key]:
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
                child_heuristic = self.heuristic(child_state)
                child_key = (child_state.position.x, child_state.position.y)
                
                # Add if not explored or has better heuristic
                if child_key not in explored or child_heuristic < explored.get(child_key, float('inf')):
                    explored[child_key] = child_heuristic
                    heapq.heappush(frontier, (child_heuristic, self.counter, child))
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


class GreedySearch2(GenericSearch):
    """
    Greedy Search with Euclidean distance heuristic (GR2).
    
    Always expands the node with the lowest heuristic value.
    Uses a priority queue ordered by heuristic only (h(n)).
    Does not guarantee optimal solution but is fast.
    """
    
    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize Greedy Search with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []
        self.counter = 0  # For tie-breaking in priority queue
    
    def heuristic(self, state: State) -> int:
        """
        Euclidean distance heuristic.
        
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
            # Use minimum of direct and tunnel path
            return min(euclidean_dist, tunnel_total)
        
        return euclidean_dist
    
    def search(self) -> Optional[Node]:
        """
        Execute Greedy Search.
        
        Uses priority queue ordered by heuristic value only.
        
        Returns:
            Node representing goal state if found, None otherwise
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)
        
        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node
        
        # Priority queue: (heuristic, counter, node)
        # Counter ensures FIFO for same-heuristic nodes
        frontier = []
        initial_heuristic = self.heuristic(initial_state)
        heapq.heappush(frontier, (initial_heuristic, self.counter, root_node))
        self.counter += 1
        
        # Track explored states
        explored: Dict[tuple, int] = {}
        initial_key = (initial_state.position.x, initial_state.position.y)
        explored[initial_key] = initial_heuristic
        
        while frontier:
            # Pop node with lowest heuristic
            current_heuristic, _, node = heapq.heappop(frontier)
            state = node.state
            
            # Create state key
            state_key = (state.position.x, state.position.y)
            
            # Skip if we've already explored this state with better heuristic
            if state_key in explored and current_heuristic > explored[state_key]:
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
                child_heuristic = self.heuristic(child_state)
                child_key = (child_state.position.x, child_state.position.y)
                
                # Add if not explored or has better heuristic
                if child_key not in explored or child_heuristic < explored.get(child_key, float('inf')):
                    explored[child_key] = child_heuristic
                    heapq.heappush(frontier, (child_heuristic, self.counter, child))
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

