# Package Delivery AI System - Comprehensive Guide for AI Agents

## Project Overview

This is a **Package Delivery Path Planning System** that implements various search algorithms (BFS, DFS, A*, etc.) to find optimal delivery routes on a grid-based map. The system supports:

- Multiple stores and customers on a grid
- Traffic costs on edges (roads between grid cells)
- Tunnels for instant travel between distant points
- Blocked roads (obstacles)
- Real-time visualization of search algorithms

The project has **TWO BACKENDS** (Java and Python) that provide identical REST APIs, and a **JavaScript frontend** for visualization.

---

## Architecture Overview

```
Package-Delivery/
├── backend/               # Java backend (original implementation)
├── backend_python/        # Python backend (complete port)
├── frontend/              # JavaScript web UI
├── docs/                  # Documentation
├── test-cases/            # Test scenarios
└── reports/               # Analysis reports
```

### Tech Stack
- **Backend Options**: Java 11+ OR Python 3.8+
- **Frontend**: Vanilla JavaScript (ES6+), HTML5, CSS3
- **Server**: Java HTTP Server OR Flask (Python)
- **Communication**: REST API with JSON

---

## Backend Architecture

### Python Backend (Recommended - Latest)

Located in: `backend_python/`

#### Core Application Files

**`app.py`** - Main Flask HTTP server
- **Purpose**: REST API server handling all HTTP requests
- **Port**: 5000
- **Key Endpoints**:
  - `GET /api/health` - Health check, returns service status
  - `POST /api/generate` - Generate random grid with stores/customers
  - `POST /api/search` - Execute search algorithm on grid
  - `GET /api/testgrid/<int:grid_num>` - Load predefined test grids (1-3)
  - `GET /api/status` - Get current system status
- **CORS**: Enabled for frontend communication
- **Functions**:
  - `parse_grid_data(dict)` - Converts JSON to GridData object
  - `grid_to_dict(GridData)` - Converts GridData to JSON-serializable dict
  - Routes handle validation, error handling, and response formatting

**`delivery_search.py`** - Main search orchestration
- **Purpose**: Entry point for all search algorithms
- **Function**: `find_path(grid, start, goal, strategy)` 
  - Routes to appropriate search algorithm based on strategy code
  - Returns SearchResult with path, cost, nodes expanded, etc.
- **Supported Strategies**:
  - `BFS` - Breadth-First Search
  - `DFS` - Depth-First Search
  - `ID` - Iterative Deepening (not yet implemented)
  - `UC` - Uniform Cost Search (not yet implemented)
  - `GR1/GR2` - Greedy Best-First (not yet implemented)
  - `AS1/AS2` - A* Search (not yet implemented)

#### Model Classes (`models/`)

**`models/__init__.py`**
- Exports all model classes for easy importing

**`models/grid_data.py`** - Grid representation
- **Class**: `GridData(m, n)`
  - `m`: Width (columns)
  - `n`: Height (rows)
  - `stores: List[Point]` - Store locations
  - `customers: List[Point]` - Customer/delivery locations
  - `tunnels: List[Tunnel]` - Tunnel connections
  - `traffic: Dict[(Point, Point), int]` - Edge costs (0 = blocked)
- **Methods**:
  - `get_neighbors(point)` - Returns adjacent cells with costs
  - `is_valid(point)` - Check if point is within grid bounds
  - `get_tunnel_at(point)` - Get tunnel entrance if exists

**`models/point.py`** - Coordinate representation
- **Class**: `Point(x, y)`
  - Immutable coordinate on grid
  - Hashable (can be used in sets/dicts)
  - `x`: Column index (0-based)
  - `y`: Row index (0-based)

**`models/tunnel.py`** - Tunnel connections
- **Class**: `Tunnel(a, b)`
  - `a: Point` - First entrance
  - `b: Point` - Second entrance
  - **Methods**:
    - `get_cost()` - Returns Manhattan distance
    - `has_entrance(point)` - Check if point is entrance
    - `get_exit(entrance)` - Get opposite end
    - `connects(p1, p2)` - Check if tunnel connects two points

**`models/node.py`** - Search tree node
- **Class**: `Node(state, parent, action, cost)`
  - Used in search algorithms to track path
  - `state: State` - Current search state
  - `parent: Node` - Previous node in path
  - `action: str` - Action taken to reach this node
  - `cost: float` - Total path cost from start
- **Methods**:
  - `get_path()` - Reconstruct path from root to this node
  - `get_actions()` - Get list of actions taken

**`models/state.py`** - Search state representation
- **Class**: `State(position, packages, delivered)`
  - `position: Point` - Current location
  - `packages: Set[Point]` - Packages currently held
  - `delivered: Set[Point]` - Customers already delivered to
  - Immutable and hashable for efficient duplicate detection
- **Methods**:
  - `is_goal(customers)` - Check if all deliveries complete
  - `__hash__()` - For set/dict usage
  - `__eq__()` - Equality comparison

#### Search Algorithms (`search/`)

**`search/__init__.py`**
- Exports all search algorithm classes

**`search/generic_search.py`** - Base search class
- **Class**: `GenericSearch(grid, start, goal)`
  - Abstract base class for all search algorithms
  - Provides common search infrastructure
- **Methods**:
  - `search()` - Main search loop (implemented by subclasses)
  - `get_neighbors(state)` - Generate successor states
  - `build_result()` - Create SearchResult object
- **Key Concepts**:
  - Uses `Node` to build search tree
  - Tracks visited states to avoid cycles
  - Counts nodes expanded for performance metrics

**`search/bfs.py`** - Breadth-First Search
- **Class**: `BreadthFirstSearch(grid, start, goal)`
- **Algorithm**: Uses FIFO queue
- **Properties**:
  - Complete: Always finds a solution if one exists
  - Optimal: Finds shortest path (by number of steps)
  - Time: O(b^d) where b=branching factor, d=depth
  - Space: O(b^d) - stores all nodes at current level
- **Use Case**: When all actions have equal cost

**`search/dfs.py`** - Depth-First Search
- **Class**: `DepthFirstSearch(grid, start, goal)`
- **Algorithm**: Uses LIFO stack (recursion)
- **Properties**:
  - Complete: No (can get stuck in infinite paths)
  - Optimal: No (returns first solution found)
  - Time: O(b^m) where m=max depth
  - Space: O(bm) - only stores current path
- **Use Case**: When memory is limited, solution depth is known

#### Utilities (`util/`)

**`util/__init__.py`**
- Exports utility classes

**`util/test_grids.py`** - Predefined test scenarios
- **Class**: `TestGrids` (static methods)
- **Methods**:
  - `get_simple_grid_1()` - 5×5 grid, simple path
    - Store at (0,0), Customer at (4,4)
    - All edges have cost 1
    - Optimal path: 8 moves
  - `get_simple_grid_2()` - 6×6 grid with obstacles
    - Diagonal wall forcing detours
    - Tests obstacle avoidance
  - `get_complex_grid()` - 8×8 grid, full features
    - 2 stores, 3 customers
    - 1 tunnel from (1,1) to (6,6)
    - Variable traffic (costs 1-4)
    - Multiple blocked edges
  - `get_expected_solution(index)` - Returns solution description
  - `get_all_test_grids()` - Returns all test grids as list

**`verify_setup.py`** - Environment verification
- Checks Python version
- Verifies Flask installation
- Tests imports of all modules
- Validates project structure

**`test_bfs.py` / `test_dfs.py`** - Algorithm tests
- Unit tests for BFS and DFS algorithms
- Validates correctness on known test cases
- Checks path optimality

#### Configuration Files

**`requirements.txt`** - Python dependencies
```
Flask==3.0.0
flask-cors==4.0.0
```

**`run.bat` / `run.sh`** - Server startup scripts
- Windows batch file / Unix shell script
- Starts Flask server on port 5000

**`test.bat`** - Test runner script
- Runs all unit tests

---

### Java Backend (Original)

Located in: `backend/src/code/`

#### Core Structure (Mirrors Python)

**API Layer** (`api/`)
- `SimpleHttpServer.java` - Main HTTP server (port 8080)
- `BaseHandler.java` - Abstract handler with common functionality
- `HealthCheckHandler.java` - `/api/health` endpoint
- `GenerateGridHandler.java` - `/api/generate` endpoint
- `SearchHandler.java` - `/api/search` endpoint
- `TestGridHandler.java` - `/api/testgrid` endpoint
- `PlanHandler.java` - Advanced planning endpoint

**Model Layer** (`model/`)
- `GridData.java` - Grid representation
- `Point.java` - Coordinate (record class)
- `Tunnel.java` - Tunnel connection (record class)
- `PlanRequest.java` / `PlanResponse.java` - API DTOs
- `SearchRequest.java` / `SearchResponse.java` - API DTOs

**Search Layer** (`search/`)
- `BreadthFirstSearch.java` - BFS implementation
- `DepthFirstSearch.java` - DFS implementation
- `AStarSearch.java` - A* implementation
- `UniformCostSearch.java` - UCS implementation

**Utility Layer** (`util/`)
- `TestGrids.java` - Predefined test grids
- `GridGenerator.java` - Random grid generation
- `GridParser.java` - Parse grid formats
- `PathExtractor.java` - Extract paths from search results
- `Visualizer.java` - Console visualization

**Main Classes**
- `Main.java` - Entry point
- `DeliveryPlanner.java` - High-level planning
- `DeliverySearch.java` - Search orchestration
- `GenericSearch.java` - Base search class
- `Node.java` - Search tree node
- `State.java` - Search state

---

## Frontend Architecture

Located in: `frontend/`

### File Structure

```
frontend/
├── public/
│   └── index.html          # Main HTML page
├── css/
│   ├── main.css            # Global styles, layout
│   ├── grid.css            # Grid visualization styles
│   ├── controls.css        # Control panel styles
│   └── statistics.css      # Results display styles
└── js/
    ├── main.js             # Application entry point, event handlers
    ├── apiService.js       # Backend communication
    ├── gridRenderer.js     # Grid drawing and visualization
    ├── pathAnimator.js     # Path animation
    └── utils.js            # Helper functions
```

### HTML

**`public/index.html`** - Main application page
- **Structure**:
  - Header with title and description
  - Control panel (left sidebar):
    - Grid configuration inputs (width, height, stores, packages)
    - Generate Grid button
    - Algorithm selector dropdown
    - Run Search button
    - Legend explaining cell types
    - Test Grid buttons (1-3)
  - Main content area:
    - Grid canvas for visualization
    - Status display
    - Results panel (path, cost, nodes expanded)
    - Expected solution display (for test grids)
  - Statistics section
- **Key Elements**:
  - `#gridWidth`, `#gridHeight` - Grid dimension inputs
  - `#numStores`, `#numPackages` - Entity count inputs
  - `#algorithm` - Algorithm selection dropdown
  - `#generateBtn` - Generate random grid
  - `#runBtn` - Execute search
  - `#testGrid1Btn`, `#testGrid2Btn`, `#testGrid3Btn` - Load test grids
  - `#gridCanvas` - Main visualization area
  - `#statusMessage` - Current operation status
  - `#resultsPanel` - Search results display

### CSS Stylesheets

**`css/main.css`** - Global styles
- CSS variables for theming (colors, spacing)
- Layout structure (flexbox/grid)
- Container and header styles
- Typography
- Button base styles
- Status message styling (success, error, running states)

**`css/grid.css`** - Grid visualization
- Canvas container styling
- Cell rendering styles
- Cell type colors:
  - Stores: Blue (#2196F3)
  - Customers: Green (#4CAF50)
  - Tunnels: Purple (#9C27B0)
  - Blocked: Red (#F44336)
  - Path: Yellow (#FFC107)
  - Visited: Light gray
- Hover effects
- Cell labels and emoji rendering

**`css/controls.css`** - Control panel
- Sidebar layout
- Form group styling
- Input and select styling
- Button variants (primary, secondary, success)
- Legend item styling
- Test grid button layout

**`css/statistics.css`** - Results display
- Results panel layout
- Statistics grid
- Metric display styling
- Expected solution box
- Animation for result appearance

### JavaScript Modules

**`js/main.js`** - Application controller (494 lines)
- **Purpose**: Main entry point, orchestrates all functionality
- **Global State**:
  - `currentGridData` - Currently loaded grid
- **Initialization**:
  - `DOMContentLoaded` event listener
  - Auto-detects backend (Python port 5000 or Java port 8080)
  - Sets up all event listeners
- **Key Functions**:
  - `setupEventListeners()` - Wire up UI controls
  - `handleGenerateGrid()` - Generate random grid via API
    - Validates inputs (3-20 for dimensions)
    - Calls `apiService.generateGrid()`
    - Renders grid via `gridRenderer.render()`
    - Enables "Run Search" button
  - `handleRunSearch()` - Execute search algorithm
    - Gets selected algorithm
    - Validates grid exists
    - Calls `apiService.runSearch()`
    - Displays comprehensive results
    - Animates solution path
  - `handleLoadTestGrid(index)` - Load test grid (1-3)
    - Calls `apiService.loadTestGrid(index)`
    - Displays expected solution
    - Clears previous results
  - `displaySearchResults(result)` - Show search outcome
    - Path found or not found
    - Path cost and length
    - Nodes expanded
    - Memory usage
    - Time taken
  - `updateStatus(message, type)` - Update status display
    - Types: 'success', 'error', 'running'
  - `clearResults()` - Reset results display

**`js/apiService.js`** - Backend communication (143 lines)
- **Purpose**: Abstracts all HTTP API calls
- **Configuration**:
  - `API_BASE_URL` - Backend URL (auto-detected)
- **Methods**:
  - `detectBackend()` - Auto-detect running backend
    - Tries port 5000 (Python) first
    - Falls back to port 8080 (Java)
    - Returns 'python', 'java', or null
  - `setBackendUrl(port)` - Manually set backend
  - `generateGrid(width, height, numStores, numPackages)` - Generate random grid
    - POST to `/api/generate`
    - Returns GridData JSON
  - `runSearch(gridData, algorithm, storeIndex, customerIndex)` - Execute search
    - POST to `/api/search`
    - Sends grid, strategy, indices
    - Returns SearchResult JSON
  - `loadTestGrid(index)` - Load predefined test grid
    - GET to `/api/testgrid/{index}`
    - Returns {testGridIndex, expectedSolution, gridData}
  - `healthCheck()` - Check backend status
    - GET to `/api/health`
- **Error Handling**:
  - Catches network errors
  - Parses error responses
  - Provides user-friendly messages

**`js/gridRenderer.js`** - Grid visualization (320 lines)
- **Purpose**: Draws and updates grid canvas
- **Class**: `GridRenderer`
- **Configuration**:
  - `CELL_SIZE` - Pixel size of each cell (60px)
  - `PADDING` - Canvas padding (20px)
  - Color constants for each cell type
- **Methods**:
  - `render(gridData)` - Draw complete grid
    - Sets canvas size
    - Draws grid lines
    - Draws cells with appropriate styling
    - Adds labels and emojis
  - `drawCell(x, y, type)` - Draw individual cell
    - Types: 'store', 'customer', 'tunnel', 'blocked', 'empty', 'path'
  - `drawPath(path, tunnelUsed)` - Highlight solution path
    - Draws yellow path cells
    - Shows tunnel usage
  - `animatePath(path, delay)` - Animated path drawing
    - Step-by-step visualization
    - Configurable delay between steps
  - `highlightCell(x, y, color)` - Temporary highlight
  - `clear()` - Clear canvas
- **Cell Rendering**:
  - Stores: Blue with 🏪 emoji
  - Customers: Green with 🏠 emoji
  - Tunnels: Purple with 🚇 emoji
  - Blocked: Red with ⛔ emoji
  - Path: Yellow with 🛤️ emoji

**`js/pathAnimator.js`** - Path animation (87 lines)
- **Purpose**: Animate solution path step-by-step
- **Class**: `PathAnimator`
- **Methods**:
  - `animate(path, gridData, renderer)` - Main animation
    - Async function
    - Draws each step with delay
    - Shows direction arrows
    - Highlights current position
  - `drawStep(step, position)` - Draw single animation frame
  - `drawArrow(from, to)` - Draw direction indicator
  - `pause(ms)` - Async delay utility
- **Features**:
  - Smooth transitions
  - Direction indicators
  - Configurable speed
  - Can be interrupted

**`js/utils.js`** - Helper functions (45 lines)
- **Purpose**: Common utility functions
- **Functions**:
  - `formatNumber(num)` - Format numbers with commas
  - `formatTime(ms)` - Format milliseconds to readable string
  - `calculateManhattanDistance(p1, p2)` - Distance calculation
  - `debounce(func, wait)` - Debounce function calls
  - `throttle(func, limit)` - Throttle function calls
  - `parseCoordinates(str)` - Parse "(x,y)" string
  - `validateGridDimensions(m, n)` - Validate grid size
  - `clamp(value, min, max)` - Clamp value to range

---

## Data Structures & Formats

### GridData JSON Format
```json
{
  "m": 8,                    // Width (columns)
  "n": 8,                    // Height (rows)
  "stores": [
    {"x": 0, "y": 0},       // Store coordinates
    {"x": 7, "y": 0}
  ],
  "customers": [
    {"x": 3, "y": 3},       // Customer/delivery coordinates
    {"x": 7, "y": 7},
    {"x": 0, "y": 7}
  ],
  "tunnels": [
    {
      "a": {"x": 1, "y": 1},  // Tunnel entrance A
      "b": {"x": 6, "y": 6}   // Tunnel entrance B
    }
  ],
  "traffic": [              // List of edges with costs
    {
      "from": {"x": 0, "y": 0},
      "to": {"x": 1, "y": 0},
      "cost": 1            // 0 means blocked
    }
  ]
}
```

### SearchResult JSON Format
```json
{
  "success": true,
  "path": [
    {"x": 0, "y": 0},
    {"x": 1, "y": 0},
    {"x": 2, "y": 0}
  ],
  "actions": ["right", "right"],
  "cost": 2,
  "nodesExpanded": 15,
  "memoryUsed": 1024,
  "timeMs": 5,
  "tunnelUsed": false,
  "message": "Path found successfully"
}
```

---

## API Endpoints Reference

### Common to Both Backends

**Health Check**
```
GET /api/health
Response: {"status": "running", "service": "...", "version": "..."}
```

**Generate Grid**
```
POST /api/generate
Body: {
  "m": 8,
  "n": 8,
  "numStores": 1,
  "numPackages": 3
}
Response: GridData JSON
```

**Run Search**
```
POST /api/search
Body: {
  "gridData": {...},
  "strategy": "BFS",      // BFS, DFS, AS1, AS2, etc.
  "storeIndex": 0,
  "customerIndex": 0
}
Response: SearchResult JSON
```

**Load Test Grid**
```
GET /api/testgrid/{index}    // Python: /api/testgrid/1
GET /api/testgrid?index={n}  // Java: /api/testgrid?index=1
Response: {
  "testGridIndex": 1,
  "expectedSolution": "...",
  "gridData": {...}
}
```

---

## Running the Project

### Python Backend
```bash
cd backend_python
python -m pip install -r requirements.txt
python app.py
# Server runs on http://localhost:5000
```

### Java Backend
```bash
cd backend
javac -d bin src/**/*.java
java -cp bin code.api.SimpleHttpServer
# Server runs on http://localhost:8080
```

### Frontend
```bash
cd frontend
python -m http.server 8000
# Open browser to http://localhost:8000/public/index.html
```

Or open `frontend/public/index.html` directly in a browser (may have CORS issues).

---

## Search Algorithm Details

### Breadth-First Search (BFS)
- **Strategy Code**: `BFS`
- **Data Structure**: FIFO Queue
- **Expansion Order**: Level by level (shallow to deep)
- **Completeness**: Yes (if solution exists)
- **Optimality**: Yes (for unweighted graphs)
- **Space Complexity**: O(b^d)
- **Best For**: Shortest path, all edges equal cost

### Depth-First Search (DFS)
- **Strategy Code**: `DFS`
- **Data Structure**: LIFO Stack (or recursion)
- **Expansion Order**: Deep first, then backtrack
- **Completeness**: No (can get stuck in infinite branches)
- **Optimality**: No (returns first solution found)
- **Space Complexity**: O(bd)
- **Best For**: Memory-constrained scenarios

### A* Search (Planned)
- **Strategy Code**: `AS1`, `AS2`
- **Data Structure**: Priority Queue (f = g + h)
- **Heuristic**: Manhattan distance
- **Completeness**: Yes (with admissible heuristic)
- **Optimality**: Yes (with admissible heuristic)
- **Best For**: Optimal paths with weighted edges

---

## Key Concepts

### Grid Coordinates
- Origin (0,0) is at top-left
- X increases rightward (columns)
- Y increases downward (rows)
- Valid range: 0 ≤ x < m, 0 ≤ y < n

### Movement
- 4-directional: up, down, left, right
- Diagonal movement: Not allowed
- Move cost: Defined by traffic[from][to]
- Blocked edges: traffic[from][to] = 0

### Tunnels
- Instant teleportation between two points
- Cost: Manhattan distance between endpoints
- Bidirectional: Can enter from either end
- One-time use per path (in some variants)

### Search State
- Position: Current location on grid
- Packages: Which packages currently held
- Delivered: Which customers already served
- State equality: Same position + same packages + same delivered

---

## Common Issues & Solutions

### Issue: 404 Error on Test Grid 3
**Cause**: API endpoint mismatch between frontend and backend
- Frontend was calling `/api/testgrid?index=3` (query param)
- Python backend expects `/api/testgrid/3` (path param)
**Solution**: Changed frontend to use path parameter format

### Issue: 500 Error on Test Grid Load
**Cause**: Tunnel class had dataclass decorator conflicting with custom `__new__` method
- Attributes `a` and `b` were not being initialized properly
**Solution**: Removed dataclass decorator, made Tunnel a regular class with `__init__`

### Issue: Backend Not Detected
**Cause**: Backend not running or frontend can't reach it
**Solution**: 
- Ensure backend is running on correct port (5000 or 8080)
- Check CORS is enabled on backend
- Verify no firewall blocking localhost connections

### Issue: Grid Not Rendering
**Cause**: Canvas element not found or gridRenderer not initialized
**Solution**: 
- Verify HTML has `<canvas id="gridCanvas">`
- Check JavaScript files loaded in correct order
- Inspect browser console for errors

---

## Testing

### Unit Tests (Python)
```bash
cd backend_python
python test_bfs.py    # Test BFS algorithm
python test_dfs.py    # Test DFS algorithm
```

### Manual Testing
1. Start backend
2. Start frontend
3. Click "Generate Grid" - should create random grid
4. Select algorithm and click "Run Search"
5. Load Test Grid 1, 2, 3 - should load without errors
6. Verify paths are highlighted correctly

### Test Grids
- **Test Grid 1**: Simple 5×5, validates basic pathfinding
- **Test Grid 2**: 6×6 with obstacles, tests detour logic
- **Test Grid 3**: 8×8 complex, tests all features (tunnels, traffic, multiple stores)

---

## Extension Points for AI Agents

### Adding New Search Algorithms
1. Create new class in `search/` inheriting from `GenericSearch`
2. Implement `search()` method with algorithm logic
3. Register strategy code in `delivery_search.py`
4. Add option to frontend `algorithm` dropdown
5. Write unit tests

### Adding New Features
- **Multiple Packages**: Modify State to track package pickup
- **Capacity Limits**: Add vehicle capacity constraint
- **Time Windows**: Add delivery time constraints
- **Dynamic Obstacles**: Real-time obstacle updates
- **Multi-Agent**: Multiple delivery vehicles

### Improving Visualization
- Add heatmap for nodes explored
- Show search tree expansion
- Display frontier and explored sets
- 3D visualization option
- Export results to video/GIF

---

## Project Status

### Completed
✅ Python backend fully functional
✅ Java backend implemented
✅ BFS and DFS algorithms working
✅ REST API complete
✅ Frontend visualization working
✅ Test grids defined
✅ Auto backend detection
✅ Path animation
✅ CORS enabled

### In Progress / Planned
🔄 A* Search implementation
🔄 Uniform Cost Search
🔄 Iterative Deepening
🔄 Greedy Best-First Search
🔄 Multi-delivery optimization
🔄 Performance benchmarking

### Known Limitations
- Single delivery per search (store → customer)
- No real-time obstacle updates
- Limited to rectangular grids
- No pathfinding caching

---

## For AI Agents: Quick Start

When working on this project:

1. **Choose Backend**: Python (`backend_python/`) is recommended and most up-to-date
2. **Key Files**: 
   - Modify search algorithms in `search/`
   - API changes in `app.py`
   - Frontend logic in `js/main.js`
   - Visualization in `js/gridRenderer.js`
3. **Test Changes**:
   - Run unit tests: `python test_bfs.py`
   - Start backend: `python app.py`
   - Load frontend and test manually
4. **API Contract**: Keep request/response formats compatible between frontend and backend
5. **Coordinate System**: Remember (0,0) is top-left, Y increases downward

---

## Useful Commands

```bash
# Python Backend
cd backend_python
pip install -r requirements.txt
python app.py                    # Start server
python test_bfs.py              # Run BFS tests
python verify_setup.py          # Verify installation

# Frontend
cd frontend
python -m http.server 8000      # Serve files

# Testing API
curl http://localhost:5000/api/health
curl -X POST http://localhost:5000/api/generate -H "Content-Type: application/json" -d '{"m":5,"n":5,"numStores":1,"numPackages":1}'
```

---

## Architecture Principles

1. **Separation of Concerns**: Backend (logic) vs Frontend (visualization)
2. **RESTful API**: Stateless communication, JSON format
3. **Modularity**: Each search algorithm is independent
4. **Extensibility**: Easy to add new algorithms/features
5. **Language Agnostic**: Java and Python backends interchangeable
6. **Testability**: Unit tests for core algorithms

---

This guide should provide any AI agent with complete understanding of the project structure, implementation details, and how to extend or modify the system.
