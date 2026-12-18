import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { Category, Product, UNIT_LABELS } from '../../models/stock.models';
import { StockService } from '../../services/stock.service';

@Component({
  selector: 'app-products',
  standalone: true,
  imports: [FormsModule, RouterLink],
  templateUrl: './products.component.html',
  styleUrl: './products.component.scss',
})
export class ProductsComponent implements OnInit {
  products: Product[] = [];
  categories: Category[] = [];
  query = '';
  categoryId: number | '' = '';
  lowStockOnly = false;
  error = '';
  unitLabels = UNIT_LABELS;

  constructor(
    private readonly stock: StockService,
    private readonly route: ActivatedRoute,
  ) {}

  async ngOnInit(): Promise<void> {
    this.lowStockOnly = this.route.snapshot.queryParamMap.get('lowStock') === '1';
    try {
      this.categories = await this.stock.listCategories();
      await this.reload();
    } catch (err) {
      this.error = err instanceof Error ? err.message : 'Chargement impossible';
    }
  }

  async reload(): Promise<void> {
    const category = this.categoryId === '' ? undefined : Number(this.categoryId);
    this.products = await this.stock.listProducts(category, this.lowStockOnly);
  }

  get filtered(): Product[] {
    const q = this.query.trim().toLowerCase();
    if (!q) {
      return this.products;
    }
    return this.products.filter(
      (p) => p.name.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q),
    );
  }
}
