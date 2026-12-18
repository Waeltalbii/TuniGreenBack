import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { Category, ProductRequest, Unit } from '../../models/stock.models';
import { StockService } from '../../services/stock.service';

@Component({
  selector: 'app-product-form',
  standalone: true,
  imports: [FormsModule, RouterLink],
  templateUrl: './product-form.component.html',
  styleUrl: './product-form.component.scss',
})
export class ProductFormComponent implements OnInit {
  id: number | null = null;
  categories: Category[] = [];
  units: Unit[] = ['KG', 'G', 'L', 'ML', 'UNIT'];
  error = '';
  saving = false;
  form: ProductRequest = {
    sku: '',
    name: '',
    description: '',
    categoryId: 0,
    unit: 'KG',
    minQuantity: 1,
    costPrice: 0,
    origin: '',
    active: true,
  };

  constructor(
    private readonly stock: StockService,
    private readonly route: ActivatedRoute,
    private readonly router: Router,
  ) {}

  get title(): string {
    return this.id ? 'Modifier le produit' : 'Nouveau produit';
  }

  async ngOnInit(): Promise<void> {
    this.categories = await this.stock.listCategories();
    if (this.categories.length && !this.form.categoryId) {
      this.form.categoryId = this.categories[0].id;
    }
    const rawId = this.route.snapshot.paramMap.get('id');
    if (rawId && rawId !== 'new') {
      this.id = Number(rawId);
      const product = await this.stock.getProduct(this.id);
      this.form = {
        sku: product.sku,
        name: product.name,
        description: product.description ?? '',
        categoryId: product.categoryId,
        unit: product.unit,
        minQuantity: product.minQuantity,
        costPrice: product.costPrice,
        origin: product.origin ?? '',
        active: product.active,
      };
    }
  }

  async save(): Promise<void> {
    this.error = '';
    this.saving = true;
    try {
      const payload = { ...this.form, sku: this.form.sku.trim(), name: this.form.name.trim() };
      const saved = this.id
        ? await this.stock.updateProduct(this.id, payload)
        : await this.stock.createProduct(payload);
      await this.router.navigate(['/products', saved.id]);
    } catch (err) {
      this.error = err instanceof Error ? err.message : 'Enregistrement impossible';
    } finally {
      this.saving = false;
    }
  }
}
