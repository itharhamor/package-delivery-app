import { Component, Input, OnInit, OnChanges, SimpleChanges, ElementRef, ViewChild, AfterViewInit, Output, EventEmitter } from '@angular/core';
import { GridData, Point, TruckPath } from '../../models/grid.model';

interface CellState {
  x: number;
  y: number;
  type: 'empty' | 'store' | 'customer' | 'tunnel' | 'explored' | 'path' | 'truck';
  storeIndex?: number;
  customerIndex?: number;
  truckIndex?: number;
  tunnelId?: number;
  isPath?: boolean;
  isExplored?: boolean;
}

@Component({
  selector: 'app-grid-visualization',
  standalone: true,
  templateUrl: './grid-visualization.component.html',
  styleUrls: ['./grid-visualization.component.scss']
})
export class GridVisualizationComponent implements OnInit, OnChanges, AfterViewInit {
  @ViewChild('canvas', { static: false }) canvasRef!: ElementRef<HTMLCanvasElement>;
  @Input() gridData: GridData | null = null;
  @Input() searchPath: Point[] = [];
  @Input() exploredPositions: Point[] = [];
  @Input() truckPaths: TruckPath[] = [];
  @Input() isAnimating: boolean = false;
  @Input() animationStep: number = 0;
  @Input() showTraffic: boolean = false;
  @Input() editMode: boolean = false;
  @Input() editTool: 'store' | 'customer' | 'traffic' | 'block' | 'tunnel' | 'delete' = 'store';
  @Input() tunnelStart: Point | null = null;
  @Output() cellClick = new EventEmitter<Point>();
  @Output() edgeClick = new EventEmitter<{ from: Point; to: Point }>();

  private canvas!: HTMLCanvasElement;
  private ctx!: CanvasRenderingContext2D;
  private cellSize: number = 60;
  private padding: number = 30;
  private gridCells: CellState[][] = [];
  private truckPositions: Map<number, Point> = new Map();
  private truckAnimationFrames: Map<number, number> = new Map();

  ngOnInit(): void {
    this.initializeGrid();
  }

  ngAfterViewInit(): void {
    if (this.canvasRef) {
      this.canvas = this.canvasRef.nativeElement;
      const context = this.canvas.getContext('2d');
      if (context) {
        this.ctx = context;
        this.resizeCanvas();
        this.drawGrid();
        this.setupClickHandlers();
      }
    }
  }

  private hoveredCell: Point | null = null;
  private hoveredEdge: { from: Point; to: Point } | null = null;

  private setupClickHandlers(): void {
    if (!this.canvas) return;
    
    this.canvas.addEventListener('click', (event) => {
      if (!this.editMode || !this.gridData) return;
      
      const rect = this.canvas.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      
      // For traffic/block tools, prioritize edge detection
      if (this.editTool === 'traffic' || this.editTool === 'block') {
        const edgeResult = this.getEdgeFromClick(x, y);
        if (edgeResult) {
          this.edgeClick.emit(edgeResult);
          // Force immediate redraw after a short delay to allow data update
          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              this.drawGrid();
            });
          });
          return;
        }
        // If no edge found, try cell (for other tools)
        const cellResult = this.getCellFromClick(x, y);
        if (cellResult) {
          this.cellClick.emit(cellResult);
          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              this.drawGrid();
            });
          });
        }
      } else {
        // For other tools, prioritize cell detection
        const cellResult = this.getCellFromClick(x, y);
        if (cellResult) {
          this.cellClick.emit(cellResult);
          // Force immediate redraw
          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              this.drawGrid();
            });
          });
          return;
        }
        
        const edgeResult = this.getEdgeFromClick(x, y);
        if (edgeResult) {
          this.edgeClick.emit(edgeResult);
          // Force immediate redraw
          requestAnimationFrame(() => {
            requestAnimationFrame(() => {
              this.drawGrid();
            });
          });
        }
      }
    });
    
    // Add hover effect
    this.canvas.addEventListener('mousemove', (event) => {
      if (!this.editMode || !this.gridData) {
        this.hoveredCell = null;
        this.hoveredEdge = null;
        return;
      }
      
      const rect = this.canvas.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      
      const cellResult = this.getCellFromClick(x, y);
      if (cellResult) {
        this.hoveredCell = cellResult;
        this.hoveredEdge = null;
        this.drawGrid();
      } else {
        const edgeResult = this.getEdgeFromClick(x, y);
        if (edgeResult) {
          this.hoveredEdge = edgeResult;
          this.hoveredCell = null;
          this.drawGrid();
        } else {
          if (this.hoveredCell || this.hoveredEdge) {
            this.hoveredCell = null;
            this.hoveredEdge = null;
            this.drawGrid();
          }
        }
      }
    });
    
    this.canvas.addEventListener('mouseleave', () => {
      this.hoveredCell = null;
      this.hoveredEdge = null;
      if (this.editMode) {
        this.drawGrid();
      }
    });
    
    // Change cursor in edit mode
    this.canvas.style.cursor = this.editMode ? 'crosshair' : 'default';
  }

  private getCellFromClick(x: number, y: number): Point | null {
    if (!this.gridData) return null;
    
    const cellX = Math.floor((x - this.padding) / this.cellSize);
    const cellY = this.gridData.n - 1 - Math.floor((y - this.padding) / this.cellSize);
    
    if (cellX >= 0 && cellX < this.gridData.m && cellY >= 0 && cellY < this.gridData.n) {
      return { x: cellX, y: cellY };
    }
    return null;
  }

  private getEdgeFromClick(x: number, y: number): { from: Point; to: Point } | null {
    if (!this.gridData) return null;
    
    // Check if click is on an edge between cells
    const cellX = Math.floor((x - this.padding) / this.cellSize);
    const cellY = this.gridData.n - 1 - Math.floor((y - this.padding) / this.cellSize);
    
    // Calculate position within cell
    const cellLocalX = (x - this.padding) % this.cellSize;
    const cellLocalY = (y - this.padding) % this.cellSize;
    
    // Increase threshold for easier edge clicking
    const edgeThreshold = 15; // pixels from edge
    
    // Check right edge
    if (cellLocalX > this.cellSize - edgeThreshold && cellX < this.gridData.m - 1) {
      return { from: { x: cellX, y: cellY }, to: { x: cellX + 1, y: cellY } };
    }
    // Check left edge
    if (cellLocalX < edgeThreshold && cellX > 0) {
      return { from: { x: cellX - 1, y: cellY }, to: { x: cellX, y: cellY } };
    }
    // Check top edge (in canvas coordinates, top is higher y)
    if (cellLocalY < edgeThreshold && cellY < this.gridData.n - 1) {
      return { from: { x: cellX, y: cellY }, to: { x: cellX, y: cellY + 1 } };
    }
    // Check bottom edge
    if (cellLocalY > this.cellSize - edgeThreshold && cellY > 0) {
      return { from: { x: cellX, y: cellY - 1 }, to: { x: cellX, y: cellY } };
    }
    
    // Also check if click is directly on the border line (for traffic visualization)
    // Check vertical borders (between horizontal cells)
    const borderX = (cellX + 1) * this.cellSize + this.padding;
    if (Math.abs(x - borderX) < 5 && cellX < this.gridData.m - 1) {
      return { from: { x: cellX, y: cellY }, to: { x: cellX + 1, y: cellY } };
    }
    
    // Check horizontal borders (between vertical cells)
    const borderY = (this.gridData.n - cellY) * this.cellSize + this.padding;
    if (Math.abs(y - borderY) < 5 && cellY < this.gridData.n - 1) {
      return { from: { x: cellX, y: cellY }, to: { x: cellX, y: cellY + 1 } };
    }
    
    return null;
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['gridData'] && this.gridData) {
      this.initializeGrid();
      if (this.ctx) {
        this.drawGrid();
      }
    }
    if (changes['searchPath'] || changes['exploredPositions']) {
      if (this.ctx) {
        this.drawGrid();
      }
    }
    if (changes['truckPaths'] || changes['animationStep'] || changes['isAnimating'] || changes['showTraffic'] || 
        changes['editMode'] || changes['editTool'] || changes['tunnelStart'] || changes['gridData']) {
      if (this.ctx) {
        if (changes['gridData']) {
          this.initializeGrid();
        }
        this.updateTruckPositions();
        this.drawGrid();
      }
      if (changes['editMode'] && this.canvas) {
        this.canvas.style.cursor = this.editMode ? 'crosshair' : 'default';
      }
    }
  }

  private initializeGrid(): void {
    if (!this.gridData) return;

    this.gridCells = [];
    for (let y = 0; y < this.gridData.n; y++) {
      this.gridCells[y] = [];
      for (let x = 0; x < this.gridData.m; x++) {
        this.gridCells[y][x] = {
          x,
          y,
          type: 'empty'
        };
      }
    }

    // Mark stores
    this.gridData.stores.forEach((store, index) => {
      if (store && store.y < this.gridData!.n && store.x < this.gridData!.m) {
        this.gridCells[store.y][store.x] = {
          ...this.gridCells[store.y][store.x],
          type: 'store',
          storeIndex: index
        };
      }
    });

    // Mark customers
    this.gridData.customers.forEach((customer, index) => {
      if (customer && customer.y < this.gridData!.n && customer.x < this.gridData!.m) {
        this.gridCells[customer.y][customer.x] = {
          ...this.gridCells[customer.y][customer.x],
          type: 'customer',
          customerIndex: index
        };
      }
    });

    // Mark tunnels
    this.gridData.tunnels.forEach((tunnel, index) => {
      if (tunnel && tunnel.a && tunnel.a.y < this.gridData!.n && tunnel.a.x < this.gridData!.m) {
        this.gridCells[tunnel.a.y][tunnel.a.x] = {
          ...this.gridCells[tunnel.a.y][tunnel.a.x],
          type: 'tunnel',
          tunnelId: index
        };
      }
      if (tunnel && tunnel.b && tunnel.b.y < this.gridData!.n && tunnel.b.x < this.gridData!.m) {
        this.gridCells[tunnel.b.y][tunnel.b.x] = {
          ...this.gridCells[tunnel.b.y][tunnel.b.x],
          type: 'tunnel',
          tunnelId: index
        };
      }
    });
  }

  private resizeCanvas(): void {
    if (!this.gridData || !this.canvas) return;

    const width = this.gridData.m * this.cellSize + this.padding * 2;
    const height = this.gridData.n * this.cellSize + this.padding * 2;
    
    this.canvas.width = width;
    this.canvas.height = height;
    this.canvas.style.width = width + 'px';
    this.canvas.style.height = height + 'px';
  }

  private updateTruckPositions(): void {
    if (!this.truckPaths || this.truckPaths.length === 0) {
      this.truckPositions.clear();
      return;
    }

    if (this.isAnimating) {
      // Use animation step to determine current position
      this.truckPaths.forEach((truckPath, truckIndex) => {
        if (truckPath.path && truckPath.path.length > 0) {
          const maxStep = Math.min(this.animationStep, truckPath.path.length - 1);
          const positionStr = truckPath.path[maxStep];
          const [x, y] = positionStr.split(',').map(Number);
          this.truckPositions.set(truckIndex, { x, y });
        }
      });
    } else {
      // Show trucks at their final positions
      this.truckPaths.forEach((truckPath, truckIndex) => {
        if (truckPath.path && truckPath.path.length > 0) {
          const positionStr = truckPath.path[truckPath.path.length - 1];
          const [x, y] = positionStr.split(',').map(Number);
          this.truckPositions.set(truckIndex, { x, y });
        }
      });
    }
  }

  public setTruckAnimationFrame(truckIndex: number, frame: number): void {
    this.truckAnimationFrames.set(truckIndex, frame);
    this.updateTruckPositions();
    this.drawGrid();
  }

  public resetAnimation(): void {
    this.truckPositions.clear();
    this.truckAnimationFrames.clear();
    this.drawGrid();
  }

  private drawGrid(): void {
    if (!this.ctx || !this.gridData || !this.canvas) return;

    this.resizeCanvas();
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    // Draw grid cells
    for (let y = 0; y < this.gridData.n; y++) {
      for (let x = 0; x < this.gridData.m; x++) {
        this.drawCell(x, y, this.gridCells[y][x]);
      }
    }

    // Draw traffic edges (before paths so they're in background)
    // Always show traffic in edit mode, or when showTraffic is enabled
    if ((this.showTraffic || this.editMode) && this.gridData) {
      this.drawTrafficEdges();
    }

    // Draw explored positions
    if (this.exploredPositions && this.gridData) {
      this.exploredPositions.forEach(pos => {
        if (pos && pos.y < this.gridData!.n && pos.x < this.gridData!.m) {
          this.drawExploredCell(pos.x, pos.y);
        }
      });
    }

    // Draw path
    if (this.searchPath && this.searchPath.length > 0) {
      this.drawPath(this.searchPath);
    }

    // Draw truck paths
    if (this.truckPaths && this.truckPaths.length > 0) {
      this.truckPaths.forEach((truckPath, index) => {
        if (truckPath.path) {
          this.drawTruckPath(truckPath.path, index);
        }
      });
    }

    // Draw trucks
    this.truckPositions.forEach((pos, truckIndex) => {
      this.drawTruck(pos.x, pos.y, truckIndex);
    });

    // Draw edit mode indicators (after everything else so they're on top)
    if (this.editMode) {
      this.drawEditModeIndicators();
    }
  }

  private drawEditModeIndicators(): void {
    if (!this.gridData) return;
    
    const ctx = this.ctx;
    
    // Draw hover effect on cell
    if (this.hoveredCell && (this.editTool === 'store' || this.editTool === 'customer' || this.editTool === 'tunnel' || this.editTool === 'delete')) {
      const px = this.hoveredCell.x * this.cellSize + this.padding;
      const py = (this.gridData.n - 1 - this.hoveredCell.y) * this.cellSize + this.padding;
      
      ctx.fillStyle = 'rgba(137, 138, 196, 0.3)';
      ctx.fillRect(px + 3, py + 3, this.cellSize - 6, this.cellSize - 6);
      
      ctx.strokeStyle = '#898AC4';
      ctx.lineWidth = 3;
      ctx.strokeRect(px + 3, py + 3, this.cellSize - 6, this.cellSize - 6);
    }
    
    // Draw hover effect on edge
    if (this.hoveredEdge && (this.editTool === 'traffic' || this.editTool === 'block' || this.editTool === 'delete')) {
      const fromX = this.hoveredEdge.from.x * this.cellSize + this.padding + this.cellSize / 2;
      const fromY = (this.gridData.n - 1 - this.hoveredEdge.from.y) * this.cellSize + this.padding + this.cellSize / 2;
      const toX = this.hoveredEdge.to.x * this.cellSize + this.padding + this.cellSize / 2;
      const toY = (this.gridData.n - 1 - this.hoveredEdge.to.y) * this.cellSize + this.padding + this.cellSize / 2;
      
      ctx.strokeStyle = '#898AC4';
      ctx.lineWidth = 4;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(fromX, fromY);
      ctx.lineTo(toX, toY);
      ctx.stroke();
    }
    
    // Draw tunnel start indicator
    if (this.tunnelStart) {
      this.drawTunnelStartIndicator(this.tunnelStart);
    }
  }

  private drawTunnelStartIndicator(point: Point): void {
    if (!this.gridData) return;
    
    const ctx = this.ctx;
    const px = point.x * this.cellSize + this.padding;
    const py = (this.gridData.n - 1 - point.y) * this.cellSize + this.padding;
    
    // Draw pulsing circle with fill
    ctx.fillStyle = 'rgba(137, 138, 196, 0.3)';
    ctx.beginPath();
    ctx.arc(px + this.cellSize / 2, py + this.cellSize / 2, this.cellSize / 2 - 5, 0, 2 * Math.PI);
    ctx.fill();
    
    ctx.strokeStyle = '#898AC4';
    ctx.lineWidth = 3;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    ctx.arc(px + this.cellSize / 2, py + this.cellSize / 2, this.cellSize / 2 - 5, 0, 2 * Math.PI);
    ctx.stroke();
    ctx.setLineDash([]);
    
    // Draw "T" indicator
    ctx.fillStyle = '#898AC4';
    ctx.font = 'bold 24px Roboto';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('T', px + this.cellSize / 2, py + this.cellSize / 2);
  }

  private drawCell(x: number, y: number, cell: CellState): void {
    const ctx = this.ctx;
    const px = x * this.cellSize + this.padding;
    const py = (this.gridData!.n - 1 - y) * this.cellSize + this.padding;

    // Cell background
    ctx.fillStyle = this.getCellColor(cell);
    ctx.fillRect(px, py, this.cellSize, this.cellSize);

    // Cell border
    ctx.strokeStyle = 'var(--border)';
    ctx.lineWidth = 1;
    ctx.strokeRect(px, py, this.cellSize, this.cellSize);

    // Draw cell content
    if (cell.type === 'store') {
      this.drawStore(px, py, cell.storeIndex || 0);
    } else if (cell.type === 'customer') {
      this.drawCustomer(px, py, cell.customerIndex || 0);
    } else if (cell.type === 'tunnel') {
      this.drawTunnel(px, py);
    }
  }

  private getCellColor(cell: CellState): string {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    
    if (cell.type === 'store') {
      return isDark ? '#898AC4' : '#A2AADB';
    } else if (cell.type === 'customer') {
      return isDark ? '#C0C9EE' : '#FFF2E0';
    } else if (cell.type === 'tunnel') {
      return isDark ? '#7a7bb5' : '#898AC4';
    }
    return isDark ? '#2d2d4a' : '#ffffff';
  }

  private drawStore(x: number, y: number, index: number): void {
    const ctx = this.ctx;
    ctx.fillStyle = '#FFF2E0';
    ctx.font = 'bold 18px Roboto';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`S${index}`, x + this.cellSize / 2, y + this.cellSize / 2);
  }

  private drawCustomer(x: number, y: number, index: number): void {
    const ctx = this.ctx;
    ctx.fillStyle = '#898AC4';
    ctx.font = 'bold 18px Roboto';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`C${index}`, x + this.cellSize / 2, y + this.cellSize / 2);
  }

  private drawTunnel(x: number, y: number): void {
    const ctx = this.ctx;
    ctx.fillStyle = '#FFF2E0';
    ctx.font = 'bold 20px Roboto';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('T', x + this.cellSize / 2, y + this.cellSize / 2);
  }

  private drawExploredCell(x: number, y: number): void {
    const ctx = this.ctx;
    const px = x * this.cellSize + this.padding;
    const py = (this.gridData!.n - 1 - y) * this.cellSize + this.padding;
    
    ctx.fillStyle = 'rgba(162, 170, 219, 0.4)';
    ctx.fillRect(px, py, this.cellSize, this.cellSize);
  }

  private drawPath(path: Point[]): void {
    if (path.length < 2) return;

    const ctx = this.ctx;
    ctx.strokeStyle = '#898AC4';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    ctx.beginPath();
    const start = path[0];
    const startX = start.x * this.cellSize + this.padding + this.cellSize / 2;
    const startY = (this.gridData!.n - 1 - start.y) * this.cellSize + this.padding + this.cellSize / 2;
    ctx.moveTo(startX, startY);

    for (let i = 1; i < path.length; i++) {
      const point = path[i];
      const x = point.x * this.cellSize + this.padding + this.cellSize / 2;
      const y = (this.gridData!.n - 1 - point.y) * this.cellSize + this.padding + this.cellSize / 2;
      ctx.lineTo(x, y);
    }

    ctx.stroke();
  }

  private drawTruckPath(path: string[], truckIndex: number): void {
    if (path.length < 2) return;

    const colors = ['#898AC4', '#A2AADB', '#C0C9EE', '#7a7bb5', '#9a9bc6', '#b8b9d8'];
    const color = colors[truckIndex % colors.length];
    const ctx = this.ctx;
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.setLineDash([5, 5]);
    ctx.globalAlpha = 0.6;

    // Determine how much of the path to draw based on animation
    let pathLength = path.length;
    if (this.isAnimating) {
      // Only draw path up to current animation step
      pathLength = Math.min(this.animationStep + 1, path.length);
    }

    ctx.beginPath();
    const startStr = path[0];
    const [startX, startY] = startStr.split(',').map(Number);
    const px = startX * this.cellSize + this.padding + this.cellSize / 2;
    const py = (this.gridData!.n - 1 - startY) * this.cellSize + this.padding + this.cellSize / 2;
    ctx.moveTo(px, py);

    for (let i = 1; i < pathLength; i++) {
      const positionStr = path[i];
      const [x, y] = positionStr.split(',').map(Number);
      const cellX = x * this.cellSize + this.padding + this.cellSize / 2;
      const cellY = (this.gridData!.n - 1 - y) * this.cellSize + this.padding + this.cellSize / 2;
      ctx.lineTo(cellX, cellY);
    }

    ctx.stroke();
    ctx.setLineDash([]);
    ctx.globalAlpha = 1.0;
  }

  private drawTruck(x: number, y: number, truckIndex: number): void {
    const ctx = this.ctx;
    const px = x * this.cellSize + this.padding;
    const py = (this.gridData!.n - 1 - y) * this.cellSize + this.padding;

    const colors = ['#898AC4', '#A2AADB', '#C0C9EE', '#7a7bb5', '#9a9bc6', '#b8b9d8'];
    const color = colors[truckIndex % colors.length];

    // Draw truck circle
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(px + this.cellSize / 2, py + this.cellSize / 2, this.cellSize / 3, 0, 2 * Math.PI);
    ctx.fill();

    // Draw truck number
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 16px Roboto';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`T${truckIndex}`, px + this.cellSize / 2, py + this.cellSize / 2);
  }

  private drawTrafficEdges(): void {
    if (!this.gridData || !this.ctx) return;

    const ctx = this.ctx;
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';

    // Create a map to track all edges (including blocked ones)
    const edgeMap = new Map<string, { cost: number; from: Point; to: Point }>();

    // First, collect all traffic edges
    if (this.gridData.traffic) {
      this.gridData.traffic.forEach(traffic => {
        if (!traffic.from || !traffic.to) return;

        const fromX = traffic.from.x;
        const fromY = traffic.from.y;
        const toX = traffic.to.x;
        const toY = traffic.to.y;

        // Only process edges between adjacent cells (horizontal or vertical)
        const isHorizontal = fromY === toY && Math.abs(fromX - toX) === 1;
        const isVertical = fromX === toX && Math.abs(fromY - toY) === 1;

        if (!isHorizontal && !isVertical) return;

        // Create unique key for edge (normalize direction)
        const edgeKey = fromX < toX || fromY < toY 
          ? `${fromX},${fromY}-${toX},${toY}` 
          : `${toX},${toY}-${fromX},${fromY}`;

        // Store the edge with its cost (0 means blocked)
        edgeMap.set(edgeKey, {
          cost: traffic.cost || 0,
          from: traffic.from,
          to: traffic.to
        });
      });
    }

    // Show all possible edges in the grid
    // Missing edges are treated as valid (cost 1) by the backend, matching get_traffic() behavior
    // Only edges with cost 0 are actually blocked
    for (let y = 0; y < this.gridData.n; y++) {
      for (let x = 0; x < this.gridData.m; x++) {
        // Check right edge
        if (x < this.gridData.m - 1) {
          const edgeKey = `${x},${y}-${x + 1},${y}`;
          if (!edgeMap.has(edgeKey)) {
            // Missing edge = valid with cost 1 (backend default)
            edgeMap.set(edgeKey, {
              cost: 1, // Valid by default if not in traffic data
              from: { x, y },
              to: { x: x + 1, y }
            });
          }
        }
        // Check top edge
        if (y < this.gridData.n - 1) {
          const edgeKey = `${x},${y}-${x},${y + 1}`;
          if (!edgeMap.has(edgeKey)) {
            // Missing edge = valid with cost 1 (backend default)
            edgeMap.set(edgeKey, {
              cost: 1, // Valid by default if not in traffic data
              from: { x, y },
              to: { x, y: y + 1 }
            });
          }
        }
      }
    }

    // Draw all edges
    edgeMap.forEach((edge, edgeKey) => {
      const fromX = edge.from.x;
      const fromY = edge.from.y;
      const toX = edge.to.x;
      const toY = edge.to.y;

      // Calculate edge positions - draw on the border between cells
      let fromPx: number, fromPy: number, toPx: number, toPy: number;
      
      const isHorizontal = fromY === toY;
      
      if (isHorizontal) {
        // Horizontal edge - draw on the vertical border
        const borderX = (Math.max(fromX, toX) * this.cellSize + this.padding);
        fromPx = borderX;
        toPx = borderX;
        fromPy = (this.gridData!.n - 1 - fromY) * this.cellSize + this.padding + this.cellSize * 0.2;
        toPy = (this.gridData!.n - 1 - fromY) * this.cellSize + this.padding + this.cellSize * 0.8;
      } else {
        // Vertical edge - draw on the horizontal border
        const borderY = (this.gridData!.n - 1 - Math.min(fromY, toY)) * this.cellSize + this.padding;
        fromPy = borderY;
        toPy = borderY;
        fromPx = fromX * this.cellSize + this.padding + this.cellSize * 0.2;
        toPx = fromX * this.cellSize + this.padding + this.cellSize * 0.8;
      }

      // Determine color and style based on traffic cost
      let color: string;
      let lineWidth: number;
      let isBlocked = edge.cost <= 0;

      if (isBlocked) {
        // Blocked route - red with X mark
        color = '#f44336';
        lineWidth = 3;
      } else if (edge.cost === 1) {
        // Low traffic - green
        color = '#4caf50';
        lineWidth = 2.5;
      } else if (edge.cost === 2) {
        // Medium traffic - orange
        color = '#ff9800';
        lineWidth = 3;
      } else {
        // High traffic - red
        color = '#f44336';
        lineWidth = 3.5;
      }

      // Draw edge line
      ctx.strokeStyle = color;
      ctx.lineWidth = lineWidth;
      ctx.lineCap = 'round';
      
      if (isBlocked) {
        // Draw X mark for blocked routes
        ctx.setLineDash([]);
        ctx.beginPath();
        ctx.moveTo(fromPx, fromPy);
        ctx.lineTo(toPx, toPy);
        ctx.stroke();
        
        // Draw perpendicular line to make X
        const midX = (fromPx + toPx) / 2;
        const midY = (fromPy + toPy) / 2;
        const offset = 8;
        
        ctx.beginPath();
        if (isHorizontal) {
          ctx.moveTo(midX - offset, midY - offset);
          ctx.lineTo(midX + offset, midY + offset);
        } else {
          ctx.moveTo(midX - offset, midY - offset);
          ctx.lineTo(midX + offset, midY + offset);
        }
        ctx.stroke();
      } else {
        // Draw normal traffic line
        ctx.setLineDash([]);
        ctx.beginPath();
        ctx.moveTo(fromPx, fromPy);
        ctx.lineTo(toPx, toPy);
        ctx.stroke();

        // Draw traffic cost indicator circle
        const midX = (fromPx + toPx) / 2;
        const midY = (fromPy + toPy) / 2;
        
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(midX, midY, edge.cost * 2.5, 0, 2 * Math.PI);
        ctx.fill();
        
        // Draw cost number
        ctx.fillStyle = '#ffffff';
        ctx.font = 'bold 10px Roboto';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(edge.cost.toString(), midX, midY);
      }
    });
  }
}

