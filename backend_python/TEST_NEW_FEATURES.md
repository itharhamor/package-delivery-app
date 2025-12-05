# Test Suite for New Features

This document describes the test cases for the newly implemented functionality:
- `path()` function
- `plan()` function  
- Greedy Search (GR1, GR2)
- A* Search (AS1, AS2)

## Test Files

### 1. `test_path_function.py`
Tests the `path()` function that returns string format `"plan;cost;nodesExpanded"`.

**Tests:**
- Simple path with BFS
- No path found scenario
- All search strategies (BF, DF, ID, UC, GR1, GR2, AS1, AS2)
- Path with tunnel usage

**Run:**
```bash
python test_path_function.py
```

### 2. `test_plan_function.py`
Tests the `plan()` function with string-based I/O for multi-truck planning.

**Tests:**
- Parse initialState string
- Parse traffic string
- Simple plan (1 truck, 1 customer)
- Multiple customers assignment
- Plan with tunnel
- All search strategies

**Run:**
```bash
python test_plan_function.py
```

### 3. `test_greedy_astar.py`
Tests the new Greedy and A* search algorithms.

**Tests:**
- Greedy Search 1 (Manhattan heuristic)
- Greedy Search 2 (Euclidean heuristic)
- A* Search 1 (Manhattan heuristic)
- A* Search 2 (Euclidean heuristic)
- Heuristic comparison
- Algorithms with obstacles

**Run:**
```bash
python test_greedy_astar.py
```

### 4. `test_all_new.py`
Comprehensive test runner that executes all new test suites.

**Run:**
```bash
python test_all_new.py
```

## Running All Tests

To run all tests (existing + new):

```bash
# Run existing tests
python test_bfs.py
python test_dfs.py
python test_multi_truck.py

# Run new tests
python test_path_function.py
python test_plan_function.py
python test_greedy_astar.py

# Or run all new tests at once
python test_all_new.py
```

## Test Coverage

### path() Function
- ✅ String format validation
- ✅ All search strategies
- ✅ No path scenarios
- ✅ Tunnel usage

### plan() Function
- ✅ String parsing (initialState, traffic)
- ✅ Single truck, single customer
- ✅ Multiple trucks, multiple customers
- ✅ Tunnel support
- ✅ All search strategies
- ✅ Assignment optimization

### Greedy Search
- ✅ GR1 (Manhattan heuristic)
- ✅ GR2 (Euclidean heuristic)
- ✅ Obstacle handling
- ✅ Comparison with other algorithms

### A* Search
- ✅ AS1 (Manhattan heuristic)
- ✅ AS2 (Euclidean heuristic)
- ✅ Optimality verification
- ✅ Obstacle handling
- ✅ Comparison with other algorithms

## Expected Results

All tests should pass. If any test fails:

1. Check the error message
2. Verify the implementation matches the requirements
3. Check that all dependencies are installed
4. Ensure test data is correct

## Notes

- Tests use simple grids for fast execution
- Some tests may show warnings (e.g., tunnel available but not used) - these are expected
- A* algorithms should find optimal paths
- Greedy algorithms may not find optimal paths but should find valid paths
- All algorithms should handle obstacles correctly

