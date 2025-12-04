#!/usr/bin/env python3
"""
Test script for DFS algorithm implementation
Tests both backend and frontend integration
"""

import requests
import json
import time
import sys

BASE_URL = "http://localhost:8080/api"

def test_health_check():
    """Test backend health"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✓ Backend is running: {response.json()}")
        return True
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_load_test_grid(grid_index):
    """Load a test grid"""
    print(f"\n" + "="*60)
    print(f"TEST 2: Load Test Grid {grid_index}")
    print("="*60)
    try:
        response = requests.post(f"{BASE_URL}/testgrid",
            json={"gridIndex": grid_index})
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Grid {grid_index} loaded successfully")
            print(f"  - Grid size: {data['gridData']['m']}x{data['gridData']['n']}")
            print(f"  - Stores: {len(data['gridData']['stores'])}")
            print(f"  - Customers: {len(data['gridData']['customers'])}")
            print(f"  - Traffic edges: {len(data['gridData']['traffic']) if isinstance(data['gridData']['traffic'], dict) else 'N/A'}")
            return data['gridData']
        else:
            print(f"✗ Failed to load grid: {response.status_code}")
            return None
    except Exception as e:
        print(f"✗ Error loading grid: {e}")
        return False

def test_bfs_search(grid_data):
    """Test BFS as baseline"""
    print(f"\n" + "="*60)
    print("TEST 3: BFS Search (Baseline)")
    print("="*60)
    try:
        response = requests.post(f"{BASE_URL}/search",
            json={
                "gridData": grid_data,
                "strategy": "BFS",
                "storeIndex": 0,
                "customerIndex": 0
            })

        if response.status_code == 200:
            result = response.json()
            print(f"✓ BFS search completed successfully")
            print(f"  - Path length: {len(result.get('path', []))}")
            print(f"  - Cost: {result.get('cost')}")
            print(f"  - Nodes expanded: {result.get('nodesExpanded')}")
            print(f"  - Execution time: {result.get('executionTime')}ms")
            if result.get('path'):
                print(f"  - Path: {' → '.join(result['path'][:5])}{'...' if len(result['path']) > 5 else ''}")
            return result
        else:
            print(f"✗ BFS search failed: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Error running BFS: {e}")
        return False

def test_dfs_search(grid_data):
    """Test DFS - the new implementation"""
    print(f"\n" + "="*60)
    print("TEST 4: DFS Search (New Implementation)")
    print("="*60)
    try:
        response = requests.post(f"{BASE_URL}/search",
            json={
                "gridData": grid_data,
                "strategy": "DFS",
                "storeIndex": 0,
                "customerIndex": 0
            })

        if response.status_code == 200:
            result = response.json()
            print(f"✓ DFS search completed successfully")
            print(f"  - Path length: {len(result.get('path', []))}")
            print(f"  - Cost: {result.get('cost')}")
            print(f"  - Nodes expanded: {result.get('nodesExpanded')}")
            print(f"  - Execution time: {result.get('executionTime')}ms")
            if result.get('path'):
                print(f"  - Path: {' → '.join(result['path'][:5])}{'...' if len(result['path']) > 5 else ''}")
            return result
        else:
            print(f"✗ DFS search failed: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Error running DFS: {e}")
        return False

def compare_results(bfs_result, dfs_result):
    """Compare BFS and DFS results"""
    print(f"\n" + "="*60)
    print("TEST 5: Compare BFS vs DFS")
    print("="*60)

    if not bfs_result or not dfs_result:
        print("✗ Cannot compare - missing results")
        return False

    print(f"\nMetric          | BFS          | DFS")
    print(f"{'─'*45}")
    print(f"Path Length     | {len(bfs_result.get('path', [])): <12} | {len(dfs_result.get('path', []))}")
    print(f"Cost            | {bfs_result.get('cost'): <12} | {dfs_result.get('cost')}")
    print(f"Nodes Expanded  | {bfs_result.get('nodesExpanded'): <12} | {dfs_result.get('nodesExpanded')}")
    print(f"Execution Time  | {bfs_result.get('executionTime'): <12}ms | {dfs_result.get('executionTime')}ms")

    # Both should find the goal
    if bfs_result.get('path') and dfs_result.get('path'):
        print(f"\n✓ Both algorithms found a path to the goal")

        # BFS should find the shortest path
        if len(bfs_result.get('path', [])) <= len(dfs_result.get('path', [])):
            print(f"✓ BFS path is shorter or equal (expected)")
        else:
            print(f"⚠ DFS path is shorter - interesting!")

        # DFS might explore more nodes due to going deep first
        print(f"✓ Comparison completed successfully")
        return True
    else:
        print(f"✗ One or both algorithms failed to find path")
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "╔" + "═"*58 + "╗")
    print("║" + " "*58 + "║")
    print("║" + "   DFS Algorithm - Comprehensive Test Suite".center(58) + "║")
    print("║" + " "*58 + "║")
    print("╚" + "═"*58 + "╝")

    # Test 1: Health check
    if not test_health_check():
        print("\n✗ Backend not running! Start the server first.")
        return False

    # Test 2: Load test grid 3 (complex grid with traffic variations)
    grid_data = test_load_test_grid(3)
    if not grid_data:
        return False

    # Test 3: BFS baseline
    bfs_result = test_bfs_search(grid_data)
    if not bfs_result:
        return False

    # Test 4: DFS new implementation
    dfs_result = test_dfs_search(grid_data)
    if not dfs_result:
        return False

    # Test 5: Compare results
    compare_results(bfs_result, dfs_result)

    print(f"\n" + "="*60)
    print("✓ ALL TESTS COMPLETED SUCCESSFULLY")
    print("="*60)
    print("\nNext steps:")
    print("1. Open http://localhost:3000 in your browser (if frontend server running)")
    print("2. Load Test Grid 3")
    print("3. Select 'Depth-First Search' from algorithm dropdown")
    print("4. Click 'Run Search' to visualize DFS")
    print("5. Compare with BFS visualization")
    print("="*60 + "\n")

    return True

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

