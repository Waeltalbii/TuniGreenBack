export type Unit = 'KG' | 'G' | 'L' | 'ML' | 'UNIT';
export type MovementType = 'IN' | 'OUT' | 'ADJUSTMENT' | 'WASTE';

export interface Category {
  id: number;
  name: string;
  description?: string | null;
}

export interface Product {
  id: number;
  sku: string;
  name: string;
  description?: string | null;
  categoryId: number;
  categoryName: string;
  unit: Unit;
  quantityOnHand: number;
  minQuantity: number;
  costPrice: number;
  origin?: string | null;
  active: boolean;
  lowStock: boolean;
}

export interface ProductRequest {
  sku: string;
  name: string;
  description?: string | null;
  categoryId: number;
  unit: Unit;
  minQuantity: number;
  costPrice: number;
  origin?: string | null;
  active?: boolean;
}

export interface Movement {
  id: number;
  productId: number;
  productName: string;
  sku: string;
  type: MovementType;
  quantity: number;
  quantityAfter: number;
  unit: Unit;
  reason?: string | null;
  createdAt: string;
  createdBy?: string | null;
}

export interface MovementRequest {
  productId: number;
  type: MovementType;
  quantity: number;
  reason?: string | null;
}

export interface Dashboard {
  productCount: number;
  lowStockCount: number;
  stockValue: number;
  movementCount: number;
}

export interface AuthResponse {
  token: string;
  email: string;
  fullName: string;
  role: string;
}

export const UNIT_LABELS: Record<Unit, string> = {
  KG: 'kg',
  G: 'g',
  L: 'L',
  ML: 'ml',
  UNIT: 'pcs',
};

export const MOVEMENT_LABELS: Record<MovementType, string> = {
  IN: 'Entrée',
  OUT: 'Sortie',
  ADJUSTMENT: 'Ajustement',
  WASTE: 'Perte',
};
