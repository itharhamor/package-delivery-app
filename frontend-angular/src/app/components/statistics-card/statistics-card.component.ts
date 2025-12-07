import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { SearchResult, MultiSearchResult } from '../../models/grid.model';

@Component({
  selector: 'app-statistics-card',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './statistics-card.component.html',
  styleUrls: ['./statistics-card.component.scss']
})
export class StatisticsCardComponent {
  @Input() searchResult: SearchResult | null = null;
  @Input() multiSearchResult: MultiSearchResult | null = null;
  @Input() isMultiTruck: boolean = false;
  @Input() multiTruckExecutionTime: number = 0;

  get executionTime(): number {
    if (this.isMultiTruck && this.multiSearchResult) {
      return this.multiTruckExecutionTime || 0;
    }
    return this.searchResult?.executionTime || 0;
  }

  get nodesExpanded(): number {
    if (this.isMultiTruck && this.multiSearchResult) {
      return this.multiSearchResult.nodesExpanded || 0;
    }
    return this.searchResult?.nodesExpanded || 0;
  }

  get totalCost(): number {
    if (this.isMultiTruck && this.multiSearchResult) {
      return this.multiSearchResult.totalCost || 0;
    }
    return this.searchResult?.cost || 0;
  }

  get pathLength(): number {
    if (this.isMultiTruck && this.multiSearchResult) {
      const totalLength = this.multiSearchResult.truckPaths?.reduce((sum, path) => {
        return sum + (path.path?.length || 0);
      }, 0) || 0;
      return totalLength;
    }
    return this.searchResult?.path?.length || 0;
  }

  get numTrucks(): number {
    if (this.isMultiTruck && this.multiSearchResult) {
      return this.multiSearchResult.numTrucks || 0;
    }
    return 0;
  }

  get selectedStrategy(): string {
    if (this.isMultiTruck && this.multiSearchResult) {
      if (this.multiSearchResult.selectedStrategy) {
        return this.multiSearchResult.selectedStrategy;
      }
      if (this.multiSearchResult.selectedStrategies) {
        return Object.values(this.multiSearchResult.selectedStrategies).join(', ');
      }
    }
    return 'N/A';
  }

  get hasNoSolution(): boolean {
    if (this.isMultiTruck && this.multiSearchResult) {
      return !this.multiSearchResult.success;
    }
    if (this.searchResult) {
      return this.searchResult.cost === -1 || !this.searchResult.path || this.searchResult.path.length === 0;
    }
    return false;
  }

  get noSolutionMessage(): string {
    if (this.isMultiTruck && this.multiSearchResult) {
      return this.multiSearchResult.message || 'No solution found';
    }
    return 'No solution found - customer is unreachable from store';
  }
}

