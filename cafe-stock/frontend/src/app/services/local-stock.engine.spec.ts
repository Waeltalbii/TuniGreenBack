import { LocalStockEngine } from './local-stock.engine';

class MemoryStorage implements Storage {
  private data = new Map<string, string>();
  get length(): number {
    return this.data.size;
  }
  clear(): void {
    this.data.clear();
  }
  getItem(key: string): string | null {
    return this.data.get(key) ?? null;
  }
  key(index: number): string | null {
    return [...this.data.keys()][index] ?? null;
  }
  removeItem(key: string): void {
    this.data.delete(key);
  }
  setItem(key: string, value: string): void {
    this.data.set(key, value);
  }
}

describe('LocalStockEngine', () => {
  let engine: LocalStockEngine;

  beforeEach(() => {
    engine = new LocalStockEngine(new MemoryStorage());
  });

  it('seeds coffee products and low-stock alerts', () => {
    const dashboard = engine.dashboard();
    expect(dashboard.productCount).toBe(6);
    expect(dashboard.lowStockCount).toBe(2);
    expect(engine.listProducts(undefined, true).map((p) => p.sku)).toEqual(['BRA-250', 'CUP-12']);
  });

  it('increases stock on incoming movement', () => {
    const product = engine.listProducts().find((p) => p.sku === 'ETH-250')!;
    const movement = engine.recordMovement({ productId: product.id, type: 'IN', quantity: 1.5 }, 'tester');
    expect(movement.quantityAfter).toBe(4.5);
    expect(engine.getProduct(product.id).quantityOnHand).toBe(4.5);
  });

  it('rejects outgoing movement when stock is insufficient', () => {
    const product = engine.listProducts().find((p) => p.sku === 'ETH-250')!;
    expect(() =>
      engine.recordMovement({ productId: product.id, type: 'OUT', quantity: 10 }, 'tester'),
    ).toThrowError(/Stock insuffisant/);
  });
});
