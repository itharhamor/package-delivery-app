"""
Depth-First Search for Multi-Truck Delivery Problem.
Finds a solution (not necessarily optimal) using DFS.
"""
from typing import List, Set
from models import GridData, Point
from models.multi_state import MultiState
from models.node import Node
from search.multi_bfs import SearchResult
import time


class MultiDFS:
    """
    Multi-Truck Depth-First Search.
    
    Uses DFS to find a solution quickly, but not guaranteed to be optimal.
    """
    
    def __init__(self, grid: GridData, stores: List[Point], customers: List[Point]):
        """
        Initialize multi-truck DFS.
        
        Args:
            grid: Grid data with traffic costs
            stores: List of store locations (one truck per store)
            customers: List of customer locations to deliver to
        """
        self.grid = grid
        self.stores = stores
        self.customers = customers
        self.nodes_expanded = 0
        self.start_time = 0
        self.max_depth = 1000  # Prevent infinite recursion
    
    def search(self) -> SearchResult:
        """
        Execute DFS to find multi-truck delivery solution.
        
        Returns:
            SearchResult with path, cost, and statistics
        """
        self.start_time = time.time()
        self.nodes_expanded = 0
        
        # Create initial state
        initial_state = MultiState.create_initial(self.stores)
        initial_node = Node(initial_state, None, "START", 0)
        
        # Use stack for DFS (LIFO)
        stack = [initial_node]
        explored: Set[MultiState] = set()
        
        while stack:
            node = stack.pop()
            state = node.state
            
            # Skip if already explored
            if state in explored:
                continue
            
            # Mark as explored NOW (when we actually expand it)
            explored.add(state)
            
            # Goal check
            if state.is_goal(len(self.customers)):
                elapsed_ms = (time.time() - self.start_time) * 1000
                return self._build_success_result(node, elapsed_ms)
            
            # Expand node
            self.nodes_expanded += 1
            
            # Depth limit check
            depth = self._get_depth(node)
            if depth >= self.max_depth:
                continue
            
            # Generate successors - add to stack (no need to check explored here)
            successors = self._get_successors(node)
            for successor_node in successors:
                stack.append(successor_node)
        
        # No solution found
        elapsed_ms = (time.time() - self.start_time) * 1000
        return SearchResult(
            success=False,
            path=[],
            actions=[],
            cost=float('inf'),
            nodes_expanded=self.nodes_expanded,
            time_ms=elapsed_ms,
            truck_paths={},
            message="No solution found (DFS depth limit reached or no valid path)"
        )
    
    def _get_depth(self, node: Node) -> int:
        """Calculate depth of node in search tree."""
        depth = 0
        current = node
        while current.parent is not None:
            depth += 1
            current = current.parent
        return depth
    
    def _get_successors(self, node: Node) -> List[Node]:
        """Generate all valid successor nodes (same logic as BFS)."""
        state = node.state
        successors = []
        
        # Try actions for each truck
        for truck_idx in range(len(self.stores)):
            truck_pos = state.get_truck_position(truck_idx)
            truck_pkg = state.get_truck_package(truck_idx)
            
            # Case 1: Truck at home store with no package - can pick up
            if truck_pkg is None and state.is_truck_at_home(truck_idx, self.stores):
                for customer_idx in range(len(self.customers)):
                    if customer_idx not in state.delivered:
                        new_state = state.pickup_package(truck_idx, customer_idx)
                        action = f"T{truck_idx}: Pickup for C{customer_idx}"
                        new_node = Node(new_state, node, action, node.path_cost)
                        successors.append(new_node)
            
            # Case 2: Truck carrying package
            elif truck_pkg is not None:
                customer_pos = self.customers[truck_pkg]
                
                # Case 2a: At customer location - deliver and return
                if truck_pos == customer_pos:
                    new_state = state.deliver_and_return(truck_idx, self.stores)
                    action = f"T{truck_idx}: Deliver to C{truck_pkg} & Return"
                    new_node = Node(new_state, node, action, node.path_cost)
                    successors.append(new_node)
                
                # Case 2b: Not at customer - move toward customer
                else:
                    neighbors = self._get_valid_neighbors(truck_pos)
                    
                    for neighbor_pos, move_cost in neighbors:
                        new_state = state.move_truck(truck_idx, neighbor_pos)
                        direction = self._get_direction(truck_pos, neighbor_pos)
                        action = f"T{truck_idx}: Move {direction}"
                        new_cost = node.path_cost + move_cost
                        new_node = Node(new_state, node, action, new_cost)
                        successors.append(new_node)
        
        return successors
    
    def _get_valid_neighbors(self, position: Point) -> List[tuple]:
        """Get valid neighboring cells with their movement costs."""
        neighbors = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        for dx, dy in directions:
            new_x = position.x + dx
            new_y = position.y + dy
            
            # Check bounds
            if 0 <= new_x < self.grid.m and 0 <= new_y < self.grid.n:
                neighbor_pos = Point(new_x, new_y)
                
                # Check for traffic cost
                edge = (position, neighbor_pos)
                cost = self.grid.traffic.get(edge, 1)  # Default cost is 1
                
                neighbors.append((neighbor_pos, cost))
        
        return neighbors
    
    def _get_direction(self, from_pos: Point, to_pos: Point) -> str:
        """Get direction string for movement."""
        dx = to_pos.x - from_pos.x
        dy = to_pos.y - from_pos.y
        
        if dx > 0:
            return "right"
        elif dx < 0:
            return "left"
        elif dy > 0:
            return "down"
        elif dy < 0:
            return "up"
        return "none"
    
    def _build_success_result(self, goal_node: Node, elapsed_ms: float) -> SearchResult:
        """Build success result from goal node."""
        # Reconstruct path
        path = []
        actions = []
        node = goal_node
        
        while node is not None:
            path.append(node.state)
            if node.action != "START":
                actions.append(node.action)
            node = node.parent
        
        path.reverse()
        actions.reverse()
        
        # Extract individual truck paths
        truck_paths = self._extract_truck_paths(path)
        
        return SearchResult(
            success=True,
            path=path,
            actions=actions,
            cost=goal_node.path_cost,
            nodes_expanded=self.nodes_expanded,
            time_ms=elapsed_ms,
            truck_paths=truck_paths,
            message=f"DFS found solution for {len(self.customers)} customers using {len(self.stores)} trucks"
        )
    
    def _extract_truck_paths(self, state_path: List[MultiState]) -> dict:
        """Extract individual truck movement paths from state sequence."""
        truck_paths = {i: [] for i in range(len(self.stores))}
        
        for state in state_path:
            for truck_idx in range(len(self.stores)):
                pos = state.get_truck_position(truck_idx)
                if not truck_paths[truck_idx] or truck_paths[truck_idx][-1] != pos:
                    truck_paths[truck_idx].append(pos)
        
        return truck_paths


def find_multi_truck_path_dfs(grid: GridData, stores: List[Point], 
                               customers: List[Point]) -> SearchResult:
    """
    Find multi-truck delivery path using DFS.
    
    Args:
        grid: Grid data with traffic costs
        stores: List of store locations (one truck per store)
        customers: List of customer locations
        
    Returns:
        SearchResult with solution or failure
    """
    search = MultiDFS(grid, stores, customers)
    return search.search()
