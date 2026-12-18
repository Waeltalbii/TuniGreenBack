import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';
import {
  Category,
  Dashboard,
  Movement,
  MovementRequest,
  Product,
  ProductRequest,
} from '../models/stock.models';
import { environment } from '../environment';
import { AuthService } from './auth.service';
import { LocalStockEngine } from './local-stock.engine';

@Injectable({ providedIn: 'root' })
export class StockService {
  private readonly local = new LocalStockEngine(localStorage);

  constructor(
    private readonly http: HttpClient,
    private readonly auth: AuthService,
  ) {}

  listCategories(): Promise<Category[]> {
    if (this.localMode) {
      return Promise.resolve(this.local.listCategories());
    }
    return firstValueFrom(this.http.get<Category[]>(`${environment.apiUrl}/categories`));
  }

  createCategory(name: string, description?: string): Promise<Category> {
    if (this.localMode) {
      return Promise.resolve(this.local.createCategory(name, description));
    }
    return firstValueFrom(this.http.post<Category>(`${environment.apiUrl}/categories`, { name, description }));
  }

  listProducts(categoryId?: number, lowStock = false): Promise<Product[]> {
    if (this.localMode) {
      return Promise.resolve(this.local.listProducts(categoryId, lowStock));
    }
    let params = new HttpParams().set('lowStock', String(lowStock));
    if (categoryId) {
      params = params.set('categoryId', String(categoryId));
    }
    return firstValueFrom(this.http.get<Product[]>(`${environment.apiUrl}/products`, { params }));
  }

  getProduct(id: number): Promise<Product> {
    if (this.localMode) {
      return Promise.resolve(this.local.getProduct(id));
    }
    return firstValueFrom(this.http.get<Product>(`${environment.apiUrl}/products/${id}`));
  }

  createProduct(request: ProductRequest): Promise<Product> {
    if (this.localMode) {
      return Promise.resolve(this.local.createProduct(request));
    }
    return firstValueFrom(this.http.post<Product>(`${environment.apiUrl}/products`, request));
  }

  updateProduct(id: number, request: ProductRequest): Promise<Product> {
    if (this.localMode) {
      return Promise.resolve(this.local.updateProduct(id, request));
    }
    return firstValueFrom(this.http.put<Product>(`${environment.apiUrl}/products/${id}`, request));
  }

  dashboard(): Promise<Dashboard> {
    if (this.localMode) {
      return Promise.resolve(this.local.dashboard());
    }
    return firstValueFrom(this.http.get<Dashboard>(`${environment.apiUrl}/stock/dashboard`));
  }

  listMovements(productId?: number): Promise<Movement[]> {
    if (this.localMode) {
      return Promise.resolve(this.local.listMovements(productId));
    }
    let params = new HttpParams();
    if (productId) {
      params = params.set('productId', String(productId));
    }
    return firstValueFrom(this.http.get<Movement[]>(`${environment.apiUrl}/stock/movements`, { params }));
  }

  recordMovement(request: MovementRequest): Promise<Movement> {
    const actor = this.auth.user?.email ?? 'user';
    if (this.localMode) {
      return Promise.resolve(this.local.recordMovement(request, actor));
    }
    return firstValueFrom(this.http.post<Movement>(`${environment.apiUrl}/stock/movements`, request));
  }

  private get localMode(): boolean {
    return this.auth.mode === 'local';
  }
}
