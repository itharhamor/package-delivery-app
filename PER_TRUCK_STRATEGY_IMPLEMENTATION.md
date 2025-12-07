# Per-Truck Strategy Selection Implementation

## Overview
This document explains the implementation of per-truck strategy selection (AUTO_PER_TRUCK), where each truck can use its own optimal strategy based on which strategy minimizes cost for that specific truck's deliveries.

## Problem Statement

### User Requirement
Users wanted the ability to have different trucks use different strategies:
- **Truck 1 (Store 0)**: Best with BFS (cost: 20)
- **Truck 2 (Store 1)**: Best with UCS (cost: 15)
- **Total with per-truck**: 35 (better than single strategy: 38)

### Solution
Implemented `AUTO_PER_TRUCK` mode that:
- Evaluates all strategies independently for each truck
- Selects best strategy per truck based on average cost to all customers
- Uses per-truck strategies in cost matrix for optimal assignment
- Uses per-truck strategies for path generation

## Implementation Details

### 1. Per-Truck Strategy Evaluation Function
**File:** `backend_python/delivery_search.py`

**Function:** `evaluate_strategy_for_truck()`

- Evaluates a single strategy for a specific truck (store)
- Computes path costs from that store to all customers
- Calculates average cost across all customers
- Returns `(strategy, average_cost)` tuple

**Key Features:**
- Handles missing/invalid paths gracefully
- Returns infinity cost if no valid paths found
- Error handling for individual path failures

### 2. Per-Truck Strategy Selection Function
**File:** `backend_python/delivery_search.py`

**Function:** `select_best_strategy_per_truck()`

- For each truck, evaluates all 8 strategies concurrently
- Selects strategy with minimum average cost for each truck
- Returns dictionary: `{truck_idx: best_strategy}`
- Example: `{0: 'BF', 1: 'UC'}`

**Key Features:**
- Concurrent evaluation per truck (all strategies evaluated in parallel)
- Independent selection per truck
- Fallback to 'BF' if all strategies fail for a truck
- Logging shows which strategy each truck selected

### 3. Modified Cost Matrix Computation
**File:** `backend_python/delivery_search.py`

**Function:** `assign_trucks_to_customers()`

**Changes:**
- Added optional `truck_strategies` parameter
- When `truck_strategies` provided:
  - Each truck uses its own strategy when computing path costs
  - Cost matrix: `cost[i][j] = cost using truck_i's strategy`
- Maintains backward compatibility (single strategy still works)

### 4. Modified Plan Function
**File:** `backend_python/delivery_search.py`

**Function:** `plan()`

**Changes:**
- Added support for 'AUTO_PER_TRUCK' strategy
- When AUTO_PER_TRUCK is used:
  - Calls `select_best_strategy_per_truck()` to get strategies per truck
  - Passes `truck_strategies` to `assign_trucks_to_customers()`
  - Uses per-truck strategies when generating paths
- Returns `(plan_output, selected_strategy_info)` where:
  - `selected_strategy_info` is a dictionary for AUTO_PER_TRUCK
  - `selected_strategy_info` is a string for AUTO or regular strategies

### 5. Updated API Endpoint
**File:** `backend_python/app.py`

**Changes:**
- Added 'AUTO_PER_TRUCK' to strategy mapping
- Handles dictionary return from `plan()` for per-truck strategies
- Updated `plan_output_to_json()` to include `selectedStrategies` dictionary

### 6. Updated Frontend
**Files:** `frontend/public/index.html` and `frontend/js/main.js`

**Changes:**
- Added 'AUTO_PER_TRUCK (Best Per Truck)' option to strategy dropdown
- Updated `displayMultiTruckResults()` to display per-truck strategies
- Shows format: "Truck 1: BFS, Truck 2: UCS"

## How It Works

### Execution Flow

1. **User selects AUTO_PER_TRUCK** in frontend
2. **Backend evaluates strategies per truck:**
   - For Truck 0: Evaluates all 8 strategies → Selects best (e.g., BFS)
   - For Truck 1: Evaluates all 8 strategies → Selects best (e.g., UCS)
   - Results: `{0: 'BF', 1: 'UC'}`
3. **Cost matrix built with per-truck strategies:**
   - Truck 0 uses BFS for all its path costs
   - Truck 1 uses UCS for all its path costs
4. **Assignments made** based on mixed cost matrix
5. **Paths generated** using each truck's selected strategy
6. **Response includes** `selectedStrategies: {"0": "BF", "1": "UC"}`
7. **Frontend displays** which strategy each truck uses

### Cost Matrix Example

```
With AUTO_PER_TRUCK:
                Customer 0  Customer 1  Customer 2
Truck 0 (BFS)       8           10          12
Truck 1 (UCS)       12           14          16

Assignment: Truck 0 → Customer 0,1,2 (total: 30)
            Truck 1 → (none, if Truck 0 handles all)

With single AUTO (both use BFS):
                Customer 0  Customer 1  Customer 2
Truck 0 (BFS)       8           10          12
Truck 1 (BFS)       15           17          19

Assignment: Truck 0 → Customer 0,1 (total: 18)
            Truck 1 → Customer 2 (total: 19)
            Total: 37
```

## Performance Considerations

### Evaluation Time
- **Per-truck evaluation**: num_trucks × num_strategies × num_customers path computations
- **Example**: 2 trucks × 8 strategies × 3 customers = 48 path computations
- **Concurrent execution**: All evaluations run in parallel
- **Estimated time**: ~200-300ms for typical scenarios

### Optimization
- Strategies evaluated concurrently per truck
- All trucks evaluated concurrently
- Results cached during evaluation phase

## Benefits

### 1. Optimal Per-Truck Performance
- Each truck uses its best strategy
- Better total cost than single-strategy AUTO
- Adapts to different truck/store characteristics

### 2. Flexibility
- Different trucks can use different strategies
- System adapts to problem structure
- More intelligent than one-size-fits-all

### 3. Transparency
- Shows which strategy each truck uses
- Users understand the optimization
- Helps with debugging and analysis

## Example Use Case

**Scenario:**
- **Store 0**: Located in area with many obstacles → BFS finds better paths (avg cost: 10)
- **Store 1**: Located in open area → UCS finds optimal cost paths (avg cost: 14)

**With AUTO (single strategy):**
- Both use BFS: Truck 0: 20, Truck 1: 18 = **38 total**

**With AUTO_PER_TRUCK:**
- Truck 0 uses BFS: 20
- Truck 1 uses UCS: 15
- **Total: 35** (8% improvement)

## Files Modified

1. **`backend_python/delivery_search.py`**
   - Added `evaluate_strategy_for_truck()` function
   - Added `select_best_strategy_per_truck()` function
   - Modified `assign_trucks_to_customers()` to accept `truck_strategies`
   - Modified `plan()` to handle AUTO_PER_TRUCK
   - Updated path generation to use per-truck strategies

2. **`backend_python/app.py`**
   - Added 'AUTO_PER_TRUCK' to strategy mapping
   - Updated `plan_output_to_json()` to handle `selectedStrategies` dictionary

3. **`frontend/public/index.html`**
   - Added 'AUTO_PER_TRUCK (Best Per Truck)' option

4. **`frontend/js/main.js`**
   - Updated display to show per-truck strategies

## Testing Considerations

- Test with 2 trucks, verify different strategies can be selected
- Test with 1 truck (should behave like regular AUTO)
- Test with 3+ trucks (performance and correctness)
- Verify cost matrix uses correct per-truck strategies
- Verify paths use correct per-truck strategies
- Compare results: AUTO vs AUTO_PER_TRUCK

## Conclusion

The per-truck strategy selection feature provides more granular optimization, allowing each truck to use its own optimal strategy. This can lead to better total costs compared to using a single strategy for all trucks, especially when trucks have different characteristics or are located in different areas of the grid.
