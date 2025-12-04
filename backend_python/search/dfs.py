"""
Depth-First Search (DFS) algorithm implementation.
"""
from typing import List, Optional, Set
from models import GridData, Point, Node
from .generic_search import GenericSearch


class SearchTreeNode:
    """Node in the search tree for visualization."""
    def __init__(self, node: Node, parent: Optional[Node]):
        self.node = node
        self.parent = parent


class DepthFirstSearch(GenericSearch):
    """
    Depth-First Search (DFS).

    Explores as far as possible along each branch before backtracking.
    Uses LIFO stack.
    May not find the shortest path, but explores fewer nodes in some cases.
    """

    def __init__(self, grid_data: GridData, start: Point, target: Point):
        """Initialize DFS with grid and start/target positions."""
        super().__init__(grid_data, start, target)
        self.search_tree: List[SearchTreeNode] = []
        self.explored_positions: List[Point] = []
        self.explored: Set = set()

    def search(self) -> Optional[Node]:
        """
        Execute Depth-First Search.

        Returns:
            Node representing goal state if found, None otherwise
        """
        # Initialize
        initial_state = self.get_initial_state()
        root_node = Node(initial_state)

        # Check if already at goal
        if self.is_goal(initial_state):
            return root_node

        # Frontier: LIFO stack for DFS
        frontier = []  # Use list as stack
        frontier.append(root_node)

        # Track for visualization
        self.search_tree.append(SearchTreeNode(root_node, None))

        print(f"DFS starting from {self.start_position} to {self.target_position}")

        # Main search loop
        while frontier:
            # Remove from top (LIFO)
            current_node = frontier.pop()
            current_state = current_node.state

            # Skip if already explored
            if current_state in self.explored:
                continue

            print(f"Exploring: {current_state.position} (depth={current_node.depth}, cost={current_node.path_cost})")

            # Mark as explored
            self.explored.add(current_state)
            self.explored_positions.append(current_state.position)

            # Check goal before expanding
            if self.is_goal(current_state):
                print(f"✓ Goal found at: {current_state.position}")
                print(f"  Path length: {len(current_node.get_path_actions())}")
                print(f"  Total cost: {current_node.path_cost}")
                print(f"  Nodes expanded: {self.nodes_expanded}")
                return current_node

            # Expand
            children = self.expand(current_node)

            # Add children to frontier in reverse order to maintain left-to-right exploration
            # (because stack is LIFO, we add in reverse to pop in correct order)
            for i in range(len(children) - 1, -1, -1):
                child = children[i]
                child_state = child.state

                # Only add if not already explored
                if child_state not in self.explored:
                    # Track for visualization
                    self.search_tree.append(SearchTreeNode(child, current_node))
                    frontier.append(child)

        print("✗ No path found!")
        return None

    def get_search_tree(self) -> List[SearchTreeNode]:
        """Get the search tree for visualization."""
        return self.search_tree

    def get_explored_positions(self) -> List[Point]:
        """Get all explored positions."""
        return self.explored_positions

