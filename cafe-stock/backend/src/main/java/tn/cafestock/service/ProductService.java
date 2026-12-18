package tn.cafestock.service;

import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tn.cafestock.domain.Category;
import tn.cafestock.domain.Product;
import tn.cafestock.repo.CategoryRepository;
import tn.cafestock.repo.ProductRepository;
import tn.cafestock.web.dto.CategoryDtos.CategoryRequest;
import tn.cafestock.web.dto.CategoryDtos.CategoryResponse;
import tn.cafestock.web.dto.ProductDtos.ProductRequest;
import tn.cafestock.web.dto.ProductDtos.ProductResponse;

@Service
@Transactional
public class ProductService {

    private final ProductRepository productRepository;
    private final CategoryRepository categoryRepository;

    public ProductService(ProductRepository productRepository, CategoryRepository categoryRepository) {
        this.productRepository = productRepository;
        this.categoryRepository = categoryRepository;
    }

    @Transactional(readOnly = true)
    public List<ProductResponse> listProducts(Long categoryId, boolean lowStockOnly) {
        List<Product> products;
        if (lowStockOnly) {
            products = productRepository.findLowStock();
        } else if (categoryId != null) {
            products = productRepository.findAllByCategoryIdOrderByNameAsc(categoryId);
        } else {
            products = productRepository.findAllByActiveTrueOrderByNameAsc();
        }
        return products.stream().map(ProductResponse::from).toList();
    }

    @Transactional(readOnly = true)
    public ProductResponse getProduct(Long id) {
        return ProductResponse.from(requireProduct(id));
    }

    public ProductResponse createProduct(ProductRequest request) {
        if (productRepository.existsBySkuIgnoreCase(request.sku())) {
            throw new IllegalStateException("SKU déjà utilisé: " + request.sku());
        }
        Product product = new Product();
        apply(product, request);
        return ProductResponse.from(productRepository.save(product));
    }

    public ProductResponse updateProduct(Long id, ProductRequest request) {
        Product product = requireProduct(id);
        productRepository.findBySkuIgnoreCase(request.sku())
                .filter(existing -> !existing.getId().equals(id))
                .ifPresent(existing -> {
                    throw new IllegalStateException("SKU déjà utilisé: " + request.sku());
                });
        apply(product, request);
        return ProductResponse.from(product);
    }

    public void deactivateProduct(Long id) {
        Product product = requireProduct(id);
        product.setActive(false);
    }

    @Transactional(readOnly = true)
    public List<CategoryResponse> listCategories() {
        return categoryRepository.findAll().stream().map(CategoryResponse::from).toList();
    }

    public CategoryResponse createCategory(CategoryRequest request) {
        if (categoryRepository.existsByNameIgnoreCase(request.name())) {
            throw new IllegalStateException("Catégorie déjà existante: " + request.name());
        }
        Category category = new Category();
        category.setName(request.name().trim());
        category.setDescription(request.description());
        return CategoryResponse.from(categoryRepository.save(category));
    }

    Product requireProduct(Long id) {
        return productRepository.findById(id)
                .orElseThrow(() -> new IllegalArgumentException("Produit introuvable: " + id));
    }

    private void apply(Product product, ProductRequest request) {
        Category category = categoryRepository.findById(request.categoryId())
                .orElseThrow(() -> new IllegalArgumentException("Catégorie introuvable: " + request.categoryId()));
        product.setSku(request.sku().trim().toUpperCase());
        product.setName(request.name().trim());
        product.setDescription(request.description());
        product.setCategory(category);
        product.setUnit(request.unit());
        product.setMinQuantity(request.minQuantity());
        product.setCostPrice(request.costPrice());
        product.setOrigin(request.origin());
        if (request.active() != null) {
            product.setActive(request.active());
        }
    }
}
