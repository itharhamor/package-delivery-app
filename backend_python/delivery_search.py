"""
Delivery Search - main search coordination module.
"""
from typing import List, Dict, Optional
import time
from models import GridData, Point, Node
from search import BreadthFirstSearch, DepthFirstSearch


class SearchResult:
    """Encapsulates search results."""

    def __init__(self, path: Optional[List[str]], cost: int, nodes_expanded: int,
                 execution_time: int, explored_positions: Optional[List[Point]] = None,
                 tree_data: Optional[List[Dict]] = None):
        """
        Initialize search result.

        Args:
            path: List of actions (up, down, left, right, tunnel)
            cost: Total path cost
            nodes_expanded: Number of nodes expanded during search
            execution_time: Execution time in milliseconds
            explored_positions: Positions explored during search
            tree_data: Tree structure data for visualization
        """
        self.path = path
        self.cost = cost
        self.nodes_expanded = nodes_expanded
        self.execution_time = execution_time
        self.explored_positions = explored_positions or []
        self.tree_data = tree_data or []

    def has_path(self) -> bool:
        """Check if a valid path was found."""
        return self.path is not None and len(self.path) > 0

    def to_dict(self) -> Dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            'path': self.path,
            'cost': self.cost,
            'nodesExpanded': self.nodes_expanded,
            'executionTime': self.execution_time,
            'exploredPositions': [{'x': p.x, 'y': p.y} for p in self.explored_positions],
            'treeData': self.tree_data
        }


def _log_edge_traffic(grid: GridData, x1: int, y1: int, x2: int, y2: int):
    """Log traffic information for debugging."""
    a = Point(x1, y1)
    b = Point(x2, y2)
    traffic = grid.get_traffic(a, b)
    print(f"Traffic {a} -> {b} = {traffic}")


def _build_tree_data(search_tree: List) -> List[Dict]:
    """Build tree data structure from search tree."""
    result = []
    for tree_node in search_tree:
        node_data = _build_node_map(tree_node.node, tree_node.parent)
        result.append(node_data)
    return result


def _build_node_map(node: Node, parent_node: Optional[Node]) -> Dict:
    """Build node map for tree visualization."""
    state = node.state
    node_data = {
        'position': {'x': state.position.x, 'y': state.position.y},
        'action': node.action,
        'cost': node.path_cost,
        'depth': node.depth
    }

    if parent_node is not None:
        parent_state = parent_node.state
        node_data['parent'] = {'x': parent_state.position.x, 'y': parent_state.position.y}

    return node_data


def _create_search(strategy: str, grid_data: GridData, start: Point, target: Point):
    """
    Create appropriate search algorithm instance.

    Args:
        strategy: Search algorithm name (BFS, DFS, etc.)
        grid_data: Grid data
        start: Start position
        target: Target position

    Returns:
        GenericSearch instance

    Raises:
        ValueError: If strategy is unknown or not yet implemented
    """
    strategy_upper = strategy.upper()

    # Log edge traffic for debugging
    _log_edge_traffic(grid_data, 1, 3, 2, 3)
    _log_edge_traffic(grid_data, 0, 3, 1, 3)
    _log_edge_traffic(grid_data, 2, 3, 3, 3)

    if strategy_upper in ['BF', 'BFS']:
        return BreadthFirstSearch(grid_data, start, target)
    elif strategy_upper in ['DF', 'DFS']:
        return DepthFirstSearch(grid_data, start, target)
    elif strategy_upper in ['ID', 'IDS']:
        raise NotImplementedError("Iterative Deepening not yet implemented")
    elif strategy_upper in ['UC', 'UCS']:
        raise NotImplementedError("Uniform Cost Search not yet implemented")
    elif strategy_upper in ['GR1', 'GREEDY']:
        raise NotImplementedError("Greedy 1 not yet implemented")
    elif strategy_upper == 'GR2':
        raise NotImplementedError("Greedy 2 not yet implemented")
    elif strategy_upper in ['AS1', 'ASTAR', 'A*']:
        raise NotImplementedError("A* 1 not yet implemented")
    elif strategy_upper == 'AS2':
        raise NotImplementedError("A* 2 not yet implemented")
    else:
        raise ValueError(f"Unknown strategy: {strategy}")


def find_path(grid_data: GridData, store: Point, customer: Point, strategy: str) -> SearchResult:
    """
    Find a path from store to customer using specified search algorithm.

    Args:
        grid_data: Grid data
        store: Store location
        customer: Customer location
        strategy: Search strategy name

    Returns:
        SearchResult with path and metadata
    """
    search = _create_search(strategy, grid_data, store, customer)

    start_time = time.time()
    result_node = search.search()
    end_time = time.time()

    execution_time_ms = int((end_time - start_time) * 1000)

    if result_node is None:
        return SearchResult(None, -1, search.get_nodes_expanded(), execution_time_ms, None, None)

    # Get visualization data if BFS or DFS
    explored_positions = None
    tree_data = None

    if isinstance(search, BreadthFirstSearch):
        explored_positions = search.get_explored_positions()
        tree_data = _build_tree_data(search.get_search_tree())
    elif isinstance(search, DepthFirstSearch):
        explored_positions = search.get_explored_positions()
        tree_data = _build_tree_data(search.get_search_tree())

    return SearchResult(
        result_node.get_path_actions(),
        result_node.path_cost,
        search.get_nodes_expanded(),
        execution_time_ms,
        explored_positions,
        tree_data
    )

