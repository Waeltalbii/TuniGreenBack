import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { DecimalPipe } from '@angular/common';
import { Movement, MovementType, Product, UNIT_LABELS, MOVEMENT_LABELS } from '../../models/stock.models';
import { StockService } from '../../services/stock.service';

@Component({
  selector: 'app-product-detail',
  standalone: true,
  imports: [FormsModule, RouterLink, DecimalPipe],
  templateUrl: './product-detail.component.html',
  styleUrl: './product-detail.component.scss',
})
export class ProductDetailComponent implements OnInit {
  product: Product | null = null;
  movements: Movement[] = [];
  type: MovementType = 'IN';
  quantity = 1;
  reason = '';
  error = '';
  unitLabels = UNIT_LABELS;
  movementLabels = MOVEMENT_LABELS;
  types: MovementType[] = ['IN', 'OUT', 'ADJUSTMENT', 'WASTE'];

  constructor(
    private readonly stock: StockService,
    private readonly route: ActivatedRoute,
  ) {}

  async ngOnInit(): Promise<void> {
    await this.reload();
  }

  async saveMovement(): Promise<void> {
    if (!this.product) {
      return;
    }
    this.error = '';
    try {
      await this.stock.recordMovement({
        productId: this.product.id,
        type: this.type,
        quantity: Number(this.quantity),
        reason: this.reason,
      });
      this.reason = '';
      await this.reload();
    } catch (err) {
      this.error = err instanceof Error ? err.message : 'Mouvement impossible';
    }
  }

  private async reload(): Promise<void> {
    const id = Number(this.route.snapshot.paramMap.get('id'));
    this.product = await this.stock.getProduct(id);
    this.movements = await this.stock.listMovements(id);
  }
}
