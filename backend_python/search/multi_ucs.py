"""
Uniform Cost Search for Multi-Truck Delivery Problem.
Finds optimal solution by always expanding the lowest-cost node first.
"""
import heapq
from typing import List
from models import GridData, Point
from models.multi_state import MultiState
from models.node import Node
from search.multi_bfs import SearchResult
import time


class MultiUCS:
    """
    Multi-Truck Uniform Cost Search.
    
    Uses a priority queue to always expand the node with lowest path cost.
    Guarantees finding the optimal (lowest cost) solution.
    Similar to Dijkstra's algorithm for graphs.
    """
    
    def __init__(self, grid: GridData, stores: List[Point], customers: List[Point]):
        """
        Initialize multi-truck UCS.
        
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
        self.node_counter = 0  # For tie-breaking in priority queue
    
    def search(self) -> SearchResult:
        """
        Execute UCS to find optimal multi-truck delivery solution.
        
        Uses priority queue (min-heap) to always expand lowest-cost node first.
        Keeps track of best known cost to each state.
        
        Returns:
            SearchResult with optimal path, cost, and statistics
        """
        self.start_time = time.time()
        self.nodes_expanded = 0
        self.node_counter = 0
        
        # Create initial state
        initial_state = MultiState.create_initial(self.stores)
        initial_node = Node(initial_state, None, "START", 0)
        
        # Priority queue: (cost, counter, node)
        # Counter ensures FIFO ordering for nodes with same cost
        frontier = []
        heapq.heappush(frontier, (0, self.node_counter, initial_node))
        self.node_counter += 1
        
        # Track best known cost to each state
        # Key: state, Value: best cost found so far
        best_cost = {initial_state: 0}
        
        while frontier:
            # Pop node with lowest cost
            current_cost, _, node = heapq.heappop(frontier)
            state = node.state
            
            # Skip if we've already found a better path to this state
            if current_cost > best_cost.get(state, float('inf')):
                continue
            
            # Goal check
            if state.is_goal(len(self.customers)):
                elapsed_ms = (time.time() - self.start_time) * 1000
                return self._build_success_result(node, elapsed_ms)
            
            # Expand node
            self.nodes_expanded += 1
            
            # Generate successors
            for successor_node in self._get_successors(node):
                successor_state = successor_node.state
                successor_cost = successor_node.path_cost
                
                # Only add to frontier if this is a better path to successor
                if successor_cost < best_cost.get(successor_state, float('inf')):
                    best_cost[successor_state] = successor_cost
                    heapq.heappush(frontier, (successor_cost, self.node_counter, successor_node))
                    self.node_counter += 1
        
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
        
        Each successor has an associated path cost from the start.
        Movement actions increase cost based on traffic.
        Pickup and delivery actions have no cost.
        
        Args:
            node: Current node
            
        Returns:
            List of successor nodes with updated costs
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
                        # Pickup has no cost
                        new_node = Node(new_state, node, action, node.path_cost)
                        successors.append(new_node)
            
            # Case 2: Truck carrying package
            elif truck_pkg is not None:
                customer_pos = self.customers[truck_pkg]
                
                # Case 2a: At customer location - deliver and return
                if truck_pos == customer_pos:
                    new_state = state.deliver_and_return(truck_idx, self.stores)
                    action = f"T{truck_idx}: Deliver to C{truck_pkg} & Return"
                    # Delivery and return has no cost
                    new_node = Node(new_state, node, action, node.path_cost)
                    successors.append(new_node)
                
                # Case 2b: Not at customer - move toward customer
                else:
                    neighbors = self._get_valid_neighbors(truck_pos)
                    
                    for neighbor_pos, move_cost in neighbors:
                        new_state = state.move_truck(truck_idx, neighbor_pos)
                        direction = self._get_direction(truck_pos, neighbor_pos)
                        action = f"T{truck_idx}: Move {direction}"
                        # Movement has cost based on traffic
                        new_cost = node.path_cost + move_cost
                        new_node = Node(new_state, node, action, new_cost)
                        successors.append(new_node)
        
        return successors
    
    def _get_valid_neighbors(self, position: Point) -> List[tuple]:
        """
        Get valid neighboring cells with their movement costs.
        
        Considers traffic costs from grid data.
        Default cost is 1 if no traffic specified.
        
        Args:
            position: Current position
            
        Returns:
            List of (neighbor_position, cost) tuples
        """
        neighbors = []
        # Four directions: up, down, left, right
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
        
        Reconstructs the optimal solution path.
        
        Args:
            goal_node: Node representing goal state with optimal cost
            elapsed_ms: Time taken in milliseconds
            
        Returns:
            SearchResult with optimal solution information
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
            message=f"UCS found optimal solution for {len(self.customers)} customers using {len(self.stores)} trucks"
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


def find_multi_truck_path_ucs(grid: GridData, stores: List[Point], 
                               customers: List[Point]) -> SearchResult:
    """
    Find optimal multi-truck delivery path using Uniform Cost Search.
    
    UCS always expands the lowest-cost node first, guaranteeing
    the optimal solution in terms of total movement cost.
    
    Args:
        grid: Grid data with traffic costs
        stores: List of store locations (one truck per store)
        customers: List of customer locations
        
    Returns:
        SearchResult with optimal solution or failure
    """
    search = MultiUCS(grid, stores, customers)
    return search.search()
