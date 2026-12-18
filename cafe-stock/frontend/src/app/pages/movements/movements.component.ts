import { Component, OnInit } from '@angular/core';
import { DatePipe } from '@angular/common';
import { Movement, MOVEMENT_LABELS, UNIT_LABELS } from '../../models/stock.models';
import { StockService } from '../../services/stock.service';

@Component({
  selector: 'app-movements',
  standalone: true,
  imports: [DatePipe],
  templateUrl: './movements.component.html',
  styleUrl: './movements.component.scss',
})
export class MovementsComponent implements OnInit {
  movements: Movement[] = [];
  error = '';
  labels = MOVEMENT_LABELS;
  units = UNIT_LABELS;

  constructor(private readonly stock: StockService) {}

  async ngOnInit(): Promise<void> {
    try {
      this.movements = await this.stock.listMovements();
    } catch (err) {
      this.error = err instanceof Error ? err.message : 'Chargement impossible';
    }
  }
}
