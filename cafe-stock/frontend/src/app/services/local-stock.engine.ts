import {
  Category,
  Dashboard,
  Movement,
  MovementRequest,
  Product,
  ProductRequest,
} from '../models/stock.models';

const KEY = 'cafestock.local.v1';

interface State {
  categories: Category[];
  products: Product[];
  movements: Movement[];
  nextId: number;
}

export class LocalStockEngine {
  constructor(private readonly storage: Storage) {}

  load(): State {
    const raw = this.storage.getItem(KEY);
    if (raw) {
      return JSON.parse(raw) as State;
    }
    const seeded = seed();
    this.save(seeded);
    return seeded;
  }

  listCategories(): Category[] {
    return this.load().categories;
  }

  createCategory(name: string, description?: string | null): Category {
    const state = this.load();
    if (state.categories.some((c) => c.name.toLowerCase() === name.trim().toLowerCase())) {
      throw new Error('Catégorie déjà existante');
    }
    const category: Category = { id: state.nextId++, name: name.trim(), description };
    state.categories.push(category);
    this.save(state);
    return category;
  }

  listProducts(categoryId?: number, lowStock = false): Product[] {
    let products = this.load().products.filter((p) => p.active);
    if (lowStock) {
      products = products.filter((p) => p.lowStock);
    } else if (categoryId) {
      products = products.filter((p) => p.categoryId === categoryId);
    }
    return products.sort((a, b) => a.name.localeCompare(b.name, 'fr'));
  }

  getProduct(id: number): Product {
    const product = this.load().products.find((p) => p.id === id);
    if (!product) {
      throw new Error('Produit introuvable');
    }
    return product;
  }

  createProduct(request: ProductRequest): Product {
    const state = this.load();
    if (state.products.some((p) => p.sku.toLowerCase() === request.sku.trim().toLowerCase())) {
      throw new Error('SKU déjà utilisé');
    }
    const category = this.requireCategory(state, request.categoryId);
    const product = toProduct(state.nextId++, request, category.name, 0);
    state.products.push(product);
    this.save(state);
    return product;
  }

  updateProduct(id: number, request: ProductRequest): Product {
    const state = this.load();
    const index = state.products.findIndex((p) => p.id === id);
    if (index < 0) {
      throw new Error('Produit introuvable');
    }
    if (state.products.some((p) => p.id !== id && p.sku.toLowerCase() === request.sku.trim().toLowerCase())) {
      throw new Error('SKU déjà utilisé');
    }
    const category = this.requireCategory(state, request.categoryId);
    const current = state.products[index];
    const updated = toProduct(id, request, category.name, current.quantityOnHand);
    state.products[index] = updated;
    this.save(state);
    return updated;
  }

  deactivateProduct(id: number): void {
    const state = this.load();
    const product = state.products.find((p) => p.id === id);
    if (!product) {
      throw new Error('Produit introuvable');
    }
    product.active = false;
    this.save(state);
  }

  recordMovement(request: MovementRequest, actor: string): Movement {
    const state = this.load();
    const product = state.products.find((p) => p.id === request.productId);
    if (!product) {
      throw new Error('Produit introuvable');
    }
    const quantity = round3(request.quantity);
    if (quantity <= 0) {
      throw new Error('Quantité invalide');
    }
    let next = product.quantityOnHand;
    if (request.type === 'IN') {
      next = round3(next + quantity);
    } else if (request.type === 'OUT' || request.type === 'WASTE') {
      if (next < quantity) {
        throw new Error(`Stock insuffisant pour ${product.name} (${next} ${product.unit})`);
      }
      next = round3(next - quantity);
    } else {
      next = quantity;
    }
    product.quantityOnHand = next;
    product.lowStock = next <= product.minQuantity;
    const movement: Movement = {
      id: state.nextId++,
      productId: product.id,
      productName: product.name,
      sku: product.sku,
      type: request.type,
      quantity: request.type === 'ADJUSTMENT' ? next : quantity,
      quantityAfter: next,
      unit: product.unit,
      reason: request.reason,
      createdAt: new Date().toISOString(),
      createdBy: actor,
    };
    state.movements.unshift(movement);
    this.save(state);
    return movement;
  }

  listMovements(productId?: number, limit = 50): Movement[] {
    let movements = this.load().movements;
    if (productId) {
      movements = movements.filter((m) => m.productId === productId);
    }
    return movements.slice(0, limit);
  }

  dashboard(): Dashboard {
    const products = this.listProducts();
    return {
      productCount: products.length,
      lowStockCount: products.filter((p) => p.lowStock).length,
      stockValue: round3(products.reduce((sum, p) => sum + p.quantityOnHand * p.costPrice, 0)),
      movementCount: this.load().movements.length,
    };
  }

  private requireCategory(state: State, id: number): Category {
    const category = state.categories.find((c) => c.id === id);
    if (!category) {
      throw new Error('Catégorie introuvable');
    }
    return category;
  }

  private save(state: State): void {
    this.storage.setItem(KEY, JSON.stringify(state));
  }
}

function toProduct(id: number, request: ProductRequest, categoryName: string, quantity: number): Product {
  const quantityOnHand = round3(quantity);
  const minQuantity = round3(request.minQuantity);
  return {
    id,
    sku: request.sku.trim().toUpperCase(),
    name: request.name.trim(),
    description: request.description,
    categoryId: request.categoryId,
    categoryName,
    unit: request.unit,
    quantityOnHand,
    minQuantity,
    costPrice: round3(request.costPrice),
    origin: request.origin,
    active: request.active !== false,
    lowStock: quantityOnHand <= minQuantity,
  };
}

function round3(value: number): number {
  return Math.round(value * 1000) / 1000;
}

function seed(): State {
  const categories: Category[] = [
    { id: 1, name: 'Café en grains', description: 'Cafés verts et torréfiés' },
    { id: 2, name: 'Lait & alternatives', description: 'Lait frais et végétal' },
    { id: 3, name: 'Emballages', description: 'Gobelets, couvercles, sachets' },
    { id: 4, name: 'Consommables', description: 'Sucre, sirops, chocolat' },
  ];
  const products: Product[] = [
    item(5, 'ETH-250', 'Éthiopie Yirgacheffe', 1, 'Café en grains', 'KG', 3, 1, 28.5, 'Éthiopie'),
    item(6, 'COL-250', 'Colombie Supremo', 1, 'Café en grains', 'KG', 8, 2, 22, 'Colombie'),
    item(7, 'BRA-250', 'Brésil Santos', 1, 'Café en grains', 'KG', 1.2, 3, 16, 'Brésil'),
    item(8, 'MLK-001', 'Lait entier', 2, 'Lait & alternatives', 'L', 18, 10, 1.4, 'Tunisie'),
    item(9, 'CUP-12', 'Gobelet 12 oz', 3, 'Emballages', 'UNIT', 80, 120, 0.18, null),
    item(10, 'SYR-VAN', 'Sirop vanille', 4, 'Consommables', 'L', 2.5, 1, 9.5, null),
  ];
  return { categories, products, movements: initialMovements(products), nextId: 20 };
}

function item(
  id: number,
  sku: string,
  name: string,
  categoryId: number,
  categoryName: string,
  unit: Product['unit'],
  quantity: number,
  min: number,
  cost: number,
  origin: string | null,
): Product {
  return {
    id,
    sku,
    name,
    categoryId,
    categoryName,
    unit,
    quantityOnHand: quantity,
    minQuantity: min,
    costPrice: cost,
    origin,
    active: true,
    lowStock: quantity <= min,
  };
}

function initialMovements(products: Product[]): Movement[] {
  const now = new Date().toISOString();
  const cup = products.find((p) => p.sku === 'CUP-12')!;
  const eth = products.find((p) => p.sku === 'ETH-250')!;
  return [
    {
      id: 11,
      productId: cup.id,
      productName: cup.name,
      sku: cup.sku,
      type: 'OUT',
      quantity: 20,
      quantityAfter: 80,
      unit: cup.unit,
      reason: 'Service du matin',
      createdAt: now,
      createdBy: 'seed',
    },
    {
      id: 12,
      productId: eth.id,
      productName: eth.name,
      sku: eth.sku,
      type: 'IN',
      quantity: 3,
      quantityAfter: 3,
      unit: eth.unit,
      reason: 'Réception initiale',
      createdAt: now,
      createdBy: 'seed',
    },
  ];
}
