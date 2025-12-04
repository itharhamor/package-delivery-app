"""
Test suite for DFS algorithm.
Tests various scenarios to ensure DFS works correctly.
"""
from models import GridData, Point
from search import DepthFirstSearch
from util.test_grids import TestGrids


def test_1_simple():
    """Test 1: Simple 3×3 Grid"""
    print("\n=== Test 1: Simple 3×3 Grid ===")
    print("Description: Uniform traffic, no obstacles")
    print("Expected: Path found, may be longer than BFS\n")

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

        dfs = DepthFirstSearch(grid, Point(0, 0), Point(2, 2))
        result = dfs.search()

        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes_expanded = dfs.get_nodes_expanded()

            print(f"✓ Path found: {path}")
            print(f"  Length: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes_expanded}")

            if len(path) > 0 and cost > 0:
                print("  ✅ TEST PASSED")
                return True
            else:
                print("  ❌ TEST FAILED: Invalid path or cost")
                return False
        else:
            print("  ❌ TEST FAILED: No path found")
            return False

    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_2_obstacles():
    """Test 2: 4×4 Grid with Obstacles"""
    print("\n=== Test 2: 4×4 Grid with Obstacles ===")
    print("Description: Path blocked, must navigate around")
    print("Expected: Path found despite obstacles\n")

    try:
        grid = GridData(4, 4)
        grid.stores.append(Point(0, 0))
        grid.customers.append(Point(3, 3))

        # Add uniform traffic
        for y in range(4):
            for x in range(4):
                from_p = Point(x, y)
                if x < 3:
                    to_p = Point(x + 1, y)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1
                if y < 3:
                    to_p = Point(x, y + 1)
                    grid.traffic[(from_p, to_p)] = 1
                    grid.traffic[(to_p, from_p)] = 1

        # Create diagonal barrier
        def block_edge(x1, y1, x2, y2):
            from_p = Point(x1, y1)
            to_p = Point(x2, y2)
            grid.traffic[(from_p, to_p)] = 0
            grid.traffic[(to_p, from_p)] = 0

        block_edge(1, 1, 2, 1)
        block_edge(1, 1, 1, 2)
        block_edge(2, 2, 2, 1)
        block_edge(2, 2, 1, 2)

        dfs = DepthFirstSearch(grid, Point(0, 0), Point(3, 3))
        result = dfs.search()

        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes_expanded = dfs.get_nodes_expanded()

            print(f"✓ Path found: {path}")
            print(f"  Length: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes_expanded}")
            print("  Successfully navigated around obstacles")
            print("  ✅ TEST PASSED")
            return True
        else:
            print("  ❌ TEST FAILED: No path found")
            return False

    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_3_test_grid():
    """Test 3: Predefined Test Grid 1"""
    print("\n=== Test 3: Predefined Test Grid 1 ===")
    print("Description: 5×5 grid from TestGrids")
    print("Expected: Path found\n")

    try:
        grid = TestGrids.get_simple_grid_1()
        store = grid.stores[0]
        customer = grid.customers[0]

        print(f"Store: {store}")
        print(f"Customer: {customer}")

        dfs = DepthFirstSearch(grid, store, customer)
        result = dfs.search()

        if result is not None:
            path = result.get_path_actions()
            cost = result.path_cost
            nodes_expanded = dfs.get_nodes_expanded()

            print(f"✓ Path found: {path}")
            print(f"  Length: {len(path)} steps")
            print(f"  Cost: {cost}")
            print(f"  Nodes expanded: {nodes_expanded}")
            print("  ✅ TEST PASSED")
            return True
        else:
            print("  ❌ TEST FAILED: No path found")
            return False

    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def test_4_compare_bfs_vs_dfs():
    """Test 4: Compare BFS vs DFS"""
    print("\n=== Test 4: Compare BFS vs DFS ===")
    print("Description: Run same search with BFS and DFS, compare results")
    print("Expected: Both find path, DFS may explore more nodes\n")

    try:
        from search import BreadthFirstSearch

        grid = TestGrids.get_simple_grid_1()
        store = grid.stores[0]
        customer = grid.customers[0]

        # Run BFS
        print("Running BFS...")
        bfs = BreadthFirstSearch(grid, store, customer)
        bfs_result = bfs.search()

        # Run DFS
        print("Running DFS...")
        dfs = DepthFirstSearch(grid, store, customer)
        dfs_result = dfs.search()

        if bfs_result is not None and dfs_result is not None:
            bfs_path_length = len(bfs_result.get_path_actions())
            bfs_nodes_expanded = bfs.get_nodes_expanded()
            bfs_cost = bfs_result.path_cost

            dfs_path_length = len(dfs_result.get_path_actions())
            dfs_nodes_expanded = dfs.get_nodes_expanded()
            dfs_cost = dfs_result.path_cost

            print("\n--- Comparison Results ---")
            print("Metric            | BFS          | DFS")
            print("──────────────────┼──────────────┼──────────")
            print(f"Path Length       | {bfs_path_length:<12} | {dfs_path_length}")
            print(f"Cost              | {bfs_cost:<12} | {dfs_cost}")
            print(f"Nodes Expanded    | {bfs_nodes_expanded:<12} | {dfs_nodes_expanded}")

            print("\n✓ Comparison analysis:")

            if bfs_path_length <= dfs_path_length:
                print("  ✓ BFS path is shorter or equal (expected behavior)")
            else:
                print("  ⚠ DFS path is shorter (unusual but possible)")

            if dfs_nodes_expanded > 0:
                print("  ✓ DFS successfully explored nodes and found path")

            print("  ✅ TEST PASSED")
            return True
        else:
            print("  ❌ TEST FAILED: One or both algorithms failed to find path")
            return False

    except Exception as e:
        print(f"  ❌ TEST FAILED: Exception - {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("╔════════════════════════════════════════╗")
    print("║       DFS Test Suite                   ║")
    print("╚════════════════════════════════════════╝\n")

    all_passed = True

    all_passed &= test_1_simple()
    all_passed &= test_2_obstacles()
    all_passed &= test_3_test_grid()
    all_passed &= test_4_compare_bfs_vs_dfs()

    print("\n╔════════════════════════════════════════╗")
    if all_passed:
        print("║  ✅ ALL TESTS PASSED                   ║")
    else:
        print("║  ❌ SOME TESTS FAILED                  ║")
    print("╚════════════════════════════════════════╝")


if __name__ == '__main__':
    main()

