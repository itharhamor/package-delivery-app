export interface Point {
  x: number;
  y: number;
}

export interface Tunnel {
  a: Point;
  b: Point;
}

export interface Traffic {
  from: Point;
  to: Point;
  cost: number;
}

export interface GridData {
  m: number;
  n: number;
  stores: Point[];
  customers: Point[];
  tunnels: Tunnel[];
  traffic: Traffic[];
}

export interface SearchResult {
  path: string[] | null;
  cost: number;
  nodesExpanded: number;
  executionTime: number;
  exploredPositions: Point[];
  treeData: any[];
}

export interface TruckPath {
  homeIndex: number;
  customerIndices: number[];
  path: string[];
  cost: number;
  nodesExpanded: number;
}

export interface MultiSearchResult {
  success: boolean;
  truckPaths: TruckPath[];
  totalCost: number;
  cost: number;
  nodesExpanded: number;
  numTrucks: number;
  selectedStrategy?: string;
  selectedStrategies?: { [key: string]: string };
  message?: string;
}

