"""
Breadth-First Search (BFS) algorithm implementation.
"""
from collections import deque
from typing import List, Optional, Set
from models import GridData, Point, Node
from .generic_search import GenericSearch


class SearchTreeNode:
    """Node in the search tree for visualization."""
    def __init__(self, node: Node, parent: Optional[Node]):
        self.node = node
        self.parent = parent


class BreadthFirstSearch(GenericSearch):
    """
    Breadth-First Search (BFS).

    Explores all nodes at depth N before exploring depth N+1.
    Uses FIFO queue.
    Guarantees finding the shortest path in terms of number of moves.
    """

    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize BFS with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []

    def search(self) -> Optional[Node]:
        """
        Execute Breadth-First Search.

        Returns:
            Node representing goal state if found, None otherwise
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)

        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node

        # Frontier: FIFO queue for BFS
        frontier = deque()
        frontier.append(root_node)

        # Explored set
        explored: Set = set()

        # Track for visualization
        self.search_tree.append(SearchTreeNode(root_node, None))

        print(f"BFS starting from {self.start_position} to {self.target_position}")

        # Main search loop
        while frontier:
            # Remove from front (FIFO)
            current_node = frontier.popleft()
            current_state = current_node.state

            print(f"Exploring: {current_state.position} (depth={current_node.depth}, cost={current_node.path_cost})")

            # Mark as explored
            explored.add(current_state)
            self.explored_positions.append(current_state.position)

            # Expand
            children = self.expand(current_node)

            for child in children:
                child_state = child.state

                # Skip if already explored or in frontier
                if child_state in explored or self._contains_state(frontier, child_state):
                    continue

                # Track for visualization
                self.search_tree.append(SearchTreeNode(child, current_node))

                # Goal check
                if self.is_goal(child_state):
                    print(f"✓ Goal found at: {child_state.position}")
                    print(f"  Path length: {len(child.get_path_actions())}")
                    print(f"  Total cost: {child.path_cost}")
                    print(f"  Nodes expanded: {self.nodes_expanded}")
                    return child

                # Add to back of queue
                frontier.append(child)

        print("✗ No path found!")
        return None

    def _contains_state(self, frontier: deque, state) -> bool:
        """Check if frontier contains a node with the given state."""
        for node in frontier:
            if node.state == state:
                return True
        return False

    def get_search_tree(self) -> List[SearchTreeNode]:
        """Get the search tree for visualization."""
        return self.search_tree

    def get_explored_positions(self) -> List[Point]:
        """Get all explored positions."""
        return self.explored_positions

