"""
Uniform Cost Search (UCS) algorithm implementation.
"""
import heapq
from typing import List, Optional, Dict
from models import GridData, Point, Node
from .generic_search import GenericSearch


class SearchTreeNode:
    """Node in the search tree for visualization."""
    def __init__(self, node: Node, parent: Optional[Node]):
        self.node = node
        self.parent = parent


class UniformCostSearch(GenericSearch):
    """
    Uniform Cost Search (UCS).
    
    Always expands the node with the lowest path cost.
    Uses a priority queue (min-heap) to track frontier.
    Guarantees finding the optimal (lowest-cost) solution.
    Equivalent to Dijkstra's algorithm for graphs.
    """

    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize UCS with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []
        self.counter = 0  # For tie-breaking in priority queue

    def search(self) -> Optional[Node]:
        """
        Execute Uniform Cost Search.
        
        Uses priority queue to always expand lowest-cost node first.

        Returns:
            Node representing goal state with optimal cost, None if no path
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)

        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node

        # Priority queue: (cost, counter, node)
        # Counter ensures FIFO for same-cost nodes
        frontier = []
        heapq.heappush(frontier, (0, self.counter, root_node))
        self.counter += 1

        # Track best known cost to each state
        # Key: (x, y, has_package), Value: best cost
        best_cost: Dict[tuple, float] = {}
        initial_key = (initial_state.position.x, initial_state.position.y, initial_state.has_package)
        best_cost[initial_key] = 0

        while frontier:
            # Pop node with lowest cost
            current_cost, _, node = heapq.heappop(frontier)
            state = node.state
            
            # Create state key
            state_key = (state.position.x, state.position.y, state.has_package)
            
            # Skip if we've found a better path to this state
            if current_cost > best_cost.get(state_key, float('inf')):
                continue

            # Track for statistics and visualization
            self.nodes_expanded += 1
            self.explored_positions.append(state.position)

            # Goal check
            if self.is_goal(state):
                return node

            # Expand successors
            for successor in self.get_successors(node):
                successor_state = successor.state
                successor_cost = successor.path_cost
                
                # Create successor key
                successor_key = (successor_state.position.x, successor_state.position.y,
                               successor_state.has_package)
                
                # Only add if this is a better path
                if successor_cost < best_cost.get(successor_key, float('inf')):
                    best_cost[successor_key] = successor_cost
                    heapq.heappush(frontier, (successor_cost, self.counter, successor))
                    self.counter += 1
                    
                    # Track for visualization
                    self.search_tree.append(SearchTreeNode(successor, node))

        # No path found
        return None

    def get_search_tree(self) -> List[SearchTreeNode]:
        """Get search tree for visualization."""
        return self.search_tree

    def get_explored_positions(self) -> List[Point]:
        """Get list of explored positions."""
        return self.explored_positions
