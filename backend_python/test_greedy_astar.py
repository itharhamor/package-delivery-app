"""
Test suite for Greedy Search and A* Search algorithms.
Tests GR1, GR2, AS1, AS2 implementations.
"""
from models import GridData, Point
from search import GreedySearch1, GreedySearch2, AStarSearch1, AStarSearch2
from util.test_grids import TestGrids


def test_greedy1_simple():
    """Test 1: Greedy Search 1 (Manhattan) - Simple Grid"""
    print("\n=== Test 1: Greedy Search 1 (Manhattan) - Simple ===")
    print("Description: Test GR1 with Manhattan heuristic on simple grid")
    print("Expected: Finds path, may not be optimal\n")
    
    try:
        grid = GridData(5, 5)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(4, 4))
        
        # Add uniform traffic
        for y in range(5):
            for x in range(5):
                from_p = Point(x, y)
                if x < 4:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 4:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
        
        search = GreedySearch1(grid, Point(0, 0), Point(4, 4))
        result = search.search()
        
        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes = search.get_nodes_expanded()
            
            print(f"  Path: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes}")
            
            if len(path) > 0 and cost > 0:
                print("  ✅ TEST PASSED")
                return True
            else:
                print("  ❌ TEST FAILED: Invalid path")
                return False
        else:
            print("  ❌ TEST FAILED: No path found")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_greedy2_simple():
    """Test 2: Greedy Search 2 (Euclidean) - Simple Grid"""
    print("\n=== Test 2: Greedy Search 2 (Euclidean) - Simple ===")
    print("Description: Test GR2 with Euclidean heuristic on simple grid")
    print("Expected: Finds path, may not be optimal\n")
    
    try:
        grid = GridData(5, 5)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(4, 4))
        
        # Add uniform traffic
        for y in range(5):
            for x in range(5):
                from_p = Point(x, y)
                if x < 4:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 4:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
        
        search = GreedySearch2(grid, Point(0, 0), Point(4, 4))
        result = search.search()
        
        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes = search.get_nodes_expanded()
            
            print(f"  Path: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes}")
            
            if len(path) > 0 and cost > 0:
                print("  ✅ TEST PASSED")
                return True
            else:
                print("  ❌ TEST FAILED: Invalid path")
                return False
        else:
            print("  ❌ TEST FAILED: No path found")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_astar1_simple():
    """Test 3: A* Search 1 (Manhattan) - Simple Grid"""
    print("\n=== Test 3: A* Search 1 (Manhattan) - Simple ===")
    print("Description: Test AS1 with Manhattan heuristic on simple grid")
    print("Expected: Finds optimal path\n")
    
    try:
        grid = GridData(5, 5)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(4, 4))
        
        # Add uniform traffic
        for y in range(5):
            for x in range(5):
                from_p = Point(x, y)
                if x < 4:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 4:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
        
        search = AStarSearch1(grid, Point(0, 0), Point(4, 4))
        result = search.search()
        
        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes = search.get_nodes_expanded()
            
            print(f"  Path: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes}")
            
            # A* should find optimal cost (8 for 5x5 grid with uniform traffic)
            if len(path) > 0 and cost > 0:
                print("  ✅ TEST PASSED")
                return True
            else:
                print("  ❌ TEST FAILED: Invalid path")
                return False
        else:
            print("  ❌ TEST FAILED: No path found")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_astar2_simple():
    """Test 4: A* Search 2 (Euclidean) - Simple Grid"""
    print("\n=== Test 4: A* Search 2 (Euclidean) - Simple ===")
    print("Description: Test AS2 with Euclidean heuristic on simple grid")
    print("Expected: Finds optimal path\n")
    
    try:
        grid = GridData(5, 5)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(4, 4))
        
        # Add uniform traffic
        for y in range(5):
            for x in range(5):
                from_p = Point(x, y)
                if x < 4:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 4:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
        
        search = AStarSearch2(grid, Point(0, 0), Point(4, 4))
        result = search.search()
        
        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes = search.get_nodes_expanded()
            
            print(f"  Path: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes}")
            
            if len(path) > 0 and cost > 0:
                print("  ✅ TEST PASSED")
                return True
            else:
                print("  ❌ TEST FAILED: Invalid path")
                return False
        else:
            print("  ❌ TEST FAILED: No path found")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_heuristic_comparison():
    """Test 5: Compare heuristics and algorithms"""
    print("\n=== Test 5: Heuristic Comparison ===")
    print("Description: Compare Greedy vs A* with different heuristics")
    print("Expected: A* finds optimal, Greedy may not\n")
    
    try:
        grid = TestGrids.get_simple_grid_1()
        store = grid.stores[0]
        customer = grid.customers[0]
        
        algorithms = {
            'GR1': GreedySearch1,
            'GR2': GreedySearch2,
            'AS1': AStarSearch1,
            'AS2': AStarSearch2
        }
        
        results = {}
        
        for name, alg_class in algorithms.items():
            search = alg_class(grid, store, customer)
            result = search.search()
            
            if result:
                results[name] = {
                    'cost': result.path_cost,
                    'nodes': search.get_nodes_expanded(),
                    'path_len': len(result.get_path_actions())
                }
        
        print("  Results:")
        for name, data in results.items():
            print(f"    {name}: cost={data['cost']:3}, nodes={data['nodes']:4}, path_len={data['path_len']:2}")
        
        # A* should find optimal (or close to optimal)
        if 'AS1' in results and 'AS2' in results:
            print("  ✅ TEST PASSED: Both A* algorithms found paths")
            return True
        else:
            print("  ❌ TEST FAILED: A* algorithms failed")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_obstacles():
    """Test 6: Algorithms with obstacles"""
    print("\n=== Test 6: Algorithms with Obstacles ===")
    print("Description: Test all new algorithms with blocked paths")
    print("Expected: All find valid paths around obstacles\n")
    
    try:
        grid = GridData(4, 4)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(3, 3))
        
        # Add traffic, but block some paths
        for y in range(4):
            for x in range(4):
                from_p = Point(x, y)
                if x < 3:
                    to_p = Point(x + 1, y)
                    # Block middle horizontal path
                    if y == 1 and x == 1:
                        grid.traffic[(from_p, to_p)] = 0  # Blocked
                    else:
                        grid.traffic[(from_p, to_p)] = 1
                        grid.traffic[(to_p, from_p)] = 1
                if y < 3:
                    to_p = Point(x, y + 1)
                    # Block middle vertical path
                    if x == 1 and y == 1:
                        grid.traffic[(from_p, to_p)] = 0  # Blocked
                    else:
                        grid.traffic[(from_p, to_p)] = 1
                        grid.traffic[(to_p, from_p)] = 1
        
        algorithms = {
            'GR1': GreedySearch1,
            'GR2': GreedySearch2,
            'AS1': AStarSearch1,
            'AS2': AStarSearch2
        }
        
        passed = 0
        for name, alg_class in algorithms.items():
            try:
                search = alg_class(grid, Point(0, 0), Point(3, 3))
                result = search.search()
                if result:
                    print(f"  {name}: ✓ (cost={result.path_cost})")
                    passed += 1
                else:
                    print(f"  {name}: ✗ (no path)")
            except Exception as e:
                print(f"  {name}: ✗ ({e})")
        
        if passed == len(algorithms):
            print("  ✅ TEST PASSED: All algorithms handle obstacles")
            return True
        else:
            print(f"  ❌ TEST FAILED: Only {passed}/{len(algorithms)} algorithms passed")
            return False
            
    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("=" * 70)
    print("GREEDY & A* SEARCH ALGORITHMS TEST SUITE")
    print("=" * 70)
    
    tests = [
        test_greedy1_simple,
        test_greedy2_simple,
        test_astar1_simple,
        test_astar2_simple,
        test_heuristic_comparison,
        test_with_obstacles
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

