# Package Delivery - Search Algorithms Visualization

A modern Angular frontend application for visualizing search algorithms in a package delivery system.

## Features

- **Grid Visualization**: Interactive canvas-based grid visualization with stores, customers, and tunnels
- **Search Algorithms**: Support for multiple search strategies (BFS, DFS, IDS, UCS, Greedy, A*, AUTO)
- **Multi-Truck Simulation**: Animated visualization of multiple trucks delivering packages
- **Statistics Dashboard**: Real-time statistics including execution time, nodes expanded, path cost, and more
- **Dark/Light Mode**: Toggle between dark and light themes
- **Grid Generation**: Generate random grids or load pre-defined test grids

## Prerequisites

- Node.js (v18 or higher)
- npm or yarn
- Angular CLI (v18 or higher)
- Backend API running on `http://localhost:5000`

## Installation

1. Install dependencies:
```bash
npm install
```

## Development

1. Start the development server:
```bash
npm start
```

2. The application will be available at `http://localhost:4200`

3. Make sure the backend API is running on `http://localhost:5000`

## Usage

### Generating a Grid

1. Set the grid dimensions (width and height)
2. Set the number of stores and packages
3. Click "Generate Grid" to create a random grid
4. Or use one of the pre-defined test grids (Test Grid 1-4)

### Running a Search

1. Select a search strategy from the dropdown
2. Choose a store index and customer index
3. Click "Run Single Search" to find a path from store to customer
4. The path will be visualized on the grid with explored positions highlighted

### Multi-Truck Simulation

1. Generate or load a grid with multiple stores and customers
2. Select a search strategy (AUTO recommended for best results)
3. Click "Run Multi-Truck Search"
4. Watch the animated visualization of trucks moving along their paths
5. View detailed statistics and output in the results panel

### Clearing Search Results

Click "Clear Search" to reset the grid and remove all search visualizations, allowing you to run a new search on the same grid.

### Theme Toggle

Click the theme toggle button in the header to switch between dark and light modes. Your preference is saved in localStorage.

## Project Structure

```
src/
├── app/
│   ├── components/
│   │   ├── grid-visualization/    # Canvas-based grid rendering
│   │   └── statistics-card/        # Statistics display component
│   ├── models/
│   │   └── grid.model.ts          # TypeScript interfaces
│   ├── services/
│   │   └── api.service.ts         # HTTP client for backend API
│   ├── app.component.ts           # Main application component
│   ├── app.component.html         # Main template
│   └── app.component.scss         # Main styles
├── styles.scss                    # Global styles and theme variables
└── main.ts                        # Application bootstrap
```

## API Endpoints

The application communicates with the backend API at `http://localhost:5000`:

- `GET /api/health` - Health check
- `POST /api/generate` - Generate random grid
- `GET /api/testgrid/<n>` - Load test grid
- `POST /api/search` - Run single-truck search
- `POST /api/multi-search` - Run multi-truck search
- `GET /api/status` - Get server status

## Search Strategies

- **BFS**: Breadth-First Search
- **DFS**: Depth-First Search
- **IDS**: Iterative Deepening Search
- **UCS**: Uniform Cost Search
- **GR1**: Greedy Search (Heuristic 1)
- **GR2**: Greedy Search (Heuristic 2)
- **AS1**: A* Search (Heuristic 1)
- **AS2**: A* Search (Heuristic 2)
- **AUTO**: Automatically selects the best strategy
- **AUTO_PER_TRUCK**: Selects best strategy for each truck independently

## Statistics Displayed

- **Execution Time**: Time taken to complete the search (in milliseconds)
- **Nodes Expanded**: Number of nodes explored during search
- **Total Cost**: Total path cost
- **Path Length**: Number of steps in the path
- **Number of Trucks**: (Multi-truck only) Number of trucks used
- **Strategy**: Selected search strategy

## Troubleshooting

### Backend Connection Issues

If you see connection errors:
1. Ensure the backend is running on `http://localhost:5000`
2. Check CORS settings in the backend
3. Verify the API endpoints are accessible

### Grid Not Displaying

1. Check browser console for errors
2. Ensure grid data is properly loaded
3. Try generating a new grid

### Animation Not Working

1. Ensure multi-truck search completed successfully
2. Check that truck paths are valid
3. Try clearing and running the search again

## Building for Production

```bash
npm run build
```

The production build will be in the `dist/` directory.

## License

This project is part of an AI course assignment.

