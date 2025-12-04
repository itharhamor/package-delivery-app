"""
Breadth-First Search for Multi-Truck Delivery Problem.
Finds optimal solution minimizing total movement cost across all trucks.
"""
from collections import deque
from typing import List, Tuple, Optional
from models import GridData, Point
from models.multi_state import MultiState
from models.node import Node
import time


class SearchResult:
    """Result of a multi-truck search."""
    
    def __init__(self, success: bool, path: List[MultiState], actions: List[str],
                 cost: float, nodes_expanded: int, time_ms: float, 
                 truck_paths: dict, message: str = ""):
        self.success = success
        self.path = path
        self.actions = actions
        self.cost = cost
        self.nodes_expanded = nodes_expanded
        self.time_ms = time_ms
        self.truck_paths = truck_paths  # Dict[truck_index, List[Point]]
        self.message = message
    
    def to_dict(self) -> dict:
        """Convert to JSON-serializable dictionary."""
        # Convert truck_paths dict to array format expected by frontend
        truck_paths_array = []
        for truck_idx, positions in sorted(self.truck_paths.items()):
            path_strings = [f"{p.x},{p.y}" for p in positions]
            # Calculate cost for this truck (count movements)
            truck_cost = max(0, len(positions) - 1)  # movements = positions - 1
            truck_paths_array.append({
                'homeIndex': truck_idx,
                'path': path_strings,
                'cost': truck_cost
            })
        
        return {
            'success': self.success,
            'path': [str(s) for s in self.path],
            'actions': self.actions,
            'totalCost': self.cost,
            'cost': self.cost,  # Keep for backward compatibility
            'numTrucks': len(self.truck_paths),
            'nodesExpanded': self.nodes_expanded,
            'timeMs': self.time_ms,
            'truckPaths': truck_paths_array,
            'message': self.message
        }


class MultiBFS:
    """
    Multi-Truck Breadth-First Search.
    
    Strategy: One truck moves per state transition (sequential model).
    This ensures optimal solution with minimal branching factor.
    
    Successor Generation:
    1. For each truck at home with no package:
       - Pick up package for any undelivered customer
    2. For each truck carrying package:
       - Move to adjacent cell (if valid and not blocked)
       - If at customer destination: deliver and return home (one action)
    """
    
    def __init__(self, grid: GridData, stores: List[Point], customers: List[Point]):
        """
        Initialize multi-truck BFS.
        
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
    
    def search(self) -> SearchResult:
        """
        Execute BFS to find optimal multi-truck delivery solution.
        
        Returns:
            SearchResult with path, cost, and statistics
        """
        self.start_time = time.time()
        self.nodes_expanded = 0
        
        # Create initial state
        initial_state = MultiState.create_initial(self.stores)
        initial_node = Node(initial_state, None, "START", 0)
        
        # BFS data structures
        frontier = deque([initial_node])
        explored = {initial_state}
        
        while frontier:
            node = frontier.popleft()
            state = node.state
            
            # Goal check
            if state.is_goal(len(self.customers)):
                elapsed_ms = (time.time() - self.start_time) * 1000
                return self._build_success_result(node, elapsed_ms)
            
            # Expand node
            self.nodes_expanded += 1
            
            # Generate successors
            for successor_node in self._get_successors(node):
                successor_state = successor_node.state
                
                if successor_state not in explored:
                    explored.add(successor_state)
                    frontier.append(successor_node)
        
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
            message="No solution found"
        )
    
    def _get_successors(self, node: Node) -> List[Node]:
        """
        Generate all valid successor nodes.
        
        For each truck:
        - If at home with no package: can pick up any undelivered customer's package
        - If carrying package: can move to adjacent cells
        - If at customer destination: can deliver and return home
        
        Args:
            node: Current node
            
        Returns:
            List of successor nodes
        """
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
                        new_node = Node(new_state, node, action, node.path_cost)  # No cost for pickup
                        successors.append(new_node)
            
            # Case 2: Truck carrying package
            elif truck_pkg is not None:
                customer_pos = self.customers[truck_pkg]
                
                # Case 2a: At customer location - deliver and return
                if truck_pos == customer_pos:
                    new_state = state.deliver_and_return(truck_idx, self.stores)
                    action = f"T{truck_idx}: Deliver to C{truck_pkg} & Return"
                    new_node = Node(new_state, node, action, node.path_cost)  # No cost for return
                    successors.append(new_node)
                
                # Case 2b: Not at customer - move toward customer
                else:
                    # Get valid neighbors
                    neighbors = self._get_valid_neighbors(truck_pos)
                    
                    for neighbor_pos, move_cost in neighbors:
                        new_state = state.move_truck(truck_idx, neighbor_pos)
                        direction = self._get_direction(truck_pos, neighbor_pos)
                        action = f"T{truck_idx}: Move {direction}"
                        new_cost = node.path_cost + move_cost
                        new_node = Node(new_state, node, action, new_cost)
                        successors.append(new_node)
        
        return successors
    
    def _get_valid_neighbors(self, position: Point) -> List[Tuple[Point, int]]:
        """
        Get valid neighboring cells with their movement costs.
        
        Args:
            position: Current position
            
        Returns:
            List of (neighbor_position, cost) tuples
        """
        neighbors = []
        directions = [
            (0, 1),   # down
            (0, -1),  # up
            (1, 0),   # right
            (-1, 0)   # left
        ]
        
        for dx, dy in directions:
            new_x = position.x + dx
            new_y = position.y + dy
            new_pos = Point(new_x, new_y)
            
            # Check bounds
            if not (0 <= new_x < self.grid.m and 0 <= new_y < self.grid.n):
                continue
            
            # Check if edge exists and is not blocked
            edge_cost = self.grid.traffic.get((position, new_pos), None)
            if edge_cost is not None and edge_cost > 0:
                neighbors.append((new_pos, edge_cost))
        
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
        """
        Build success result from goal node.
        
        Args:
            goal_node: Node representing goal state
            elapsed_ms: Time taken in milliseconds
            
        Returns:
            SearchResult with path and statistics
        """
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
            message=f"Successfully delivered to all {len(self.customers)} customers using {len(self.stores)} trucks"
        )
    
    def _extract_truck_paths(self, state_path: List[MultiState]) -> dict:
        """
        Extract individual truck movement paths from state sequence.
        
        Args:
            state_path: List of states from initial to goal
            
        Returns:
            Dict mapping truck index to list of positions visited
        """
        truck_paths = {i: [] for i in range(len(self.stores))}
        
        for state in state_path:
            for truck_idx in range(len(self.stores)):
                pos = state.get_truck_position(truck_idx)
                # Only add if position changed or it's the first state
                if not truck_paths[truck_idx] or truck_paths[truck_idx][-1] != pos:
                    truck_paths[truck_idx].append(pos)
        
        return truck_paths


def find_multi_truck_path(grid: GridData, stores: List[Point], 
                          customers: List[Point]) -> SearchResult:
    """
    Find optimal multi-truck delivery path using BFS.
    
    Args:
        grid: Grid data with traffic costs
        stores: List of store locations (one truck per store)
        customers: List of customer locations
        
    Returns:
        SearchResult with solution or failure
    """
    search = MultiBFS(grid, stores, customers)
    return search.search()
