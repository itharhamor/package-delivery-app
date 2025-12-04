"""
Test multi-truck delivery system.
"""
from models import GridData, Point
from search.multi_bfs import find_multi_truck_path


def test_simple_two_trucks():
    """
    Test Case 1: Simple scenario with 2 trucks, 3 customers.
    
    Grid: 5x5
    Stores: [(0,0), (4,0)]  - 2 trucks
    Customers: [(2,2), (4,4), (0,4)]  - 3 deliveries
    
    Expected behavior:
    - Truck 0: deliver to (2,2), return, deliver to (0,4)
    - Truck 1: deliver to (4,4)
    """
    print("\n" + "="*60)
    print("Test 1: Two Trucks, Three Customers")
    print("="*60)
    
    # Create 5x5 grid
    grid = GridData(5, 5)
    
    # Add stores (trucks start here)
    store1 = Point(0, 0)
    store2 = Point(4, 0)
    grid.stores = [store1, store2]
    
    # Add customers
    customer1 = Point(2, 2)
    customer2 = Point(4, 4)
    customer3 = Point(0, 4)
    grid.customers = [customer1, customer2, customer3]
    
    # Add uniform traffic (all edges cost 1)
    for y in range(5):
        for x in range(5):
            from_point = Point(x, y)
            
            # Right edge
            if x < 4:
                to_point = Point(x + 1, y)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
            
            # Down edge
            if y < 4:
                to_point = Point(x, y + 1)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
    
    # Run multi-truck search
    print(f"Stores: {grid.stores}")
    print(f"Customers: {grid.customers}")
    print("\nRunning multi-truck BFS...")
    
    result = find_multi_truck_path(grid, grid.stores, grid.customers)
    
    # Display results
    print(f"\n✓ Success: {result.success}")
    print(f"✓ Total Cost: {result.cost}")
    print(f"✓ Nodes Expanded: {result.nodes_expanded}")
    print(f"✓ Time: {result.time_ms:.2f}ms")
    print(f"✓ Message: {result.message}")
    
    print("\nAction Sequence:")
    for i, action in enumerate(result.actions, 1):
        print(f"  {i}. {action}")
    
    print("\nTruck Paths:")
    for truck_idx, path in result.truck_paths.items():
        print(f"  Truck {truck_idx}: {' → '.join(str(p) for p in path)}")
    
    # Verify solution
    assert result.success, "Should find solution"
    assert result.cost > 0, "Should have positive cost"
    assert len(result.truck_paths) == 2, "Should have 2 trucks"
    
    print("\n✓ Test 1 PASSED")
    return True


def test_single_truck_multiple_deliveries():
    """
    Test Case 2: One truck, multiple deliveries.
    
    Grid: 4x4
    Store: [(0,0)]  - 1 truck
    Customers: [(3,0), (3,3), (0,3)]  - 3 deliveries
    
    Expected: Truck makes 3 round trips
    """
    print("\n" + "="*60)
    print("Test 2: Single Truck, Multiple Deliveries")
    print("="*60)
    
    # Create 4x4 grid
    grid = GridData(4, 4)
    
    # One store
    grid.stores = [Point(0, 0)]
    
    # Three customers
    grid.customers = [Point(3, 0), Point(3, 3), Point(0, 3)]
    
    # Add uniform traffic
    for y in range(4):
        for x in range(4):
            from_point = Point(x, y)
            
            if x < 3:
                to_point = Point(x + 1, y)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
            
            if y < 3:
                to_point = Point(x, y + 1)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
    
    print(f"Store: {grid.stores}")
    print(f"Customers: {grid.customers}")
    print("\nRunning multi-truck BFS...")
    
    result = find_multi_truck_path(grid, grid.stores, grid.customers)
    
    print(f"\n✓ Success: {result.success}")
    print(f"✓ Total Cost: {result.cost}")
    print(f"✓ Nodes Expanded: {result.nodes_expanded}")
    
    print("\nAction Sequence:")
    for i, action in enumerate(result.actions, 1):
        print(f"  {i}. {action}")
    
    assert result.success, "Should find solution"
    assert len(result.truck_paths) == 1, "Should have 1 truck"
    
    print("\n✓ Test 2 PASSED")
    return True


def test_three_trucks_three_customers():
    """
    Test Case 3: Perfect matching - each truck delivers to one customer.
    
    Grid: 6x6
    Stores: [(0,0), (5,0), (0,5)]  - 3 trucks
    Customers: [(2,2), (5,5), (3,3)]  - 3 deliveries
    
    Expected: Each truck makes one delivery
    """
    print("\n" + "="*60)
    print("Test 3: Three Trucks, Three Customers")
    print("="*60)
    
    # Create 6x6 grid
    grid = GridData(6, 6)
    
    # Three stores
    grid.stores = [Point(0, 0), Point(5, 0), Point(0, 5)]
    
    # Three customers
    grid.customers = [Point(2, 2), Point(5, 5), Point(3, 3)]
    
    # Add uniform traffic
    for y in range(6):
        for x in range(6):
            from_point = Point(x, y)
            
            if x < 5:
                to_point = Point(x + 1, y)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
            
            if y < 5:
                to_point = Point(x, y + 1)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
    
    print(f"Stores: {grid.stores}")
    print(f"Customers: {grid.customers}")
    print("\nRunning multi-truck BFS...")
    
    result = find_multi_truck_path(grid, grid.stores, grid.customers)
    
    print(f"\n✓ Success: {result.success}")
    print(f"✓ Total Cost: {result.cost}")
    print(f"✓ Nodes Expanded: {result.nodes_expanded}")
    
    print("\nTruck Paths:")
    for truck_idx, path in result.truck_paths.items():
        print(f"  Truck {truck_idx}: {' → '.join(str(p) for p in path)}")
    
    assert result.success, "Should find solution"
    assert len(result.truck_paths) == 3, "Should have 3 trucks"
    
    print("\n✓ Test 3 PASSED")
    return True


def test_with_obstacles():
    """
    Test Case 4: Grid with obstacles.
    
    Tests that trucks can navigate around blocked edges.
    """
    print("\n" + "="*60)
    print("Test 4: Grid with Obstacles")
    print("="*60)
    
    # Create 5x5 grid
    grid = GridData(5, 5)
    
    # Stores and customers
    grid.stores = [Point(0, 0), Point(4, 0)]
    grid.customers = [Point(2, 2), Point(4, 4)]
    
    # Add traffic with some blocked edges
    for y in range(5):
        for x in range(5):
            from_point = Point(x, y)
            
            if x < 4:
                to_point = Point(x + 1, y)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
            
            if y < 4:
                to_point = Point(x, y + 1)
                grid.traffic[(from_point, to_point)] = 1
                grid.traffic[(to_point, from_point)] = 1
    
    # Block some edges to create obstacles
    grid.traffic[(Point(2, 0), Point(2, 1))] = 0
    grid.traffic[(Point(2, 1), Point(2, 0))] = 0
    grid.traffic[(Point(2, 1), Point(2, 2))] = 0
    grid.traffic[(Point(2, 2), Point(2, 1))] = 0
    
    print(f"Stores: {grid.stores}")
    print(f"Customers: {grid.customers}")
    print("Obstacles: Vertical wall at x=2")
    print("\nRunning multi-truck BFS...")
    
    result = find_multi_truck_path(grid, grid.stores, grid.customers)
    
    print(f"\n✓ Success: {result.success}")
    print(f"✓ Total Cost: {result.cost}")
    print(f"✓ Nodes Expanded: {result.nodes_expanded}")
    
    assert result.success, "Should find solution even with obstacles"
    
    print("\n✓ Test 4 PASSED")
    return True


def main():
    """Run all multi-truck tests."""
    print("\n" + "="*60)
    print("MULTI-TRUCK DELIVERY SYSTEM TESTS")
    print("="*60)
    
    tests = [
        test_simple_two_trucks,
        test_single_truck_multiple_deliveries,
        test_three_trucks_three_customers,
        test_with_obstacles
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"\n✗ {test_func.__name__} FAILED: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("\n" + "="*60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*60)
    
    return failed == 0


if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
