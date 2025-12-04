"""
Iterative Deepening Depth-First Search for Multi-Truck Delivery Problem.
Combines memory efficiency of DFS with completeness of BFS.
"""
from typing import List, Optional
from models import GridData, Point
from models.multi_state import MultiState
from models.node import Node
from search.multi_bfs import SearchResult
import time


class MultiIDDFS:
    """
    Multi-Truck Iterative Deepening Depth-First Search.
    
    Repeatedly performs depth-limited DFS with increasing depth limits.
    Guarantees finding the shallowest solution (in terms of number of actions).
    More memory efficient than BFS but does redundant work.
    """
    
    def __init__(self, grid: GridData, stores: List[Point], customers: List[Point]):
        """
        Initialize multi-truck IDDFS.
        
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
        Execute IDDFS to find multi-truck delivery solution.
        
        Performs DFS with increasing depth limits until solution is found.
        Each iteration explores deeper but starts from scratch.
        
        Returns:
            SearchResult with path, cost, and statistics
        """
        self.start_time = time.time()
        self.nodes_expanded = 0
        
        # Create initial state
        initial_state = MultiState.create_initial(self.stores)
        
        # Iteratively increase depth limit
        # Start small and gradually increase
        max_iterations = 100  # Prevent infinite loop
        
        for depth_limit in range(1, max_iterations):
            # Perform depth-limited DFS
            result = self._depth_limited_search(initial_state, depth_limit)
            
            # If solution found, return it
            if result is not None:
                elapsed_ms = (time.time() - self.start_time) * 1000
                return self._build_success_result(result, elapsed_ms)
            
            # Optional: add exponential backoff for deeper searches
            # This helps find solutions faster by increasing depth more aggressively
            if depth_limit > 20:
                depth_limit += 4  # Jump by 5 after depth 20
        
        # No solution found within max iterations
        elapsed_ms = (time.time() - self.start_time) * 1000
        return SearchResult(
            success=False,
            path=[],
            actions=[],
            cost=float('inf'),
            nodes_expanded=self.nodes_expanded,
            time_ms=elapsed_ms,
            truck_paths={},
            message=f"No solution found within {max_iterations} depth iterations"
        )
    
    def _depth_limited_search(self, initial_state: MultiState, depth_limit: int) -> Optional[Node]:
        """
        Perform depth-limited DFS.
        
        Explores all nodes up to the specified depth limit.
        Does not use an explored set - allows revisiting states at different depths.
        
        Args:
            initial_state: Starting state
            depth_limit: Maximum depth to search
            
        Returns:
            Goal node if found within depth limit, None otherwise
        """
        initial_node = Node(initial_state, None, "START", 0)
        
        # Stack contains (node, current_depth) tuples
        stack = [(initial_node, 0)]
        
        while stack:
            node, depth = stack.pop()
            state = node.state
            
            # Goal check
            if state.is_goal(len(self.customers)):
                return node
            
            # Expand node (count statistics)
            self.nodes_expanded += 1
            
            # If at depth limit, don't expand further
            if depth >= depth_limit:
                continue
            
            # Generate successors and add to stack
            # Each successor is at depth + 1
            successors = self._get_successors(node)
            for successor_node in successors:
                stack.append((successor_node, depth + 1))
        
        # No solution found at this depth limit
        return None
    
    def _get_successors(self, node: Node) -> List[Node]:
        """
        Generate all valid successor nodes.
        
        Same logic as BFS/DFS:
        - Trucks at home with no package can pick up
        - Trucks with package can move or deliver
        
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
        """
        Get valid neighboring cells with their movement costs.
        
        Args:
            position: Current position
            
        Returns:
            List of (neighbor_position, cost) tuples
        """
        neighbors = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        for dx, dy in directions:
            new_x = position.x + dx
            new_y = position.y + dy
            
            # Check bounds
            if 0 <= new_x < self.grid.m and 0 <= new_y < self.grid.n:
                neighbor_pos = Point(new_x, new_y)
                
                # Get traffic cost (default is 1)
                edge = (position, neighbor_pos)
                cost = self.grid.traffic.get(edge, 1)
                
                neighbors.append((neighbor_pos, cost))
        
        return neighbors
    
    def _get_direction(self, from_pos: Point, to_pos: Point) -> str:
        """
        Get direction string for movement.
        
        Args:
            from_pos: Starting position
            to_pos: Ending position
            
        Returns:
            Direction string (up/down/left/right)
        """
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
        
        Reconstructs the solution path from initial to goal state.
        
        Args:
            goal_node: Node representing goal state
            elapsed_ms: Time taken in milliseconds
            
        Returns:
            SearchResult with complete solution information
        """
        # Reconstruct path by following parent pointers
        path = []
        actions = []
        node = goal_node
        
        while node is not None:
            path.append(node.state)
            if node.action != "START":
                actions.append(node.action)
            node = node.parent
        
        # Reverse to get path from start to goal
        path.reverse()
        actions.reverse()
        
        # Extract individual truck paths from state sequence
        truck_paths = self._extract_truck_paths(path)
        
        return SearchResult(
            success=True,
            path=path,
            actions=actions,
            cost=goal_node.path_cost,
            nodes_expanded=self.nodes_expanded,
            time_ms=elapsed_ms,
            truck_paths=truck_paths,
            message=f"IDDFS found solution for {len(self.customers)} customers using {len(self.stores)} trucks"
        )
    
    def _extract_truck_paths(self, state_path: List[MultiState]) -> dict:
        """
        Extract individual truck movement paths from state sequence.
        
        Tracks each truck's position through the sequence of states.
        
        Args:
            state_path: List of states from initial to goal
            
        Returns:
            Dict mapping truck index to list of positions visited
        """
        truck_paths = {i: [] for i in range(len(self.stores))}
        
        for state in state_path:
            for truck_idx in range(len(self.stores)):
                pos = state.get_truck_position(truck_idx)
                # Only add if position changed (avoid duplicates)
                if not truck_paths[truck_idx] or truck_paths[truck_idx][-1] != pos:
                    truck_paths[truck_idx].append(pos)
        
        return truck_paths


def find_multi_truck_path_iddfs(grid: GridData, stores: List[Point], 
                                 customers: List[Point]) -> SearchResult:
    """
    Find multi-truck delivery path using Iterative Deepening DFS.
    
    IDDFS combines the space efficiency of DFS with the completeness
    and optimality (in terms of path length) of BFS.
    
    Args:
        grid: Grid data with traffic costs
        stores: List of store locations (one truck per store)
        customers: List of customer locations
        
    Returns:
        SearchResult with solution or failure
    """
    search = MultiIDDFS(grid, stores, customers)
    return search.search()
