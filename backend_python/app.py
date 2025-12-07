"""
HTTP API Server for Package Delivery System.
Uses Flask for HTTP server and JSON communication.
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import traceback
from models import GridData, Point, Tunnel
from delivery_search import find_path, plan
from search.multi_bfs import find_multi_truck_path
from search.multi_dfs import find_multi_truck_path_dfs
from search.multi_iddfs import find_multi_truck_path_iddfs
from search.multi_ucs import find_multi_truck_path_ucs
from util.test_grids import TestGrids


app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Store current grid data
current_grid_data = None


def parse_grid_data(grid_dict: dict) -> GridData:
    """
    Parse grid data from JSON dictionary.

    Args:
        grid_dict: Dictionary containing grid data

    Returns:
        GridData object
    """
    m = grid_dict.get('m', 5)
    n = grid_dict.get('n', 5)
    grid = GridData(m, n)

    # Parse stores
    if 'stores' in grid_dict:
        for store_data in grid_dict['stores']:
            grid.stores.append(Point(store_data['x'], store_data['y']))

    # Parse customers
    if 'customers' in grid_dict:
        for customer_data in grid_dict['customers']:
            grid.customers.append(Point(customer_data['x'], customer_data['y']))

    # Parse tunnels
    if 'tunnels' in grid_dict:
        for tunnel_data in grid_dict['tunnels']:
            a = Point(tunnel_data['a']['x'], tunnel_data['a']['y'])
            b = Point(tunnel_data['b']['x'], tunnel_data['b']['y'])
            grid.tunnels.append(Tunnel(a, b))

    # Parse traffic
    if 'traffic' in grid_dict:
        for traffic_entry in grid_dict['traffic']:
            from_point = Point(traffic_entry['from']['x'], traffic_entry['from']['y'])
            to_point = Point(traffic_entry['to']['x'], traffic_entry['to']['y'])
            cost = traffic_entry['cost']
            # Roads are bidirectional - set both directions
            grid.traffic[(from_point, to_point)] = cost
            grid.traffic[(to_point, from_point)] = cost

    return grid


def grid_to_dict(grid: GridData) -> dict:
    """
    Convert GridData to JSON-serializable dictionary.

    Args:
        grid: GridData object

    Returns:
        Dictionary representation
    """
    return {
        'm': grid.m,
        'n': grid.n,
        'stores': [{'x': s.x, 'y': s.y} for s in grid.stores],
        'customers': [{'x': c.x, 'y': c.y} for c in grid.customers],
        'tunnels': [{'a': {'x': t.a.x, 'y': t.a.y}, 'b': {'x': t.b.x, 'y': t.b.y}} for t in grid.tunnels],
        'traffic': [
            {'from': {'x': k[0].x, 'y': k[0].y}, 'to': {'x': k[1].x, 'y': k[1].y}, 'cost': v}
            for k, v in grid.traffic.items()
        ]
    }


def grid_to_initial_state_string(grid: GridData) -> str:
    """
    Convert GridData to initialState string format for plan() function.
    
    Extended Format: "m;n;P;S;StoreX_1,StoreY_1,...;CustomerX_1,CustomerY_1,...;TunnelX_1,TunnelY_1,..."
    
    Args:
        grid: GridData object
        
    Returns:
        String in initialState format
    """
    m = grid.m
    n = grid.n
    P = len(grid.customers)  # Number of packages/customers
    S = len(grid.stores)  # Number of stores/trucks
    
    # Build store coordinates string
    store_coords = []
    for store in grid.stores:
        store_coords.append(str(store.x))
        store_coords.append(str(store.y))
    store_str = ','.join(store_coords) if store_coords else ''
    
    # Build customer coordinates string
    customer_coords = []
    for customer in grid.customers:
        customer_coords.append(str(customer.x))
        customer_coords.append(str(customer.y))
    customer_str = ','.join(customer_coords) if customer_coords else ''
    
    # Build tunnel coordinates string
    tunnel_coords = []
    for tunnel in grid.tunnels:
        tunnel_coords.append(str(tunnel.a.x))
        tunnel_coords.append(str(tunnel.a.y))
        tunnel_coords.append(str(tunnel.b.x))
        tunnel_coords.append(str(tunnel.b.y))
    tunnel_str = ','.join(tunnel_coords) if tunnel_coords else ''
    
    # Extended format: "m;n;P;S;stores;customers;tunnels"
    return f"{m};{n};{P};{S};{store_str};{customer_str};{tunnel_str}"


def grid_to_traffic_string(grid: GridData) -> str:
    """
    Convert GridData traffic to traffic string format for plan() function.
    
    Format: "SrcX_1,SrcY_1,DstX_1,DstY_1,Traffic_1;SrcX_2,SrcY_2,DstX_2,DstY_2,Traffic_2;..."
    
    Args:
        grid: GridData object
        
    Returns:
        String in traffic format
    """
    traffic_segments = []
    for (from_point, to_point), cost in grid.traffic.items():
        segment = f"{from_point.x},{from_point.y},{to_point.x},{to_point.y},{cost}"
        traffic_segments.append(segment)
    
    return ';'.join(traffic_segments)


def actions_to_positions(actions: list, start_point: Point, grid_data: GridData) -> list:
    """
    Convert list of actions to list of position strings.
    
    Args:
        actions: List of action strings (up, down, left, right, tunnel)
        start_point: Starting position
        grid_data: GridData object (needed for tunnel lookups)
        
    Returns:
        List of position strings in format "x,y"
    """
    positions = [f"{start_point.x},{start_point.y}"]
    current_x = start_point.x
    current_y = start_point.y
    
    for action in actions:
        action_lower = action.lower().strip()
        
        if action_lower == 'up':
            current_y += 1
        elif action_lower == 'down':
            current_y -= 1
        elif action_lower == 'left':
            current_x -= 1
        elif action_lower == 'right':
            current_x += 1
        elif action_lower == 'tunnel':
            # Find tunnel exit point
            current_pos = Point(current_x, current_y)
            tunnel_found = False
            
            for tunnel in grid_data.tunnels:
                if tunnel.a == current_pos:
                    current_x = tunnel.b.x
                    current_y = tunnel.b.y
                    tunnel_found = True
                    break
                elif tunnel.b == current_pos:
                    current_x = tunnel.a.x
                    current_y = tunnel.a.y
                    tunnel_found = True
                    break
            
            if not tunnel_found:
                # If tunnel not found, keep current position
                pass
        
        positions.append(f"{current_x},{current_y}")
    
    return positions


def plan_output_to_json(plan_output: str, num_trucks: int, grid_data: GridData, selected_strategy_info = None) -> dict:
    """
    Convert plan() function output string to JSON format expected by frontend.
    Groups multiple deliveries by the same truck into a single combined path.
    
    Args:
        plan_output: String from plan() function with format:
                    "(store_idx,customer_idx);plan;cost;nodesExpanded" per line
        num_trucks: Number of trucks (should equal number of stores)
        grid_data: GridData object (needed for converting actions to positions)
        selected_strategy_info: The strategy info (string for AUTO, dict for AUTO_PER_TRUCK, or None)
        
    Returns:
        Dictionary with format:
        {
            'success': bool,
            'truckPaths': [...],
            'totalCost': int,
            'nodesExpanded': int,
            'numTrucks': int,
            'selectedStrategy': str (optional, if AUTO was used)
            'selectedStrategies': dict (optional, if AUTO_PER_TRUCK was used)
        }
    """
    if not plan_output or not plan_output.strip():
        result = {
            'success': False,
            'truckPaths': [],
            'totalCost': 0,
            'nodesExpanded': 0,
            'numTrucks': num_trucks,
            'message': 'No solution found'
        }
        # Add strategy info if provided
        if isinstance(selected_strategy_info, dict):
            result['selectedStrategies'] = selected_strategy_info
        elif selected_strategy_info:
            result['selectedStrategy'] = selected_strategy_info
        return result
    
    lines = plan_output.strip().split('\n')
    
    # Group assignments by truck (store_idx)
    # Dictionary: store_idx -> list of (customer_idx, actions, cost, nodes_expanded)
    truck_assignments = {}
    
    total_cost = 0
    total_nodes_expanded = 0
    
    # Parse all assignments
    for line in lines:
        if not line.strip():
            continue
            
        # Parse line: "(store_idx,customer_idx);plan;cost;nodesExpanded"
        parts = line.split(';')
        if len(parts) < 4:
            continue
            
        # Parse assignment: "(store_idx,customer_idx)"
        assignment = parts[0].strip()
        if not assignment.startswith('(') or not assignment.endswith(')'):
            continue
            
        assignment_content = assignment[1:-1]  # Remove parentheses
        store_idx, customer_idx = map(int, assignment_content.split(','))
        
        # Validate indices
        if store_idx >= len(grid_data.stores) or customer_idx >= len(grid_data.customers):
            continue
        
        # Parse plan (actions)
        plan_str = parts[1].strip()
        actions = [a.strip() for a in plan_str.split(',')] if plan_str else []
        
        # Parse cost
        try:
            cost = int(parts[2].strip())
        except ValueError:
            cost = -1
            
        # Parse nodes expanded
        try:
            nodes_expanded = int(parts[3].strip())
        except ValueError:
            nodes_expanded = 0
        
        # Group by truck
        if store_idx not in truck_assignments:
            truck_assignments[store_idx] = []
        
        truck_assignments[store_idx].append({
            'customer_idx': customer_idx,
            'actions': actions,
            'cost': cost,
            'nodes_expanded': nodes_expanded
        })
        
        if cost > 0:
            total_cost += cost
        total_nodes_expanded += nodes_expanded
    
    # Build combined paths for each truck
    truck_paths = []
    
    for store_idx in sorted(truck_assignments.keys()):
        store_point = grid_data.stores[store_idx]
        assignments = truck_assignments[store_idx]
        
        # Build combined path: store -> customer1 -> store -> customer2 -> store...
        combined_path_positions = [f"{store_point.x},{store_point.y}"]  # Start at store
        current_x = store_point.x
        current_y = store_point.y
        truck_total_cost = 0
        truck_total_nodes = 0
        customer_indices = []
        
        for assignment in assignments:
            customer_idx = assignment['customer_idx']
            actions = assignment['actions']
            cost = assignment['cost']
            nodes_expanded = assignment['nodes_expanded']
            
            customer_indices.append(customer_idx)
            if cost > 0:
                truck_total_cost += cost
            truck_total_nodes += nodes_expanded
            
            # Execute actions to get to customer (include all positions in path)
            for action in actions:
                action_lower = action.lower().strip()
                
                if action_lower == 'up':
                    current_y += 1
                elif action_lower == 'down':
                    current_y -= 1
                elif action_lower == 'left':
                    current_x -= 1
                elif action_lower == 'right':
                    current_x += 1
                elif action_lower == 'tunnel':
                    # Find tunnel exit point
                    current_pos = Point(current_x, current_y)
                    tunnel_found = False
                    
                    for tunnel in grid_data.tunnels:
                        if tunnel.a == current_pos:
                            current_x = tunnel.b.x
                            current_y = tunnel.b.y
                            tunnel_found = True
                            break
                        elif tunnel.b == current_pos:
                            current_x = tunnel.a.x
                            current_y = tunnel.a.y
                            tunnel_found = True
                            break
                
                combined_path_positions.append(f"{current_x},{current_y}")
            
            # Return to store after delivery - INSTANT RETURN (skip intermediate positions)
            # Just add the store position directly, skipping all intermediate return steps
            # Update current position to store for next delivery
            current_x = store_point.x
            current_y = store_point.y
            
            # Add store position only if it's different from the last position in path
            # (to avoid duplicates and show instant return)
            store_pos_str = f"{store_point.x},{store_point.y}"
            if not combined_path_positions or combined_path_positions[-1] != store_pos_str:
                combined_path_positions.append(store_pos_str)
        
        truck_paths.append({
            'homeIndex': store_idx,
            'customerIndices': customer_indices,  # List of all customers this truck delivers to
            'path': combined_path_positions,  # Combined path for all deliveries
            'cost': truck_total_cost,
            'nodesExpanded': truck_total_nodes
        })
    
    result = {
        'success': len(truck_paths) > 0,
        'truckPaths': truck_paths,
        'totalCost': total_cost,
        'cost': total_cost,  # Also include 'cost' for compatibility
        'nodesExpanded': total_nodes_expanded,
        'numTrucks': len(truck_paths)  # Number of trucks (should equal number of stores with assignments)
    }
    
    # Add selected strategy info if provided
    if isinstance(selected_strategy_info, dict):
        # Convert int keys to strings for JSON
        result['selectedStrategies'] = {str(k): v for k, v in selected_strategy_info.items()}
    elif selected_strategy_info:
        result['selectedStrategy'] = selected_strategy_info
    
    return result


def _find_return_path(grid_data: GridData, from_point: Point, to_point: Point, strategy: str = 'BF') -> list:
    """
    Find return path from customer back to store using the same search strategy.
    
    Args:
        grid_data: GridData object
        from_point: Starting point (customer location after delivery)
        to_point: Destination point (store location)
        strategy: Search strategy to use (default: BF for BFS)
        
    Returns:
        List of actions to return to store
    """
    from delivery_search import path
    
    # Use the same path finding function to get optimal return path
    path_result = path(grid_data, from_point, to_point, strategy)
    parts = path_result.split(';')
    if len(parts) >= 1 and parts[0]:
        actions = [a.strip() for a in parts[0].split(',')]
        return actions if actions else []
    
    # Fallback: empty list if no path found
    return []


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'running',
        'service': 'Package Delivery API',
        'version': '2.0 (Python)'
    }), 200


@app.route('/api/generate', methods=['POST'])
def generate_grid():
    """Generate a random grid."""
    try:
        data = request.json
        m = data.get('m', 8)
        n = data.get('n', 8)
        num_stores = data.get('numStores', 1)
        num_packages = data.get('numPackages', 1)

        # Validate inputs
        if m < 3 or m > 50 or n < 3 or n > 50:
            return jsonify({'error': 'Grid dimensions must be between 3 and 50'}), 400

        import random

        # Create grid
        grid = GridData(m, n)

        # Add random stores
        for _ in range(min(num_stores, m * n)):
            x = random.randint(0, m - 1)
            y = random.randint(0, n - 1)
            store = Point(x, y)
            if store not in grid.stores:
                grid.stores.append(store)

        # Add random customers
        for _ in range(min(num_packages, m * n)):
            x = random.randint(0, m - 1)
            y = random.randint(0, n - 1)
            customer = Point(x, y)
            if customer not in grid.customers and customer not in grid.stores:
                grid.customers.append(customer)

        # Add traffic for all edges (random)
        for y in range(n):
            for x in range(m):
                from_point = Point(x, y)

                # Right edge
                if x < m - 1:
                    to_point = Point(x + 1, y)
                    rand = random.random()
                    if rand < 0.7:  # 70% chance of valid road
                        traffic = random.randint(1, 3)
                        grid.traffic[(from_point, to_point)] = traffic
                        grid.traffic[(to_point, from_point)] = traffic
                    elif rand < 0.85:  # 15% chance of blocked road
                        grid.traffic[(from_point, to_point)] = 0
                        grid.traffic[(to_point, from_point)] = 0
                    # 15% chance of missing edge (treated as cost 1 by backend)

                # Up edge
                if y < n - 1:
                    to_point = Point(x, y + 1)
                    rand = random.random()
                    if rand < 0.7:  # 70% chance of valid road
                        traffic = random.randint(1, 3)
                        grid.traffic[(from_point, to_point)] = traffic
                        grid.traffic[(to_point, from_point)] = traffic
                    elif rand < 0.85:  # 15% chance of blocked road
                        grid.traffic[(from_point, to_point)] = 0
                        grid.traffic[(to_point, from_point)] = 0
                    # 15% chance of missing edge (treated as cost 1 by backend)

        # Add random tunnels (1-3 tunnels depending on grid size)
        max_tunnels = min(3, (m * n) // 20)  # More tunnels for larger grids
        num_tunnels = random.randint(1, max(1, max_tunnels))
        
        tunnel_attempts = 0
        max_attempts = 100
        while len(grid.tunnels) < num_tunnels and tunnel_attempts < max_attempts:
            tunnel_attempts += 1
            # Pick two random points
            x1 = random.randint(0, m - 1)
            y1 = random.randint(0, n - 1)
            x2 = random.randint(0, m - 1)
            y2 = random.randint(0, n - 1)
            
            point1 = Point(x1, y1)
            point2 = Point(x2, y2)
            
            # Make sure points are different and not too close (tunnels should be useful)
            manhattan_dist = abs(x1 - x2) + abs(y1 - y2)
            if point1 == point2 or manhattan_dist < 3:
                continue
            
            # Make sure points are not stores or customers
            if point1 in grid.stores or point1 in grid.customers:
                continue
            if point2 in grid.stores or point2 in grid.customers:
                continue
            
            # Make sure tunnel doesn't already exist
            tunnel_exists = False
            for existing_tunnel in grid.tunnels:
                if (existing_tunnel.a == point1 and existing_tunnel.b == point2) or \
                   (existing_tunnel.a == point2 and existing_tunnel.b == point1):
                    tunnel_exists = True
                    break
            
            if not tunnel_exists:
                from models import Tunnel
                grid.tunnels.append(Tunnel(point1, point2))

        global current_grid_data
        current_grid_data = grid

        return jsonify(grid_to_dict(grid)), 200

    except Exception as e:
        print(f"Error generating grid: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/search', methods=['POST'])
def search():
    """Run search algorithm."""
    try:
        data = request.json
        strategy = data.get('strategy', 'BFS')
        store_index = data.get('storeIndex', 0)
        customer_index = data.get('customerIndex', 0)

        # Parse grid data
        if 'gridData' not in data:
            return jsonify({'error': 'Grid data is required'}), 400

        grid_data = parse_grid_data(data['gridData'])

        # Validate indices
        if store_index < 0 or store_index >= len(grid_data.stores):
            return jsonify({'error': 'Invalid store index'}), 400

        if customer_index < 0 or customer_index >= len(grid_data.customers):
            return jsonify({'error': 'Invalid customer index'}), 400

        # Get points
        store = grid_data.stores[store_index]
        customer = grid_data.customers[customer_index]

        print(f"Running {strategy} from {store} to {customer}")

        # Run search
        result = find_path(grid_data, store, customer, strategy)

        print(f"Search completed: cost={result.cost}, nodes={result.nodes_expanded}")

        return jsonify(result.to_dict()), 200

    except NotImplementedError as e:
        return jsonify({'error': f'Algorithm not yet implemented: {str(e)}'}), 501
    except Exception as e:
        print(f"Error running search: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Search error: {str(e)}'}), 500


@app.route('/api/testgrid/<int:grid_num>', methods=['GET'])
def get_test_grid(grid_num):
    """Get a pre-defined test grid."""
    try:
        if grid_num == 1:
            grid = TestGrids.get_simple_grid_1()
        elif grid_num == 2:
            grid = TestGrids.get_simple_grid_2()
        elif grid_num == 3:
            grid = TestGrids.get_complex_grid()
        elif grid_num == 4:
            grid = TestGrids.get_tunnel_advantage_grid()
        else:
            return jsonify({'error': 'Invalid test grid number (1-4)'}), 400

        global current_grid_data
        current_grid_data = grid

        # Get expected solution
        expected_solution = TestGrids.get_expected_solution(grid_num)

        print(f"Loading test grid {grid_num}")
        return jsonify({
            'testGridIndex': grid_num,
            'expectedSolution': expected_solution,
            'gridData': grid_to_dict(grid)
        }), 200

    except Exception as e:
        print(f"Error loading test grid: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/api/multi-search', methods=['POST'])
def multi_search():
    """Run multi-truck search algorithm using plan() function."""
    try:
        data = request.json

        # Parse grid data
        if 'gridData' not in data:
            return jsonify({'error': 'Grid data is required'}), 400

        grid_data = parse_grid_data(data['gridData'])

        # Get strategy (default to BFS)
        # Map frontend strategy names to plan() function format
        strategy_map = {
            'BFS': 'BF',
            'DFS': 'DF',
            'IDS': 'ID',
            'IDDFS': 'ID',
            'UCS': 'UC',
            'GR1': 'GR1',
            'GR2': 'GR2',
            'AS1': 'AS1',
            'ASTAR': 'AS1',
            'A*': 'AS1',
            'AS2': 'AS2',
            'AUTO': 'AUTO',
            'AUTO_PER_TRUCK': 'AUTO_PER_TRUCK'
        }
        
        frontend_strategy = data.get('strategy', 'BFS')
        strategy = strategy_map.get(frontend_strategy, frontend_strategy)
        
        # If still not in correct format, try to normalize
        if strategy not in ['BF', 'BFS', 'DF', 'DFS', 'ID', 'IDS', 'IDDFS', 'UC', 'UCS', 'GR1', 'GR2', 'AS1', 'AS2', 'AUTO', 'AUTO_PER_TRUCK']:
            # Try to extract first 2 characters or map common variations
            strategy_upper = strategy.upper()
            if strategy_upper.startswith('BF'):
                strategy = 'BF'
            elif strategy_upper.startswith('DF'):
                strategy = 'DF'
            elif strategy_upper.startswith('ID'):
                strategy = 'ID'
            elif strategy_upper.startswith('UC'):
                strategy = 'UC'
            elif strategy_upper == 'AUTO':
                strategy = 'AUTO'
            elif strategy_upper == 'AUTO_PER_TRUCK' or strategy_upper.startswith('AUTO_PER'):
                strategy = 'AUTO_PER_TRUCK'
            else:
                strategy = 'BF'  # Default to BFS

        # Validate we have stores and customers
        if not grid_data.stores:
            return jsonify({'error': 'At least one store is required'}), 400

        if not grid_data.customers:
            return jsonify({'error': 'At least one customer is required'}), 400

        print(f"Running multi-truck plan() with strategy {strategy} ({frontend_strategy})")
        print(f"  Trucks: {len(grid_data.stores)}, Customers: {len(grid_data.customers)}")

        # Convert GridData to string formats for plan() function
        initialState = grid_to_initial_state_string(grid_data)
        traffic_str = grid_to_traffic_string(grid_data)
        
        print(f"  InitialState: {initialState[:100]}...")  # Log first 100 chars
        print(f"  Traffic segments: {len(grid_data.traffic)}")
        
        # Debug: Count blocked routes
        blocked_count = sum(1 for cost in grid_data.traffic.values() if cost == 0)
        print(f"  Blocked routes (cost=0): {blocked_count}")
        if blocked_count > 0:
            print(f"  Blocked edges:")
            for (from_p, to_p), cost in grid_data.traffic.items():
                if cost == 0:
                    print(f"    {from_p} -> {to_p}: {cost}")

        # Call plan() function (now returns tuple: plan_output, selected_strategy_info)
        plan_result = plan(initialState, traffic_str, strategy, visualize=False)
        
        # Handle return format
        if isinstance(plan_result, tuple):
            plan_output, selected_strategy_info = plan_result
        else:
            # Backward compatibility: if old format, assume no AUTO was used
            plan_output = plan_result
            selected_strategy_info = strategy if strategy not in ['AUTO', 'AUTO_PER_TRUCK'] else 'BF'
        
        print(f"  Plan output length: {len(plan_output)} characters")
        if plan_output:
            print(f"  Plan output preview: {plan_output[:200]}...")
        
        # Handle selected_strategy_info (can be string or dict)
        if isinstance(selected_strategy_info, dict):
            print(f"  Selected strategies per truck: {selected_strategy_info}")
        else:
            print(f"  Selected strategy: {selected_strategy_info}")

        # Convert plan output to JSON format expected by frontend
        result = plan_output_to_json(plan_output, len(grid_data.stores), grid_data, selected_strategy_info)

        print(f"Multi-truck plan completed: success={result['success']}, cost={result['totalCost']}, nodes={result['nodesExpanded']}")

        return jsonify(result), 200

    except Exception as e:
        print(f"Error running multi-truck search: {e}")
        traceback.print_exc()
        return jsonify({'error': f'Multi-truck search error: {str(e)}'}), 500


@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current system status."""
    grid_info = None
    if current_grid_data:
        grid_info = {
            'dimensions': f"{current_grid_data.m}x{current_grid_data.n}",
            'stores': len(current_grid_data.stores),
            'customers': len(current_grid_data.customers),
            'tunnels': len(current_grid_data.tunnels),
            'roads': len(current_grid_data.traffic)
        }

    return jsonify({
        'status': 'running',
        'currentGrid': grid_info
    }), 200


def main():
    """Start the server."""
    print("╔════════════════════════════════════════╗")
    print("║   Package Delivery API Server (Python) ║")
    print("║   Running on http://localhost:5000    ║")
    print("╚════════════════════════════════════════╝")
    print()
    print("Endpoints:")
    print("  GET  /api/health         - Health check")
    print("  POST /api/generate       - Generate grid")
    print("  POST /api/search         - Run single-truck search algorithm")
    print("  POST /api/multi-search   - Run multi-truck search algorithm")
    print("  GET  /api/testgrid/<n>   - Load test grid")
    print("  GET  /api/status         - Get server status")
    print()

    app.run(host='0.0.0.0', port=5000, debug=True)


if __name__ == '__main__':
    main()

