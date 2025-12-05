# Integrate plan() Function for Multi-Truck Delivery

## Summary
This PR integrates the `plan()` function into the multi-truck search endpoint, ensuring correct truck assignment (one truck per store) and proper return trip handling. The implementation groups multiple deliveries by the same truck into combined paths and supports all search strategies.

## Branch Name
```
feature/integrate-plan-function-multi-truck
```

## Commit Message
```
feat: Integrate plan() function for multi-truck delivery assignment

- Extended parse_initial_state() to support stores in initialState format
- Modified /api/multi-search endpoint to use plan() function instead of multi_* functions
- Added helper functions for GridData to string format conversion
- Fixed truck path grouping to ensure one truck per store
- Added return trip computation after each delivery
- Updated frontend to display customer deliveries per truck
- Maintained backward compatibility with existing API contract

Fixes issue where multiple deliveries created separate truck entries.
Now correctly groups deliveries by truck with return trips included.
```

## Pull Request Description

### 🎯 Problem
- Multi-truck search was using separate search functions that didn't properly enforce one truck per store
- Multiple deliveries by the same truck were displayed as separate trucks
- Return trips to stores were not included in the paths

### ✨ Solution
Integrated the existing `plan()` function which:
- Uses `assign_trucks_to_customers()` for optimal assignment
- Groups deliveries by truck into combined paths
- Includes return trips: Store → Customer → Store → Customer...
- Supports all search strategies (BFS, DFS, IDS, UCS, Greedy, A*)

### 🔧 Changes

#### Backend (`backend_python/`)
1. **`delivery_search.py`**
   - Extended `parse_initial_state()` to support stores in format
   - Format: `"m;n;P;S;stores;customers;tunnels"` (backward compatible)

2. **`app.py`**
   - Modified `/api/multi-search` to use `plan()` function
   - Added `grid_to_initial_state_string()` - converts GridData to string format
   - Added `grid_to_traffic_string()` - converts traffic data to string format
   - Added `actions_to_positions()` - converts actions to position strings
   - Added `plan_output_to_json()` - converts plan output to JSON with truck grouping
   - Added `_find_return_path()` - computes return paths after deliveries
   - Strategy mapping for frontend strategy names

#### Frontend (`frontend/js/`)
1. **`main.js`**
   - Updated `displayMultiTruckResults()` to show customer deliveries per truck
   - Displays `customerIndices` array when available

### 📊 Key Features

✅ **One Truck Per Store**: Correctly enforces requirement  
✅ **Return Trips**: Trucks return to store after each delivery  
✅ **Strategy Support**: All search algorithms supported  
✅ **Optimal Assignment**: Uses cost-based assignment optimization  
✅ **Backward Compatible**: No breaking changes to API  

### 🧪 Testing
- [x] Tested with 2 stores, 3 customers
- [x] Verified truck count equals store count
- [x] Tested with different search strategies
- [x] Verified return trips in paths
- [x] Tested backward compatibility

### 📝 Notes
- Execution is sequential (not concurrent) - potential optimization for future
- Unused imports (`find_multi_truck_path*`) can be removed in future cleanup
- All existing tests should pass

### 🔗 Related
- Addresses requirement: "For each store we have only one truck"
- Addresses requirement: "Truck returns to store after delivery"

---

**Ready for Review** ✅
