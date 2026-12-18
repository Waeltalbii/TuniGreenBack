package tn.cafestock.web.dto;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;
import tn.cafestock.domain.Product;
import tn.cafestock.domain.Unit;

public final class ProductDtos {

    private ProductDtos() {}

    public record ProductRequest(
            @NotBlank @Size(max = 40) String sku,
            @NotBlank @Size(max = 160) String name,
            @Size(max = 500) String description,
            @NotNull Long categoryId,
            @NotNull Unit unit,
            @NotNull @DecimalMin("0.0") BigDecimal minQuantity,
            @NotNull @DecimalMin("0.0") BigDecimal costPrice,
            @Size(max = 120) String origin,
            Boolean active) {}

    public record ProductResponse(
            Long id,
            String sku,
            String name,
            String description,
            Long categoryId,
            String categoryName,
            Unit unit,
            BigDecimal quantityOnHand,
            BigDecimal minQuantity,
            BigDecimal costPrice,
            String origin,
            boolean active,
            boolean lowStock) {

        public static ProductResponse from(Product product) {
            return new ProductResponse(
                    product.getId(),
                    product.getSku(),
                    product.getName(),
                    product.getDescription(),
                    product.getCategory().getId(),
                    product.getCategory().getName(),
                    product.getUnit(),
                    product.getQuantityOnHand(),
                    product.getMinQuantity(),
                    product.getCostPrice(),
                    product.getOrigin(),
                    product.isActive(),
                    product.isLowStock());
        }
    }
}
