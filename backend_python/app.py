"""
HTTP API Server for Package Delivery System.
Uses Flask for HTTP server and JSON communication.
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import traceback
from models import GridData, Point, Tunnel
from delivery_search import find_path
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
            grid.traffic[(from_point, to_point)] = cost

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
                    traffic = random.randint(1, 3)
                    if random.random() > 0.2:  # 80% chance of road existing
                        grid.traffic[(from_point, to_point)] = traffic
                        grid.traffic[(to_point, from_point)] = traffic

                # Up edge
                if y < n - 1:
                    to_point = Point(x, y + 1)
                    traffic = random.randint(1, 3)
                    if random.random() > 0.2:  # 80% chance of road existing
                        grid.traffic[(from_point, to_point)] = traffic
                        grid.traffic[(to_point, from_point)] = traffic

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
    """Run multi-truck search algorithm."""
    try:
        data = request.json

        # Parse grid data
        if 'gridData' not in data:
            return jsonify({'error': 'Grid data is required'}), 400

        grid_data = parse_grid_data(data['gridData'])

        # Get strategy (default to BFS)
        strategy = data.get('strategy', 'BF')

        # Validate we have stores and customers
        if not grid_data.stores:
            return jsonify({'error': 'At least one store is required'}), 400

        if not grid_data.customers:
            return jsonify({'error': 'At least one customer is required'}), 400

        print(f"Running multi-truck {strategy} with {len(grid_data.stores)} trucks and {len(grid_data.customers)} customers")

        # Run multi-truck search based on strategy
        if strategy == 'DF':
            # Depth-First Search
            result = find_multi_truck_path_dfs(grid_data, grid_data.stores, grid_data.customers)
        elif strategy == 'ID':
            # Iterative Deepening DFS
            result = find_multi_truck_path_iddfs(grid_data, grid_data.stores, grid_data.customers)
        elif strategy == 'UC':
            # Uniform Cost Search
            result = find_multi_truck_path_ucs(grid_data, grid_data.stores, grid_data.customers)
        else:
            # Default to BFS (includes 'BF' and any unrecognized strategies)
            result = find_multi_truck_path(grid_data, grid_data.stores, grid_data.customers)

        print(f"Multi-truck search completed: success={result.success}, cost={result.cost}, nodes={result.nodes_expanded}")

        return jsonify(result.to_dict()), 200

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

