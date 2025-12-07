# Package Delivery API Documentation

## Overview

This document provides detailed API documentation for the Package Delivery Application backend.

---

## Base URL

```
http://localhost:5000/api
```

---

## Endpoints

### 1. Health Check

**GET** `/api/health`

Check if the API server is running.

**Response:**
```json
{
  "status": "running",
  "service": "Package Delivery API",
  "version": "2.0 (Python)"
}
```

---

### 2. Generate Grid

**POST** `/api/generate`

Generate a random grid with specified parameters.

**Request Body:**
```json
{
  "m": 8,              // Grid width (3-50)
  "n": 8,              // Grid height (3-50)
  "numStores": 1,      // Number of stores
  "numPackages": 1,    // Number of customers/packages
  "numTunnels": 2,     // Number of tunnels (optional, default: 0)
  "blockChance": 0.15  // Probability of blocking routes (optional, default: 0.15)
}
```

**Response:**
```json
{
  "m": 8,
  "n": 8,
  "stores": [{"x": 1, "y": 5}],
  "customers": [{"x": 3, "y": 6}],
  "tunnels": [
    {
      "a": {"x": 2, "y": 2},
      "b": {"x": 5, "y": 5}
    }
  ],
  "traffic": [
    {
      "from": {"x": 0, "y": 0},
      "to": {"x": 1, "y": 0},
      "cost": 2
    },
    {
      "from": {"x": 1, "y": 5},
      "to": {"x": 2, "y": 5},
      "cost": 0  // Blocked route
    }
    // ... more traffic edges
  ]
}
```

**Notes:**
- Traffic edges are bidirectional (both directions stored)
- Cost 0 indicates blocked route
- Cost 1-3 indicates traffic levels (1=low, 2=medium, 3=high)
- Missing edges default to cost 1 (valid route)

---

### 3. Single-Truck Search

**POST** `/api/search`

Find a path from a store to a customer using a search algorithm.

**Request Body:**
```json
{
  "strategy": "BFS",        // Search strategy
  "storeIndex": 0,          // Index of store in stores array
  "customerIndex": 0,       // Index of customer in customers array
  "gridData": {
    "m": 8,
    "n": 8,
    "stores": [{"x": 1, "y": 5}],
    "customers": [{"x": 3, "y": 6}],
    "tunnels": [],
    "traffic": [...]
  }
}
```

**Available Strategies:**
- `BFS` / `BF` - Breadth-First Search
- `DFS` / `DF` - Depth-First Search
- `IDS` / `ID` / `IDDFS` - Iterative Deepening Search
- `UCS` / `UC` - Uniform Cost Search
- `GR1` - Greedy Search 1
- `GR2` - Greedy Search 2
- `AS1` / `ASTAR` / `A*` - A* Search 1
- `AS2` - A* Search 2

**Response (Success):**
```json
{
  "path": ["up", "right", "down", "tunnel", "right"],
  "cost": 5,
  "nodesExpanded": 25,
  "executionTime": 12,
  "exploredPositions": [
    {"x": 1, "y": 5},
    {"x": 1, "y": 6},
    // ... more positions
  ],
  "treeData": [...]
}
```

**Response (No Solution):**
```json
{
  "path": null,
  "cost": -1,
  "nodesExpanded": 50,
  "executionTime": 15,
  "exploredPositions": [...],
  "treeData": []
}
```

**Notes:**
- `cost: -1` indicates no solution found
- `path: null` or empty array indicates no solution
- Explored positions show all nodes visited during search

---

### 4. Multi-Truck Search

**POST** `/api/multi-search`

Find optimal assignment of multiple trucks to customers.

**Request Body:**
```json
{
  "strategy": "AS2",
  "gridData": {
    "m": 8,
    "n": 8,
    "stores": [
      {"x": 1, "y": 5},
      {"x": 0, "y": 0}
    ],
    "customers": [
      {"x": 3, "y": 6},
      {"x": 5, "y": 2}
    ],
    "tunnels": [],
    "traffic": [
      {
        "from": {"x": 1, "y": 5},
        "to": {"x": 2, "y": 5},
        "cost": 0  // Blocked
      }
      // ... more traffic edges
    ]
  }
}
```

**Available Strategies:**
- Same as single-truck search
- `AUTO` - Automatically selects best strategy
- `AUTO_PER_TRUCK` - Selects best strategy for each truck independently

**Response (Success):**
```json
{
  "success": true,
  "truckPaths": [
    {
      "homeIndex": 0,
      "customerIndices": [0, 1],
      "path": ["1,5", "1,6", "2,6", "3,6", "3,6", "1,5", "1,5", "0,0", "1,0", "2,0", "3,0", "4,0", "5,0", "5,1", "5,2", "5,2", "1,5"],
      "cost": 12,
      "nodesExpanded": 45
    }
  ],
  "totalCost": 12,
  "cost": 12,
  "nodesExpanded": 45,
  "numTrucks": 1,
  "selectedStrategy": "AS2"  // If AUTO was used
}
```

**Response (No Solution):**
```json
{
  "success": false,
  "truckPaths": [],
  "totalCost": 0,
  "cost": 0,
  "nodesExpanded": 0,
  "numTrucks": 1,
  "message": "No solution found"
}
```

**Notes:**
- `truckPaths` contains combined paths for each truck
- Path format: array of position strings `"x,y"`
- Each truck can deliver to multiple customers
- Trucks return to their home store after each delivery

---

### 5. Get Test Grid

**GET** `/api/testgrid/<grid_num>`

Load a pre-defined test grid.

**Parameters:**
- `grid_num` (1-4) - Test grid number

**Response:**
```json
{
  "testGridIndex": 1,
  "expectedSolution": "Expected solution description",
  "gridData": {
    "m": 8,
    "n": 8,
    "stores": [...],
    "customers": [...],
    "tunnels": [...],
    "traffic": [...]
  }
}
```

---

### 6. Get Status

**GET** `/api/status`

Get current system status and grid information.

**Response:**
```json
{
  "status": "running",
  "currentGrid": {
    "dimensions": "8x8",
    "stores": 1,
    "customers": 1,
    "tunnels": 2,
    "roads": 45
  }
}
```

---

## Data Models

### Point
```typescript
interface Point {
  x: number;  // X coordinate (0 to m-1)
  y: number;  // Y coordinate (0 to n-1)
}
```

### Traffic Edge
```typescript
interface Traffic {
  from: Point;
  to: Point;
  cost: number;  // 0 = blocked, 1-3 = traffic level
}
```

### Tunnel
```typescript
interface Tunnel {
  a: Point;  // Tunnel entrance
  b: Point;  // Tunnel exit
}
```

### GridData
```typescript
interface GridData {
  m: number;           // Grid width
  n: number;           // Grid height
  stores: Point[];     // Store locations
  customers: Point[];  // Customer locations
  tunnels: Tunnel[];   // Tunnel connections
  traffic: Traffic[];  // Traffic/road information
}
```

### SearchResult
```typescript
interface SearchResult {
  path: string[] | null;           // Action sequence or null
  cost: number;                    // Total cost (-1 if no solution)
  nodesExpanded: number;           // Nodes explored
  executionTime: number;            // Time in milliseconds
  exploredPositions: Point[];       // All positions visited
  treeData: any[];                 // Search tree structure
}
```

### MultiSearchResult
```typescript
interface MultiSearchResult {
  success: boolean;                // Whether solution was found
  truckPaths: TruckPath[];         // Paths for each truck
  totalCost: number;               // Sum of all path costs
  cost: number;                    // Same as totalCost
  nodesExpanded: number;           // Total nodes expanded
  numTrucks: number;               // Number of trucks used
  selectedStrategy?: string;        // If AUTO was used
  selectedStrategies?: {           // If AUTO_PER_TRUCK was used
    [truckIndex: string]: string;
  };
  message?: string;                // Error or info message
}
```

### TruckPath
```typescript
interface TruckPath {
  homeIndex: number;               // Index of home store
  customerIndices: number[];       // Indices of customers delivered to
  path: string[];                  // Position sequence ["x,y", ...]
  cost: number;                    // Total cost for this truck
  nodesExpanded: number;           // Nodes expanded for this truck
}
```

---

## Traffic and Blocked Routes

### Traffic Cost Values

- **0** - Blocked route (cannot traverse)
- **1** - Low traffic (fast movement)
- **2** - Medium traffic (moderate movement)
- **3** - High traffic (slow movement)

### Bidirectional Edges

**Important:** All roads are bidirectional. When you send a traffic edge:
```json
{
  "from": {"x": 1, "y": 5},
  "to": {"x": 2, "y": 5},
  "cost": 0
}
```

The backend automatically stores both directions:
- `(1,5) -> (2,5): 0` ✅ Blocked
- `(2,5) -> (1,5): 0` ✅ Also blocked

### Default Behavior

- **Missing edges:** If an edge is not in the traffic array, it defaults to cost 1 (valid, low traffic)
- **Explicit blocking:** To block a route, you must explicitly set cost to 0
- **Both directions:** Blocking one direction automatically blocks the reverse

---

## Search Algorithms

### Breadth-First Search (BFS)
- Guarantees shortest path (in terms of number of steps)
- Complete and optimal for unweighted graphs
- Uses queue (FIFO)

### Depth-First Search (DFS)
- May find solution faster but not guaranteed optimal
- Uses stack (LIFO)
- May explore deep paths before finding solution

### Iterative Deepening Search (IDS)
- Combines benefits of BFS and DFS
- Guarantees optimal solution
- Memory efficient

### Uniform Cost Search (UCS)
- Optimal for weighted graphs
- Always expands lowest-cost node first
- Similar to Dijkstra's algorithm

### Greedy Search (GR1, GR2)
- Uses heuristic to guide search
- Fast but not guaranteed optimal
- GR1 and GR2 use different heuristics

### A* Search (AS1, AS2)
- Combines UCS with heuristic
- Optimal if heuristic is admissible
- AS1 and AS2 use different heuristics

---

## Error Handling

### Common Error Responses

**400 Bad Request:**
```json
{
  "error": "Grid data is required"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Search error: [detailed error message]"
}
```

### No Solution Cases

When no path exists:
- Single-truck: `cost: -1`, `path: null`
- Multi-truck: `success: false`, `message: "No solution found"`

---

## Examples

### Example 1: Simple Search

```bash
curl -X POST http://localhost:5000/api/search \
  -H "Content-Type: application/json" \
  -d '{
    "strategy": "BFS",
    "storeIndex": 0,
    "customerIndex": 0,
    "gridData": {
      "m": 5,
      "n": 5,
      "stores": [{"x": 0, "y": 0}],
      "customers": [{"x": 4, "y": 4}],
      "tunnels": [],
      "traffic": []
    }
  }'
```

### Example 2: Grid with Blocked Routes

```bash
curl -X POST http://localhost:5000/api/multi-search \
  -H "Content-Type: application/json" \
  -d '{
    "strategy": "UCS",
    "gridData": {
      "m": 3,
      "n": 3,
      "stores": [{"x": 0, "y": 0}],
      "customers": [{"x": 2, "y": 2}],
      "tunnels": [],
      "traffic": [
        {"from": {"x": 0, "y": 0}, "to": {"x": 1, "y": 0}, "cost": 0},
        {"from": {"x": 0, "y": 0}, "to": {"x": 0, "y": 1}, "cost": 0}
      ]
    }
  }'
```

This should return `success: false` if all paths are blocked.

---

## Debugging

### Enable Debug Logging

The backend automatically logs:
- Traffic segments count
- Blocked routes count
- List of blocked edges
- Plan output preview

Check console output for detailed information.

### Common Issues

1. **Solution found when should be none:**
   - Check if both directions of blocked edges are stored
   - Verify traffic data includes all blocked routes
   - Check if alternative path exists (tunnels, unblocked edges)

2. **Traffic not showing:**
   - Enable `showTraffic` in frontend
   - Check if traffic data is being sent
   - Verify traffic visualization is enabled

3. **Edit mode not working:**
   - Check if edit mode is enabled
   - Verify click handlers are set up
   - Check browser console for errors

---

## Version

Current API Version: **2.0**

---

## Support

For issues or questions, check the console logs for detailed error messages and debug information.

