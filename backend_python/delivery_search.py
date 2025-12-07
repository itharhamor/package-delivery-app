"""
Delivery Search - main search coordination module.
"""
from typing import List, Dict, Optional, Tuple, Union
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from models import GridData, Point, Node, Tunnel
from search import (BreadthFirstSearch, DepthFirstSearch, IterativeDeepeningSearch, 
                    UniformCostSearch, GreedySearch1, GreedySearch2, 
                    AStarSearch1, AStarSearch2)

# Available search strategies for AUTO mode
AVAILABLE_STRATEGIES = ['BF', 'DF', 'ID', 'UC', 'GR1', 'GR2', 'AS1', 'AS2']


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


def parse_initial_state(initialState: str) -> Tuple[int, int, int, int, List[Point], List[Point], List[Tunnel]]:
    """
    Parse initialState string to extract grid parameters.
    
    Format: "m;n;P;S;StoreX_1,StoreY_1,...;CustomerX_1,CustomerY_1,...;TunnelX_1,TunnelY_1,..."
    Extended format (optional stores): "m;n;P;S;StoreX_1,StoreY_1,...;CustomerX_1,CustomerY_1,...;TunnelX_1,TunnelY_1,..."
    
    Args:
        initialState: String containing grid parameters
        
    Returns:
        Tuple of (m, n, P, S, stores, customers, tunnels)
        Note: stores list may be empty if not provided - will be determined separately
    """
    parts = initialState.split(';')
    
    if len(parts) < 4:
        raise ValueError(f"Invalid initialState format: expected at least 4 parts, got {len(parts)}")
    
    m = int(parts[0])
    n = int(parts[1])
    P = int(parts[2])
    S = int(parts[3])
    
    stores = []
    customers = []
    tunnels = []
    
    # Determine format: if we have 7 parts, it's extended format with stores
    # Otherwise, it's the old format without stores
    has_stores_in_format = len(parts) >= 7
    
    # Parse stores (if provided in extended format)
    if has_stores_in_format and len(parts) > 4 and parts[4]:
        store_str = parts[4]
        store_coords = store_str.split(',')
        if len(store_coords) % 2 == 0 and len(store_coords) > 0:
            # Valid store coordinates
            for i in range(0, len(store_coords), 2):
                x = int(store_coords[i])
                y = int(store_coords[i + 1])
                stores.append(Point(x, y))
    
    # Parse customers (if provided)
    # If stores were provided in format, customers are in parts[5], otherwise parts[4]
    customer_idx = 5 if has_stores_in_format else 4
    if len(parts) > customer_idx and parts[customer_idx]:
        customer_str = parts[customer_idx]
        customer_coords = customer_str.split(',')
        if len(customer_coords) % 2 != 0:
            raise ValueError(f"Invalid customer coordinates: expected pairs, got {len(customer_coords)} values")
        for i in range(0, len(customer_coords), 2):
            x = int(customer_coords[i])
            y = int(customer_coords[i + 1])
            customers.append(Point(x, y))
    
    # Parse tunnels (if provided)
    # If stores were provided in format, tunnels are in parts[6], otherwise parts[5]
    tunnel_idx = 6 if has_stores_in_format else 5
    if len(parts) > tunnel_idx and parts[tunnel_idx]:
        tunnel_str = parts[tunnel_idx]
        tunnel_coords = tunnel_str.split(',')
        if len(tunnel_coords) % 4 != 0:
            raise ValueError(f"Invalid tunnel coordinates: expected quadruples, got {len(tunnel_coords)} values")
        for i in range(0, len(tunnel_coords), 4):
            x1 = int(tunnel_coords[i])
            y1 = int(tunnel_coords[i + 1])
            x2 = int(tunnel_coords[i + 2])
            y2 = int(tunnel_coords[i + 3])
            tunnels.append(Tunnel(Point(x1, y1), Point(x2, y2)))
    
    return (m, n, P, S, stores, customers, tunnels)


def parse_traffic(traffic_str: str) -> Dict[Tuple[Point, Point], int]:
    """
    Parse traffic string to extract edge costs.
    
    Format: "SrcX_1,SrcY_1,DstX_1,DstY_1,Traffic_1;SrcX_2,SrcY_2,DstX_2,DstY_2,Traffic_2;..."
    
    Args:
        traffic_str: String containing traffic information
        
    Returns:
        Dictionary mapping (from_point, to_point) -> traffic level
        Traffic level 0 indicates blocked road
    """
    traffic_dict = {}
    
    if not traffic_str or not traffic_str.strip():
        return traffic_dict
    
    segments = traffic_str.split(';')
    
    for segment in segments:
        if not segment.strip():
            continue
        
        coords = segment.split(',')
        if len(coords) != 5:
            raise ValueError(f"Invalid traffic segment: expected 5 values, got {len(coords)}")
        
        src_x = int(coords[0])
        src_y = int(coords[1])
        dst_x = int(coords[2])
        dst_y = int(coords[3])
        traffic_level = int(coords[4])
        
        from_point = Point(src_x, src_y)
        to_point = Point(dst_x, dst_y)
        
        traffic_dict[(from_point, to_point)] = traffic_level
    
    return traffic_dict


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
    elif strategy_upper in ['ID', 'IDS', 'IDDFS']:
        return IterativeDeepeningSearch(grid_data, start, target)
    elif strategy_upper in ['UC', 'UCS']:
        return UniformCostSearch(grid_data, start, target)
    elif strategy_upper == 'GR1':
        return GreedySearch1(grid_data, start, target)
    elif strategy_upper == 'GR2':
        return GreedySearch2(grid_data, start, target)
    elif strategy_upper in ['AS1', 'ASTAR', 'A*']:
        return AStarSearch1(grid_data, start, target)
    elif strategy_upper == 'AS2':
        return AStarSearch2(grid_data, start, target)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")


def path(grid_data: GridData, store: Point, customer: Point, strategy: str) -> str:
    """
    Find a path from store to customer using specified search algorithm.
    Returns string format: "plan;cost;nodesExpanded"

    Args:
        grid_data: Grid data
        store: Store location
        customer: Customer location
        strategy: Search strategy name

    Returns:
        String in format "plan;cost;nodesExpanded" where:
        - plan: comma-separated actions (e.g., "up,down,left,up,tunnel,right")
        - cost: total path cost (integer)
        - nodesExpanded: number of nodes expanded (integer)
    """
    search = _create_search(strategy, grid_data, store, customer)

    result_node = search.search()

    if result_node is None:
        return ";-1;0"

    # Get path actions as comma-separated string
    actions = result_node.get_path_actions()
    plan = ",".join(actions) if actions else ""

    # Format: plan;cost;nodesExpanded
    return f"{plan};{result_node.path_cost};{search.get_nodes_expanded()}"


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

    # Get visualization data for all search types that support it
    explored_positions = None
    tree_data = None

    if isinstance(search, (BreadthFirstSearch, DepthFirstSearch, IterativeDeepeningSearch, 
                          UniformCostSearch, GreedySearch1, GreedySearch2, 
                          AStarSearch1, AStarSearch2)):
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


def assign_trucks_to_customers(grid_data: GridData, stores: List[Point], customers: List[Point], strategy: str, truck_strategies: Optional[Dict[int, str]] = None) -> List[Tuple[int, int]]:
    """
    Find optimal assignment of trucks to customers to minimize total cost.
    
    Args:
        grid_data: Grid data
        stores: List of store locations (truck starting points)
        customers: List of customer locations
        strategy: Search strategy to use (used if truck_strategies not provided)
        truck_strategies: Optional dictionary mapping truck_index -> strategy for per-truck strategies
        
    Returns:
        List of (store_index, customer_index) tuples representing assignments
    """
    num_stores = len(stores)
    num_customers = len(customers)
    
    if num_customers == 0:
        return []
    
    # Helper function to compute path cost for a single store-customer pair
    def compute_path_cost(args):
        store_idx, store, customer_idx, customer = args
        # Use per-truck strategy if provided, otherwise use single strategy
        truck_strategy = truck_strategies.get(store_idx, strategy) if truck_strategies else strategy
        path_result = path(grid_data, store, customer, truck_strategy)
        # Parse cost from "plan;cost;nodesExpanded"
        parts = path_result.split(';')
        if len(parts) >= 2:
            try:
                cost = int(parts[1])
                if cost < 0:  # No path found
                    cost = float('inf')
            except ValueError:
                cost = float('inf')
        else:
            cost = float('inf')
        return (store_idx, customer_idx, cost)
    
    # Compute cost matrix concurrently: cost[i][j] = cost for truck i to deliver to customer j
    # Create all task arguments
    tasks = [
        (store_idx, store, customer_idx, customer)
        for store_idx, store in enumerate(stores)
        for customer_idx, customer in enumerate(customers)
    ]
    
    # Initialize cost matrix with infinity
    cost_matrix = [[float('inf') for _ in range(num_customers)] for _ in range(num_stores)]
    
    # Execute path computations concurrently
    with ThreadPoolExecutor(max_workers=min(len(tasks), 16)) as executor:
        # Submit all tasks
        future_to_task = {executor.submit(compute_path_cost, task): task for task in tasks}
        
        # Collect results as they complete
        for future in as_completed(future_to_task):
            try:
                store_idx, customer_idx, cost = future.result()
                cost_matrix[store_idx][customer_idx] = cost
            except Exception as e:
                # If computation fails, cost remains infinity
                print(f"Error computing path cost: {e}")
                pass
    
    # For small instances, use exhaustive search to find optimal assignment
    # For larger instances, use greedy assignment
    if num_stores <= 3 and num_customers <= 10:
        # Try all possible assignments (each customer assigned to one truck)
        # Since trucks can make multiple deliveries, we need to find the assignment
        # that minimizes total cost
        
        # Generate all possible assignments
        # Each customer can be assigned to any truck
        # We'll use a recursive approach to try all combinations
        best_assignment = None
        best_cost = float('inf')
        
        def try_assignments(remaining_customers: List[int], current_assignment: List[Tuple[int, int]], current_cost: float):
            nonlocal best_assignment, best_cost
            
            if not remaining_customers:
                # All customers assigned
                if current_cost < best_cost:
                    best_cost = current_cost
                    best_assignment = current_assignment.copy()
                return
            
            customer_idx = remaining_customers[0]
            remaining = remaining_customers[1:]
            
            # Try assigning this customer to each truck
            for store_idx in range(num_stores):
                cost = cost_matrix[store_idx][customer_idx]
                if cost == float('inf'):
                    continue  # Skip if no path
                
                new_assignment = current_assignment + [(store_idx, customer_idx)]
                new_cost = current_cost + cost
                
                try_assignments(remaining, new_assignment, new_cost)
        
        try_assignments(list(range(num_customers)), [], 0.0)
        
        if best_assignment is None:
            # Fallback: greedy assignment
            return _greedy_assignment(cost_matrix, num_stores, num_customers)
        
        return best_assignment
    else:
        # Use greedy assignment for larger instances
        return _greedy_assignment(cost_matrix, num_stores, num_customers)


def evaluate_strategy_for_truck(grid_data: GridData, store: Point, customers: List[Point], strategy: str) -> Tuple[str, float]:
    """
    Evaluate a strategy for a specific truck by computing average cost to all customers.
    
    Args:
        grid_data: Grid data
        store: Store location (truck starting point)
        customers: List of customer locations
        strategy: Search strategy to evaluate
        
    Returns:
        Tuple of (strategy, average_cost)
        - strategy: The strategy that was evaluated
        - average_cost: Average cost from this store to all customers (float('inf') if no valid paths)
    """
    if not customers:
        return (strategy, float('inf'))
    
    try:
        total_cost = 0.0
        valid_paths = 0
        
        # Compute path cost to each customer
        for customer in customers:
            path_result = path(grid_data, store, customer, strategy)
            parts = path_result.split(';')
            
            if len(parts) >= 2:
                try:
                    cost = int(parts[1])
                    if cost >= 0:  # Valid path found
                        total_cost += cost
                        valid_paths += 1
                except ValueError:
                    pass  # Skip invalid costs
        
        # Calculate average cost
        if valid_paths > 0:
            average_cost = total_cost / valid_paths
            return (strategy, average_cost)
        else:
            return (strategy, float('inf'))
    
    except Exception as e:
        print(f"Error evaluating strategy {strategy} for truck at {store}: {e}")
        return (strategy, float('inf'))


def select_best_strategy_per_truck(grid_data: GridData, stores: List[Point], customers: List[Point]) -> Dict[int, str]:
    """
    Select best strategy for each truck independently.
    
    Args:
        grid_data: Grid data
        stores: List of store locations
        customers: List of customer locations
        
    Returns:
        Dictionary mapping truck_index -> best_strategy
        Example: {0: 'BF', 1: 'UC'} means Truck 0 uses BFS, Truck 1 uses UCS
    """
    if not customers:
        # Return default strategy for all trucks
        return {i: 'BF' for i in range(len(stores))}
    
    truck_strategies = {}
    
    # Evaluate strategies for each truck concurrently
    for truck_idx, store in enumerate(stores):
        # Evaluate all strategies for this truck
        results = []
        
        with ThreadPoolExecutor(max_workers=min(len(AVAILABLE_STRATEGIES), 8)) as executor:
            # Submit all strategy evaluations for this truck
            future_to_strategy = {
                executor.submit(evaluate_strategy_for_truck, grid_data, store, customers, strategy): strategy
                for strategy in AVAILABLE_STRATEGIES
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_strategy):
                strategy = future_to_strategy[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    print(f"Error evaluating strategy {strategy} for truck {truck_idx}: {e}")
                    results.append((strategy, float('inf')))
        
        # Find best strategy for this truck (minimum average cost)
        best_strategy = 'BF'  # Default fallback
        best_cost = float('inf')
        
        for strategy, avg_cost in results:
            if avg_cost < best_cost:
                best_cost = avg_cost
                best_strategy = strategy
        
        truck_strategies[truck_idx] = best_strategy
        
        if best_cost == float('inf'):
            print(f"Warning: All strategies failed for truck {truck_idx}, defaulting to BF")
        else:
            print(f"Truck {truck_idx} (Store {store}): Selected strategy {best_strategy} (avg cost: {best_cost:.2f})")
    
    return truck_strategies


def evaluate_strategy_cost(grid_data: GridData, stores: List[Point], customers: List[Point], strategy: str) -> Tuple[str, float, List[Tuple[int, int]]]:
    """
    Evaluate a strategy by computing total cost of truck-customer assignments.
    
    Args:
        grid_data: Grid data
        stores: List of store locations
        customers: List of customer locations
        strategy: Search strategy to evaluate
        
    Returns:
        Tuple of (strategy, total_cost, assignments)
        - strategy: The strategy that was evaluated
        - total_cost: Sum of all assignment costs (float('inf') if no valid assignments)
        - assignments: List of (store_idx, customer_idx) tuples
    """
    try:
        # Get assignments for this strategy
        assignments = assign_trucks_to_customers(grid_data, stores, customers, strategy)
        
        if not assignments:
            return (strategy, float('inf'), [])
        
        # Compute total cost by summing costs of all assignments
        total_cost = 0.0
        for store_idx, customer_idx in assignments:
            store = stores[store_idx]
            customer = customers[customer_idx]
            
            # Get path cost for this assignment
            path_result = path(grid_data, store, customer, strategy)
            parts = path_result.split(';')
            
            if len(parts) >= 2:
                try:
                    cost = int(parts[1])
                    if cost < 0:  # No path found
                        return (strategy, float('inf'), assignments)
                    total_cost += cost
                except ValueError:
                    return (strategy, float('inf'), assignments)
            else:
                return (strategy, float('inf'), assignments)
        
        return (strategy, total_cost, assignments)
    
    except Exception as e:
        print(f"Error evaluating strategy {strategy}: {e}")
        return (strategy, float('inf'), [])


def select_best_strategy(grid_data: GridData, stores: List[Point], customers: List[Point]) -> str:
    """
    Select the best strategy by evaluating all available strategies and choosing the one with minimum cost.
    
    Args:
        grid_data: Grid data
        stores: List of store locations
        customers: List of customer locations
        
    Returns:
        The strategy name (from AVAILABLE_STRATEGIES) that produces minimum total cost.
        Returns 'BF' (BFS) as fallback if all strategies fail.
    """
    if not customers:
        return 'BF'  # Default fallback
    
    # Evaluate all strategies concurrently
    results = []
    
    with ThreadPoolExecutor(max_workers=min(len(AVAILABLE_STRATEGIES), 8)) as executor:
        # Submit all strategy evaluations
        future_to_strategy = {
            executor.submit(evaluate_strategy_cost, grid_data, stores, customers, strategy): strategy
            for strategy in AVAILABLE_STRATEGIES
        }
        
        # Collect results as they complete
        for future in as_completed(future_to_strategy):
            strategy = future_to_strategy[future]
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                print(f"Error evaluating strategy {strategy}: {e}")
                results.append((strategy, float('inf'), []))
    
    # Find strategy with minimum cost
    best_strategy = 'BF'  # Default fallback
    best_cost = float('inf')
    
    for strategy, total_cost, assignments in results:
        if total_cost < best_cost:
            best_cost = total_cost
            best_strategy = strategy
    
    # If all strategies failed (all costs are infinity), return default
    if best_cost == float('inf'):
        print("Warning: All strategies failed, defaulting to BF")
        return 'BF'
    
    print(f"AUTO strategy selected: {best_strategy} with total cost: {best_cost}")
    return best_strategy


def _greedy_assignment(cost_matrix: List[List[float]], num_stores: int, num_customers: int) -> List[Tuple[int, int]]:
    """
    Greedy assignment: assign each customer to the truck with lowest cost.
    
    Args:
        cost_matrix: cost_matrix[i][j] = cost for truck i to deliver to customer j
        num_stores: Number of stores/trucks
        num_customers: Number of customers
        
    Returns:
        List of (store_index, customer_index) tuples
    """
    assignments = []
    assigned_customers = set()
    
    # Sort all (store, customer) pairs by cost
    pairs = []
    for store_idx in range(num_stores):
        for customer_idx in range(num_customers):
            cost = cost_matrix[store_idx][customer_idx]
            if cost != float('inf'):
                pairs.append((cost, store_idx, customer_idx))
    
    # Sort by cost
    pairs.sort()
    
    # Greedily assign customers to trucks
    for cost, store_idx, customer_idx in pairs:
        if customer_idx not in assigned_customers:
            assignments.append((store_idx, customer_idx))
            assigned_customers.add(customer_idx)
    
    return assignments


def _print_grid_visualization(grid_data: GridData, stores: List[Point], customers: List[Point], 
                              truck_positions: Dict[int, Point] = None):
    """
    Print grid visualization to console.
    
    Args:
        grid_data: Grid data
        stores: List of store locations
        customers: List of customer locations
        truck_positions: Optional dict mapping truck index to current position
    """
    if truck_positions is None:
        truck_positions = {}
    
    print("\nGrid Visualization:")
    print("  ", end="")
    for x in range(grid_data.m):
        print(f"{x:2}", end="")
    print()
    
    for y in range(grid_data.n - 1, -1, -1):
        print(f"{y:2}", end="")
        for x in range(grid_data.m):
            pos = Point(x, y)
            symbol = "."
            
            # Check if it's a store
            for store_idx, store in enumerate(stores):
                if pos == store:
                    symbol = f"S{store_idx}"
                    break
            
            # Check if it's a customer
            if symbol == ".":
                for customer_idx, customer in enumerate(customers):
                    if pos == customer:
                        symbol = f"C{customer_idx}"
                        break
            
            # Check if truck is here
            if symbol == ".":
                for truck_idx, truck_pos in truck_positions.items():
                    if pos == truck_pos:
                        symbol = f"T{truck_idx}"
                        break
            
            print(f"{symbol:>3}", end="")
        print()
    print()


def plan(initialState: str, traffic: str, strategy: str, visualize: bool = False) -> Tuple[str, Union[str, Dict[int, str]]]:
    """
    Find the final plan including which truck will deliver which products.
    
    Args:
        initialState: String with format "m;n;P;S;CustomerX_1,CustomerY_1,...;TunnelX_1,TunnelY_1,..."
        traffic: String with format "SrcX_1,SrcY_1,DstX_1,DstY_1,Traffic_1;..."
        strategy: Search strategy (BF, DF, ID, UC, GR1, GR2, AS1, AS2, AUTO, AUTO_PER_TRUCK)
        visualize: If True, print grid visualization to console
        
    Returns:
        Tuple of (plan_output, selected_strategy_info) where:
        - plan_output: String showing pairs of (store, destination) and path output for each trip.
          Format: "(store_idx,customer_idx);plan;cost;nodesExpanded" per line
        - selected_strategy_info: 
          - If AUTO: string with selected strategy
          - If AUTO_PER_TRUCK: dictionary {truck_idx: strategy}
          - Otherwise: same as input strategy
    """
    # Parse inputs
    m, n, P, S, stores_list, customers, tunnels = parse_initial_state(initialState)
    traffic_dict = parse_traffic(traffic)
    
    # Create GridData object
    grid_data = GridData(m, n)
    grid_data.customers = customers
    grid_data.tunnels = tunnels
    grid_data.traffic = traffic_dict
    
    # Determine store locations
    # Since stores are not in initialState, we need to determine them
    # For now, we'll use the first S positions as stores (0,0), (0,1), etc.
    # Or we could use a more sophisticated approach
    stores = []
    if len(stores_list) > 0:
        stores = stores_list
    else:
        # Generate default store positions (first S positions in grid)
        store_count = 0
        for y in range(n):
            for x in range(m):
                if store_count >= S:
                    break
                pos = Point(x, y)
                # Make sure it's not a customer location
                if pos not in customers:
                    stores.append(pos)
                    store_count += 1
                if store_count >= S:
                    break
            if store_count >= S:
                break
    
    if len(stores) < S:
        raise ValueError(f"Could not determine {S} store locations. Only found {len(stores)}")
    
    grid_data.stores = stores
    
    # Handle AUTO and AUTO_PER_TRUCK strategies
    selected_strategy = strategy
    truck_strategies = None
    selected_strategy_info: Union[str, Dict[int, str]] = strategy
    
    if strategy.upper() == 'AUTO':
        if visualize:
            print(f"\n=== AUTO Strategy: Evaluating all strategies ===")
        selected_strategy = select_best_strategy(grid_data, stores, customers)
        selected_strategy_info = selected_strategy
        if visualize:
            print(f"Selected strategy: {selected_strategy}")
    
    elif strategy.upper() == 'AUTO_PER_TRUCK':
        if visualize:
            print(f"\n=== AUTO_PER_TRUCK: Evaluating strategies per truck ===")
        truck_strategies = select_best_strategy_per_truck(grid_data, stores, customers)
        selected_strategy_info = truck_strategies
        if visualize:
            print(f"Selected strategies per truck: {truck_strategies}")
        # Use first truck's strategy as default for any edge cases
        selected_strategy = truck_strategies.get(0, 'BF') if truck_strategies else 'BF'
    
    if visualize:
        print(f"\n=== Planning with {S} trucks and {P} customers ===")
        if truck_strategies:
            print(f"Strategies per truck: {truck_strategies}")
        else:
            print(f"Strategy: {selected_strategy}")
        print(f"Stores: {stores}")
        print(f"Customers: {customers}")
        _print_grid_visualization(grid_data, stores, customers)
    
    # Find optimal truck-customer assignments
    # Pass truck_strategies if per-truck mode is used
    assignments = assign_trucks_to_customers(grid_data, stores, customers, selected_strategy, truck_strategies)
    
    if not assignments:
        return ""
    
    # Helper function to compute path for a single assignment
    def compute_assignment_path(assignment):
        store_idx, customer_idx = assignment
        store = stores[store_idx]
        customer = customers[customer_idx]
        
        # Use per-truck strategy if available, otherwise use selected_strategy
        truck_strategy = truck_strategies.get(store_idx, selected_strategy) if truck_strategies else selected_strategy
        
        # Get path for this assignment
        path_result = path(grid_data, store, customer, truck_strategy)
        
        # Format: "(store_idx,customer_idx);plan;cost;nodesExpanded"
        output_line = f"({store_idx},{customer_idx});{path_result}"
        
        if visualize:
            print(f"\nTruck {store_idx} delivering to Customer {customer_idx}")
            print(f"  From: {store} To: {customer}")
            # Parse and display path
            parts = path_result.split(';')
            if len(parts) >= 1:
                plan_str = parts[0]
                if plan_str:
                    actions = plan_str.split(',')
                    print(f"  Path: {len(actions)} actions")
                    for step, action in enumerate(actions, 1):
                        print(f"    Step {step}: {action}")
            if len(parts) >= 2:
                cost = parts[1]
                print(f"  Cost: {cost}")
            if len(parts) >= 3:
                nodes = parts[2]
                print(f"  Nodes Expanded: {nodes}")
        
        return output_line
    
    # Build output string concurrently
    output_lines = []
    
    # Execute path computations concurrently for all assignments
    with ThreadPoolExecutor(max_workers=min(len(assignments), 16)) as executor:
        # Submit all tasks
        future_to_assignment = {
            executor.submit(compute_assignment_path, assignment): assignment
            for assignment in assignments
        }
        
        # Collect results in order (maintain assignment order)
        results = {}
        for future in as_completed(future_to_assignment):
            assignment = future_to_assignment[future]
            try:
                output_line = future.result()
                results[assignment] = output_line
            except Exception as e:
                print(f"Error computing path for assignment {assignment}: {e}")
                # Create error output line
                store_idx, customer_idx = assignment
                results[assignment] = f"({store_idx},{customer_idx});;-1;0"
        
        # Reconstruct output in assignment order
        for assignment in assignments:
            output_lines.append(results[assignment])
    
    if visualize:
        print("\n=== Plan Complete ===")
    
    # Join all lines with newlines
    plan_output = "\n".join(output_lines)
    return (plan_output, selected_strategy_info)

