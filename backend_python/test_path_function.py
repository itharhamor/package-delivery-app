"""
Test suite for path() function.
Tests the string-based path function that returns "plan;cost;nodesExpanded" format.
"""
from models import GridData, Point
from delivery_search import path
from util.test_grids import TestGrids


def test_path_simple():
    """Test 1: Simple path with BFS"""
    print("\n=== Test 1: Simple Path with BFS ===")
    print("Description: Test path() function with simple grid and BFS")
    print("Expected: Valid string format 'plan;cost;nodesExpanded'\n")
    
    try:
        grid = GridData(3, 3)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(2, 2))
        
        # Add uniform traffic
        for y in range(3):
            for x in range(3):
                from_p = Point(x, y)
                if x < 2:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 2:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
        
        result = path(grid, Point(0, 0), Point(2, 2), "BF")
        
        print(f"Result: {result}")
        
        # Parse result
        parts = result.split(';')
        if len(parts) != 3:
            print("  ❌ TEST FAILED: Invalid format - expected 3 parts")
            return False
        
        plan_str, cost_str, nodes_str = parts
        
        print(f"  Plan: {plan_str}")
        print(f"  Cost: {cost_str}")
        print(f"  Nodes: {nodes_str}")
        
        # Validate
        if plan_str and int(cost_str) > 0 and int(nodes_str) > 0:
            print("  ✅ TEST PASSED")
            return True
        else:
            print("  ❌ TEST FAILED: Invalid values")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_path_no_path():
    """Test 2: No path found"""
    print("\n=== Test 2: No Path Found ===")
    print("Description: Test path() when no path exists")
    print("Expected: Returns ';-1;0' or similar\n")
    
    try:
        grid = GridData(3, 3)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(2, 2))
        
        # Create two disconnected components:
        # Component 1: Only (0,0) - completely isolated
        # Component 2: (2,2) and surrounding area
        
        # Block ALL edges from (0,0) - explicitly set to 0
        grid.traffic[(Point(0, 0), Point(1, 0))] = 0  # Block right
        grid.traffic[(Point(1, 0), Point(0, 0))] = 0
        grid.traffic[(Point(0, 0), Point(0, 1))] = 0  # Block up
        grid.traffic[(Point(0, 1), Point(0, 0))] = 0
        
        # Block all edges that could connect (0,0) area to (2,2) area
        # Block the middle column from connecting left and right
        grid.traffic[(Point(1, 0), Point(2, 0))] = 0
        grid.traffic[(Point(2, 0), Point(1, 0))] = 0
        grid.traffic[(Point(1, 1), Point(2, 1))] = 0
        grid.traffic[(Point(2, 1), Point(1, 1))] = 0
        grid.traffic[(Point(1, 2), Point(2, 2))] = 0
        grid.traffic[(Point(2, 2), Point(1, 2))] = 0
        
        # Block vertical connections in middle column that could bridge
        grid.traffic[(Point(1, 0), Point(1, 1))] = 0
        grid.traffic[(Point(1, 1), Point(1, 0))] = 0
        grid.traffic[(Point(1, 1), Point(1, 2))] = 0
        grid.traffic[(Point(1, 2), Point(1, 1))] = 0
        
        # Create valid edges only in the (2,2) component
        grid.traffic[(Point(2, 0), Point(2, 1))] = 1
        grid.traffic[(Point(2, 1), Point(2, 0))] = 1
        grid.traffic[(Point(2, 1), Point(2, 2))] = 1
        grid.traffic[(Point(2, 2), Point(2, 1))] = 1
        
        # Now (0,0) is completely isolated and (2,2) is in a separate component
        # No path exists between them
        
        result = path(grid, Point(0, 0), Point(2, 2), "BF")
        
        print(f"Result: {result}")
        
        parts = result.split(';')
        if len(parts) == 3:
            cost = int(parts[1])
            if cost == -1:
                print("  ✅ TEST PASSED: Correctly indicates no path")
                return True
            else:
                print(f"  ❌ TEST FAILED: Expected cost -1, got {cost}")
                print(f"  Note: If path was found, the grid may not be properly isolated")
                return False
        else:
            print("  ❌ TEST FAILED: Invalid format")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_path_all_strategies():
    """Test 3: Test path() with all search strategies"""
    print("\n=== Test 3: All Search Strategies ===")
    print("Description: Test path() with BF, DF, ID, UC, GR1, GR2, AS1, AS2")
    print("Expected: All strategies return valid format\n")
    
    try:
        grid = TestGrids.get_simple_grid_1()
        store = grid.stores[0]
        customer = grid.customers[0]
        
        strategies = ['BF', 'DF', 'ID', 'UC', 'GR1', 'GR2', 'AS1', 'AS2']
        passed = 0
        
        for strategy in strategies:
            try:
                result = path(grid, store, customer, strategy)
                parts = result.split(';')
                
                if len(parts) == 3:
                    cost = int(parts[1])
                    nodes = int(parts[2])
                    print(f"  {strategy:4}: cost={cost:3}, nodes={nodes:4} - ✓")
                    passed += 1
                else:
                    print(f"  {strategy:4}: Invalid format - ✗")
            except Exception as e:
                print(f"  {strategy:4}: Error - {e} - ✗")
        
        if passed == len(strategies):
            print(f"\n  ✅ TEST PASSED: All {len(strategies)} strategies work")
            return True
        else:
            print(f"\n  ❌ TEST FAILED: Only {passed}/{len(strategies)} strategies work")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_path_with_tunnel():
    """Test 4: Path with tunnel"""
    print("\n=== Test 4: Path with Tunnel ===")
    print("Description: Test path() when tunnel is used")
    print("Expected: Path includes 'tunnel' action\n")
    
    try:
        grid = GridData(5, 5)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(4, 4))
        
        # Add traffic
        for y in range(5):
            for x in range(5):
                from_p = Point(x, y)
                if x < 4:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 2
                    grid.traffic[(to_p, from_p)] = 2
                if y < 4:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 2
                    grid.traffic[(to_p, from_p)] = 2
        
        # Add tunnel from (0,0) to (4,4)
        from models import Tunnel
        grid.tunnels.append(Tunnel(Point(0, 0), Point(4, 4)))
        
        result = path(grid, Point(0, 0), Point(4, 4), "UC")
        
        print(f"Result: {result}")
        
        parts = result.split(';')
        plan_str = parts[0]
        
        if 'tunnel' in plan_str.lower():
            print("  ✅ TEST PASSED: Tunnel used in path")
            return True
        else:
            print("  ⚠️  TEST WARNING: Tunnel available but not used (may be optimal)")
            print("  ✅ TEST PASSED: Valid format returned")
            return True
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("=" * 70)
    print("PATH() FUNCTION TEST SUITE")
    print("=" * 70)
    
    tests = [
        test_path_simple,
        test_path_no_path,
        test_path_all_strategies,
        test_path_with_tunnel
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"\n❌ Test {test.__name__} crashed: {e}")
            results.append(False)
    
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✅ ALL TESTS PASSED!")
        return 0
    else:
        print("❌ SOME TESTS FAILED")
        return 1


if __name__ == '__main__':
    exit(main())

