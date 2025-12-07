import { Component, OnInit } from '@angular/core';
import { ApiService } from './services/api.service';
import { GridData, SearchResult, MultiSearchResult, Point, TruckPath } from './models/grid.model';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { GridVisualizationComponent } from './components/grid-visualization/grid-visualization.component';
import { StatisticsCardComponent } from './components/statistics-card/statistics-card.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, GridVisualizationComponent, StatisticsCardComponent],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.scss']
})
export class AppComponent implements OnInit {
  title = 'Package Delivery - Search Algorithms';

  // Grid data
  gridData: GridData | null = null;
  originalGridData: GridData | null = null;

  // Search configuration
  selectedStrategy: string = 'BFS';
  storeIndex: number = 0;
  customerIndex: number = 0;
  strategies: string[] = ['BFS', 'DFS', 'IDS', 'UCS', 'GR1', 'GR2', 'AS1', 'AS2', 'AUTO', 'AUTO_PER_TRUCK'];

  // Grid generation
  gridWidth: number = 8;
  gridHeight: number = 8;
  numStores: number = 1;
  numPackages: number = 1;

  // Search results
  searchResult: SearchResult | null = null;
  multiSearchResult: MultiSearchResult | null = null;
  searchPath: Point[] = [];
  exploredPositions: Point[] = [];
  truckPaths: TruckPath[] = [];

  // Animation
  isAnimating: boolean = false;
  animationStep: number = 0;
  animationInterval: any = null;
  multiTruckExecutionTime: number = 0;
  animationSpeed: number = 150; // milliseconds per step (lower = faster)

  // Theme
  isDarkMode: boolean = false;

  // Multi-truck output
  multiTruckOutput: string = '';

  // Traffic visualization
  showTraffic: boolean = false;

  // Grid editing
  editMode: boolean = false;
  editTool: 'store' | 'customer' | 'traffic' | 'block' | 'tunnel' | 'delete' = 'store';
  trafficCost: number = 1;
  tunnelStart: Point | null = null;

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.checkTheme();
    this.checkApiHealth();
  }

  checkTheme(): void {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
      this.isDarkMode = savedTheme === 'dark';
      this.applyTheme();
    }
  }

  checkApiHealth(): void {
    this.apiService.healthCheck().subscribe({
      next: (response) => console.log('API Health:', response),
      error: (error) => console.error('API Health Check Failed:', error)
    });
  }

  toggleTheme(): void {
    this.isDarkMode = !this.isDarkMode;
    this.applyTheme();
    localStorage.setItem('theme', this.isDarkMode ? 'dark' : 'light');
  }

  applyTheme(): void {
    if (this.isDarkMode) {
      document.documentElement.setAttribute('data-theme', 'dark');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
  }

  generateGrid(): void {
    const startTime = performance.now();
    this.apiService.generateGrid(this.gridWidth, this.gridHeight, this.numStores, this.numPackages)
      .subscribe({
        next: (data) => {
          this.gridData = data;
          this.originalGridData = JSON.parse(JSON.stringify(data));
          this.clearSearch();
          const endTime = performance.now();
          console.log(`Grid generated in ${(endTime - startTime).toFixed(2)}ms`);
        },
        error: (error) => {
          console.error('Error generating grid:', error);
          alert('Failed to generate grid. Make sure the backend is running on http://localhost:5000');
        }
      });
  }

  createEmptyGrid(): void {
    this.gridData = {
      m: this.gridWidth,
      n: this.gridHeight,
      stores: [],
      customers: [],
      tunnels: [],
      traffic: []
    };
    this.originalGridData = JSON.parse(JSON.stringify(this.gridData));
    this.clearSearch();
  }

  toggleEditMode(): void {
    this.editMode = !this.editMode;
    if (this.editMode) {
      this.clearSearch();
      this.tunnelStart = null;
      // Automatically show traffic when entering edit mode
      this.showTraffic = true;
    }
  }

  onGridCellClick(point: Point): void {
    if (!this.editMode || !this.gridData) return;

    // Create a new reference to trigger change detection
    const newGridData = { ...this.gridData };
    newGridData.stores = [...this.gridData.stores];
    newGridData.customers = [...this.gridData.customers];
    newGridData.tunnels = [...this.gridData.tunnels];
    newGridData.traffic = [...this.gridData.traffic];

    if (this.editTool === 'store') {
      // Remove if exists, otherwise add
      const index = newGridData.stores.findIndex(s => s.x === point.x && s.y === point.y);
      if (index >= 0) {
        newGridData.stores.splice(index, 1);
      } else {
        // Remove from customers if there
        newGridData.customers = newGridData.customers.filter(c => !(c.x === point.x && c.y === point.y));
        newGridData.stores.push({ x: point.x, y: point.y });
      }
      this.gridData = newGridData;
      this.saveGridState();
    } else if (this.editTool === 'customer') {
      // Remove if exists, otherwise add
      const index = newGridData.customers.findIndex(c => c.x === point.x && c.y === point.y);
      if (index >= 0) {
        newGridData.customers.splice(index, 1);
      } else {
        // Remove from stores if there
        newGridData.stores = newGridData.stores.filter(s => !(s.x === point.x && s.y === point.y));
        newGridData.customers.push({ x: point.x, y: point.y });
      }
      this.gridData = newGridData;
      this.saveGridState();
    } else if (this.editTool === 'tunnel') {
      if (!this.tunnelStart) {
        this.tunnelStart = point;
      } else {
        // Create tunnel
        if (this.tunnelStart.x !== point.x || this.tunnelStart.y !== point.y) {
          // Check if tunnel already exists
          const exists = newGridData.tunnels.some(t => 
            (t.a.x === this.tunnelStart!.x && t.a.y === this.tunnelStart!.y && t.b.x === point.x && t.b.y === point.y) ||
            (t.b.x === this.tunnelStart!.x && t.b.y === this.tunnelStart!.y && t.a.x === point.x && t.a.y === point.y)
          );
          if (!exists) {
            newGridData.tunnels.push({ a: this.tunnelStart, b: point });
            this.gridData = newGridData;
            this.saveGridState();
          }
        }
        this.tunnelStart = null;
      }
    } else if (this.editTool === 'delete') {
      // Remove store, customer, or tunnel at this point
      newGridData.stores = newGridData.stores.filter(s => !(s.x === point.x && s.y === point.y));
      newGridData.customers = newGridData.customers.filter(c => !(c.x === point.x && c.y === point.y));
      newGridData.tunnels = newGridData.tunnels.filter(t => 
        !(t.a.x === point.x && t.a.y === point.y) && !(t.b.x === point.x && t.b.y === point.y)
      );
      this.gridData = newGridData;
      this.saveGridState();
    }
  }

  onGridEdgeClick(from: Point, to: Point): void {
    if (!this.editMode || !this.gridData) return;

    // Create a completely new object to trigger Angular change detection
    const newGridData: GridData = {
      m: this.gridData.m,
      n: this.gridData.n,
      stores: this.gridData.stores.map(s => ({ x: s.x, y: s.y })),
      customers: this.gridData.customers.map(c => ({ x: c.x, y: c.y })),
      tunnels: this.gridData.tunnels.map(t => ({ a: { x: t.a.x, y: t.a.y }, b: { x: t.b.x, y: t.b.y } })),
      traffic: []
    };

    if (this.editTool === 'traffic') {
      // Set traffic cost - filter out existing edge and add new one
      this.gridData.traffic.forEach(t => {
        const isSameEdge = (t.from.x === from.x && t.from.y === from.y && t.to.x === to.x && t.to.y === to.y) ||
                          (t.from.x === to.x && t.from.y === to.y && t.to.x === from.x && t.to.y === from.y);
        if (!isSameEdge) {
          newGridData.traffic.push({ from: { x: t.from.x, y: t.from.y }, to: { x: t.to.x, y: t.to.y }, cost: t.cost });
        }
      });
      if (this.trafficCost > 0) {
        newGridData.traffic.push({ from: { x: from.x, y: from.y }, to: { x: to.x, y: to.y }, cost: this.trafficCost });
      }
      this.gridData = newGridData;
      this.saveGridState();
    } else if (this.editTool === 'block') {
      // Block route (set cost to 0) - filter out existing edge and add blocked one
      this.gridData.traffic.forEach(t => {
        const isSameEdge = (t.from.x === from.x && t.from.y === from.y && t.to.x === to.x && t.to.y === to.y) ||
                          (t.from.x === to.x && t.from.y === to.y && t.to.x === from.x && t.to.y === from.y);
        if (!isSameEdge) {
          newGridData.traffic.push({ from: { x: t.from.x, y: t.from.y }, to: { x: t.to.x, y: t.to.y }, cost: t.cost });
        }
      });
      newGridData.traffic.push({ from: { x: from.x, y: from.y }, to: { x: to.x, y: to.y }, cost: 0 });
      this.gridData = newGridData;
      this.saveGridState();
    } else if (this.editTool === 'delete') {
      // Remove traffic edge
      this.gridData.traffic.forEach(t => {
        const isSameEdge = (t.from.x === from.x && t.from.y === from.y && t.to.x === to.x && t.to.y === to.y) ||
                          (t.from.x === to.x && t.from.y === to.y && t.to.x === from.x && t.to.y === from.y);
        if (!isSameEdge) {
          newGridData.traffic.push({ from: { x: t.from.x, y: t.from.y }, to: { x: t.to.x, y: t.to.y }, cost: t.cost });
        }
      });
      this.gridData = newGridData;
      this.saveGridState();
    }
  }

  saveGridState(): void {
    // Update original grid data when editing
    if (this.gridData) {
      this.originalGridData = JSON.parse(JSON.stringify(this.gridData));
    }
  }

  loadTestGrid(gridNum: number): void {
    this.apiService.getTestGrid(gridNum).subscribe({
      next: (data) => {
        this.gridData = data.gridData;
        this.originalGridData = JSON.parse(JSON.stringify(data.gridData));
        this.clearSearch();
      },
      error: (error) => {
        console.error('Error loading test grid:', error);
        alert('Failed to load test grid');
      }
    });
  }

  runSearch(): void {
    if (!this.gridData) {
      alert('Please generate or load a grid first');
      return;
    }

    if (this.storeIndex >= this.gridData.stores.length || this.customerIndex >= this.gridData.customers.length) {
      alert('Invalid store or customer index');
      return;
    }

    const startTime = performance.now();
    this.apiService.search(this.selectedStrategy, this.storeIndex, this.customerIndex, this.gridData)
      .subscribe({
        next: (result) => {
          const endTime = performance.now();
          this.searchResult = {
            ...result,
            executionTime: result.executionTime || Math.round(endTime - startTime)
          };
          this.multiSearchResult = null;
          this.convertPathToPoints(result.path || []);
          this.exploredPositions = result.exploredPositions || [];
        },
        error: (error) => {
          console.error('Error running search:', error);
          alert('Search failed: ' + (error.error?.error || error.message));
        }
      });
  }

  runMultiTruckSearch(): void {
    if (!this.gridData) {
      alert('Please generate or load a grid first');
      return;
    }

    if (this.gridData.stores.length === 0 || this.gridData.customers.length === 0) {
      alert('Grid must have at least one store and one customer');
      return;
    }

    const startTime = performance.now();
    this.apiService.multiSearch(this.selectedStrategy, this.gridData)
      .subscribe({
        next: (result) => {
          const endTime = performance.now();
          this.multiTruckExecutionTime = Math.round(endTime - startTime);
          this.multiSearchResult = result;
          this.searchResult = null;
          this.truckPaths = result.truckPaths || [];
          this.searchPath = [];
          this.exploredPositions = [];

          // Format output
          this.formatMultiTruckOutput(result);

          // Start animation
          if (result.success && result.truckPaths.length > 0) {
            this.startMultiTruckAnimation();
          }
        },
        error: (error) => {
          console.error('Error running multi-truck search:', error);
          alert('Multi-truck search failed: ' + (error.error?.error || error.message));
        }
      });
  }

  formatMultiTruckOutput(result: MultiSearchResult): void {
    let output = `Multi-Truck Search Results\n`;
    output += `========================\n\n`;
    output += `Success: ${result.success}\n`;
    output += `Total Cost: ${result.totalCost}\n`;
    output += `Nodes Expanded: ${result.nodesExpanded}\n`;
    output += `Number of Trucks: ${result.numTrucks}\n`;
    
    if (result.selectedStrategy) {
      output += `Selected Strategy: ${result.selectedStrategy}\n`;
    }
    if (result.selectedStrategies) {
      output += `Selected Strategies per Truck:\n`;
      Object.entries(result.selectedStrategies).forEach(([truck, strategy]) => {
        output += `  Truck ${truck}: ${strategy}\n`;
      });
    }
    
    output += `\nTruck Paths:\n`;
    result.truckPaths.forEach((path, index) => {
      output += `\nTruck ${index} (Store ${path.homeIndex}):\n`;
      output += `  Customers: ${path.customerIndices.join(', ')}\n`;
      output += `  Path Length: ${path.path.length}\n`;
      output += `  Cost: ${path.cost}\n`;
      output += `  Nodes Expanded: ${path.nodesExpanded}\n`;
      output += `  Full Path:\n`;
      
      // Display full path with line breaks for readability
      const pathDisplay = path.path.map((pos, idx) => {
        if (idx > 0 && idx % 10 === 0) {
          return `\n    ${pos}`;
        }
        return pos;
      }).join(' -> ');
      
      output += `    ${pathDisplay}\n`;
    });

    this.multiTruckOutput = output;
  }

  startMultiTruckAnimation(): void {
    this.stopAnimation();
    this.isAnimating = true;
    this.animationStep = 0;

    // Find max path length
    const maxPathLength = Math.max(...this.truckPaths.map(tp => tp.path?.length || 0), 0);

    if (maxPathLength === 0) {
      this.isAnimating = false;
      return;
    }

    let currentStep = 0;
    const animate = () => {
      if (currentStep >= maxPathLength) {
        this.stopAnimation();
        return;
      }

      // Update animation step for all trucks
      this.truckPaths.forEach((truckPath, truckIndex) => {
        if (truckPath.path && currentStep < truckPath.path.length) {
          // Position will be updated in the grid component based on animationStep
        }
      });

      this.animationStep = currentStep;
      currentStep++;
      
      // Schedule next frame with current speed
      if (this.isAnimating && currentStep < maxPathLength) {
        this.animationInterval = setTimeout(animate, this.animationSpeed);
      }
    };

    // Start animation
    this.animationInterval = setTimeout(animate, this.animationSpeed);
  }

  stopAnimation(): void {
    if (this.animationInterval) {
      clearTimeout(this.animationInterval);
      this.animationInterval = null;
    }
    this.isAnimating = false;
  }

  clearSearch(): void {
    this.stopAnimation();
    this.searchResult = null;
    this.multiSearchResult = null;
    this.searchPath = [];
    this.exploredPositions = [];
    this.truckPaths = [];
    this.animationStep = 0;
    this.multiTruckOutput = '';
    
    // Restore original grid
    if (this.originalGridData) {
      this.gridData = JSON.parse(JSON.stringify(this.originalGridData));
    }
  }

  convertPathToPoints(path: string[]): void {
    if (!path || path.length === 0) {
      this.searchPath = [];
      return;
    }

    // If path is already Point objects, use as is
    if (path.length > 0 && typeof path[0] === 'object' && path[0] !== null && 'x' in path[0] && 'y' in path[0]) {
      this.searchPath = path as unknown as Point[];
      return;
    }

    // Convert action-based path to points
    if (!this.gridData || this.gridData.stores.length === 0) {
      this.searchPath = [];
      return;
    }

    const startPoint = this.gridData.stores[this.storeIndex];
    const points: Point[] = [{ x: startPoint.x, y: startPoint.y }];
    let currentX = startPoint.x;
    let currentY = startPoint.y;

    for (const action of path) {
      const actionLower = action.toLowerCase().trim();

      if (actionLower === 'up') {
        currentY += 1;
      } else if (actionLower === 'down') {
        currentY -= 1;
      } else if (actionLower === 'left') {
        currentX -= 1;
      } else if (actionLower === 'right') {
        currentX += 1;
      } else if (actionLower === 'tunnel') {
        // Find tunnel exit point
        const currentPos = { x: currentX, y: currentY };
        let tunnelFound = false;

        for (const tunnel of this.gridData.tunnels) {
          if (tunnel.a.x === currentPos.x && tunnel.a.y === currentPos.y) {
            currentX = tunnel.b.x;
            currentY = tunnel.b.y;
            tunnelFound = true;
            break;
          } else if (tunnel.b.x === currentPos.x && tunnel.b.y === currentPos.y) {
            currentX = tunnel.a.x;
            currentY = tunnel.a.y;
            tunnelFound = true;
            break;
          }
        }
      }

      points.push({ x: currentX, y: currentY });
    }

    this.searchPath = points;
  }
}

