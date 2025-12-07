import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { GridData, SearchResult, MultiSearchResult } from '../models/grid.model';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private apiUrl = 'http://localhost:5000/api';

  constructor(private http: HttpClient) { }

  healthCheck(): Observable<any> {
    return this.http.get(`${this.apiUrl}/health`);
  }

  generateGrid(m: number = 8, n: number = 8, numStores: number = 1, numPackages: number = 1): Observable<GridData> {
    return this.http.post<GridData>(`${this.apiUrl}/generate`, {
      m,
      n,
      numStores,
      numPackages
    });
  }

  getTestGrid(gridNum: number): Observable<any> {
    return this.http.get(`${this.apiUrl}/testgrid/${gridNum}`);
  }

  search(strategy: string, storeIndex: number, customerIndex: number, gridData: GridData): Observable<SearchResult> {
    return this.http.post<SearchResult>(`${this.apiUrl}/search`, {
      strategy,
      storeIndex,
      customerIndex,
      gridData
    });
  }

  multiSearch(strategy: string, gridData: GridData): Observable<MultiSearchResult> {
    return this.http.post<MultiSearchResult>(`${this.apiUrl}/multi-search`, {
      strategy,
      gridData
    });
  }

  getStatus(): Observable<any> {
    return this.http.get(`${this.apiUrl}/status`);
  }
}

