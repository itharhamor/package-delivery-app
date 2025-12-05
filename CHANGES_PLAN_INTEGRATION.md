# Plan Function Integration for Multi-Truck Delivery

## Overview
This change integrates the `plan()` function into the multi-truck search endpoint (`/api/multi-search`), replacing the previous multi-truck search implementations. The integration ensures that truck assignments follow the requirement of one truck per store, with trucks returning to their store after each delivery.

## Changes Made

### 1. Extended `parse_initial_state()` Function
**File:** `backend_python/delivery_search.py`

- Extended the initialState string format to optionally include store locations
- **New Format:** `"m;n;P;S;StoreX_1,StoreY_1,...;CustomerX_1,CustomerY_1,...;TunnelX_1,TunnelY_1,..."`
- **Backward Compatible:** Still supports the old format without stores (stores are auto-generated if not provided)
- Updated parsing logic to handle both formats based on the number of parts in the string

### 2. Modified `/api/multi-search` Endpoint
**File:** `backend_python/app.py`

- **Replaced** the previous multi-truck search functions (`find_multi_truck_path`, `find_multi_truck_path_dfs`, etc.) with the `plan()` function
- Added strategy mapping to convert frontend strategy names (BFS, DFS, etc.) to `plan()` format (BF, DF, etc.)
- Integrated `plan()` function call with proper format conversion

### 3. Added Helper Functions
**File:** `backend_python/app.py`

- **`grid_to_initial_state_string()`**: Converts GridData object to initialState string format required by `plan()`
- **`grid_to_traffic_string()`**: Converts GridData traffic dictionary to traffic string format
- **`actions_to_positions()`**: Converts action sequences (up, down, left, right, tunnel) to position strings ("x,y")
- **`plan_output_to_json()`**: Converts `plan()` string output to JSON format expected by frontend
- **`_find_return_path()`**: Finds optimal return path from customer back to store after delivery

### 4. Enhanced Path Grouping by Truck
**File:** `backend_python/app.py`

- **Fixed Issue:** Previously, each delivery created a separate truck path entry, incorrectly showing multiple trucks
- **Solution:** Grouped all deliveries by truck (store_idx) into a single combined path
- Each truck's path now includes: `Store → Customer1 → Store → Customer2 → Store...`
- Correctly enforces: **One truck per store** requirement
- Trucks return to their store after each delivery before making the next delivery

### 5. Frontend Display Updates
**File:** `frontend/js/main.js`

- Updated `displayMultiTruckResults()` to show which customers each truck delivers to
- Displays `customerIndices` array when available
- Maintains backward compatibility with single `customerIndex` format

## Key Features

### ✅ Correct Truck Assignment
- Uses `assign_trucks_to_customers()` function to determine optimal truck-customer assignments
- Supports all search strategies (BFS, DFS, IDS, UCS, Greedy, A*)
- Minimizes total delivery cost through optimal assignment

### ✅ One Truck Per Store
- Each store has exactly one truck
- Multiple deliveries by the same truck are grouped into a single path
- Frontend correctly displays the number of trucks equal to the number of stores

### ✅ Return Trips
- Trucks return to their store after each delivery
- Return paths are computed using the same search strategy
- Combined paths show the complete journey: Store → Customer → Store → Customer...

### ✅ Strategy Support
- All search strategies are supported through the `plan()` function
- Strategy selection affects both:
  - Path computation (how paths are found)
  - Assignment optimization (which truck delivers to which customer)

## Technical Details

### Execution Model
- **Sequential Execution**: All path computations run sequentially (not concurrently)
- Cost matrix computation: O(stores × customers) sequential path searches
- Plan building: Sequential processing of assignments

### Data Flow
1. Frontend sends grid data and strategy to `/api/multi-search`
2. Backend converts GridData to string formats (`initialState`, `traffic`)
3. `plan()` function:
   - Parses inputs
   - Calls `assign_trucks_to_customers()` to find optimal assignments
   - Computes paths for each assignment
   - Returns string format: `"(store_idx,customer_idx);plan;cost;nodesExpanded"` per line
4. `plan_output_to_json()`:
   - Groups assignments by truck
   - Builds combined paths with return trips
   - Converts to JSON format for frontend
5. Frontend displays multi-truck solution

## Files Modified

1. `backend_python/delivery_search.py`
   - Extended `parse_initial_state()` to support stores in format
   - No breaking changes to existing functionality

2. `backend_python/app.py`
   - Modified `/api/multi-search` endpoint to use `plan()` function
   - Added helper functions for format conversion
   - Enhanced path grouping logic

3. `frontend/js/main.js`
   - Updated display to show customer deliveries per truck

## Unused Code

The following imports are no longer used in `app.py` (can be removed in future cleanup):
- `from search.multi_bfs import find_multi_truck_path`
- `from search.multi_dfs import find_multi_truck_path_dfs`
- `from search.multi_iddfs import find_multi_truck_path_iddfs`
- `from search.multi_ucs import find_multi_truck_path_ucs`

These functions are still available in the codebase but are not called by the API endpoint.

## Testing Recommendations

1. Test with different numbers of stores and customers
2. Verify that truck count equals store count
3. Test with different search strategies
4. Verify return trips are included in paths
5. Test with grids containing tunnels
6. Test with traffic constraints

## Breaking Changes

**None** - This change is backward compatible. The frontend API contract remains the same, and the response format is compatible with existing frontend code.
