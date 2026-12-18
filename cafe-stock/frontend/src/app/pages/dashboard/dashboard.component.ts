import { Component, OnInit } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { RouterLink } from '@angular/router';
import { Dashboard, Product, UNIT_LABELS } from '../../models/stock.models';
import { StockService } from '../../services/stock.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [DecimalPipe, RouterLink],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.scss',
})
export class DashboardComponent implements OnInit {
  dashboard: Dashboard | null = null;
  lowStock: Product[] = [];
  error = '';
  unitLabels = UNIT_LABELS;

  constructor(private readonly stock: StockService) {}

  async ngOnInit(): Promise<void> {
    try {
      this.dashboard = await this.stock.dashboard();
      this.lowStock = await this.stock.listProducts(undefined, true);
    } catch (err) {
      this.error = err instanceof Error ? err.message : 'Chargement impossible';
    }
  }
}
