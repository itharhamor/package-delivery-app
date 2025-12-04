"""
Iterative Deepening Depth-First Search (IDDFS) algorithm implementation.
"""
from typing import List, Optional, Set
from models import GridData, Point, Node
from .generic_search import GenericSearch


class SearchTreeNode:
    """Node in the search tree for visualization."""
    def __init__(self, node: Node, parent: Optional[Node]):
        self.node = node
        self.parent = parent


class IterativeDeepeningSearch(GenericSearch):
    """
    Iterative Deepening Depth-First Search (IDDFS).
    
    Repeatedly performs depth-limited DFS with increasing depth limits.
    Combines the space efficiency of DFS with the completeness of BFS.
    Guarantees finding the shallowest solution.
    """

    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize IDDFS with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []

    def search(self) -> Optional[Node]:
        """
        Execute Iterative Deepening Search.
        
        Performs depth-limited DFS with increasing limits until solution found.

        Returns:
            Node representing goal state if found, None otherwise
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)

        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node

        # Try increasing depth limits
        max_depth_limit = 100  # Reasonable upper bound
        
        for depth_limit in range(1, max_depth_limit):
            # Perform depth-limited search
            result = self._depth_limited_search(root_node, depth_limit)
            
            if result is not None:
                return result
        
        # No solution found within depth limit
        return None

    def _depth_limited_search(self, root_node: Node, depth_limit: int) -> Optional[Node]:
        """
        Perform depth-limited DFS.
        
        Args:
            root_node: Starting node
            depth_limit: Maximum depth to explore
            
        Returns:
            Goal node if found within limit, None otherwise
        """
        # Stack: LIFO for DFS
        # Each entry is (node, depth)
        stack = [(root_node, 0)]
        
        # Track visited states at current iteration
        visited: Set[tuple] = set()

        while stack:
            node, depth = stack.pop()
            state = node.state
            
            # Create state key for visited check
            state_key = (state.position.x, state.position.y, state.has_package)
            
            # Skip if already visited in this iteration
            if state_key in visited:
                continue
                
            visited.add(state_key)
            self.nodes_expanded += 1
            
            # Track for visualization
            self.explored_positions.append(state.position)

            # Goal check
            if self.is_goal(state):
                return node

            # Don't expand beyond depth limit
            if depth >= depth_limit:
                continue

            # Expand successors
            for successor in self.get_successors(node):
                successor_state = successor.state
                successor_key = (successor_state.position.x, successor_state.position.y, 
                               successor_state.has_package)
                
                # Add to stack for exploration (depth + 1)
                stack.append((successor, depth + 1))
                
                # Track for visualization
                self.search_tree.append(SearchTreeNode(successor, node))

        return None

    def get_search_tree(self) -> List[SearchTreeNode]:
        """Get search tree for visualization."""
        return self.search_tree

    def get_explored_positions(self) -> List[Point]:
        """Get list of explored positions."""
        return self.explored_positions
