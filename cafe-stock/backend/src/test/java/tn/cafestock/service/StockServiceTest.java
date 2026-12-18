package tn.cafestock.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.math.BigDecimal;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.transaction.annotation.Transactional;
import tn.cafestock.domain.MovementType;
import tn.cafestock.domain.Unit;
import tn.cafestock.web.dto.CategoryDtos.CategoryRequest;
import tn.cafestock.web.dto.ProductDtos.ProductRequest;
import tn.cafestock.web.dto.ProductDtos.ProductResponse;
import tn.cafestock.web.dto.StockDtos.MovementRequest;
import tn.cafestock.web.dto.StockDtos.MovementResponse;

@SpringBootTest
@Transactional
class StockServiceTest {

    @Autowired
    private StockService stockService;

    @Autowired
    private ProductService productService;

    @Test
    void incomingStockIncreasesQuantity() {
        ProductResponse product = createProduct("TST-IN", "1.000");

        MovementResponse movement = stockService.recordMovement(
                new MovementRequest(product.id(), MovementType.IN, new BigDecimal("2.500"), "Achat"),
                "tester");

        assertThat(movement.quantityAfter()).isEqualByComparingTo("2.500");
        assertThat(productService.getProduct(product.id()).quantityOnHand()).isEqualByComparingTo("2.500");
    }

    @Test
    void outgoingStockIsRejectedWhenInsufficient() {
        ProductResponse product = createProduct("TST-OUT", "4.000");
        stockService.recordMovement(
                new MovementRequest(product.id(), MovementType.IN, new BigDecimal("1.000"), "Init"),
                "tester");

        assertThatThrownBy(() -> stockService.recordMovement(
                        new MovementRequest(product.id(), MovementType.OUT, new BigDecimal("2.000"), "Vente"),
                        "tester"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("Stock insuffisant");
    }

    @Test
    void adjustmentSetsAbsoluteQuantity() {
        ProductResponse product = createProduct("TST-ADJ", "1.000");
        stockService.recordMovement(
                new MovementRequest(product.id(), MovementType.IN, new BigDecimal("5.000"), "Init"),
                "tester");

        MovementResponse movement = stockService.recordMovement(
                new MovementRequest(product.id(), MovementType.ADJUSTMENT, new BigDecimal("1.250"), "Inventaire"),
                "tester");

        assertThat(movement.quantityAfter()).isEqualByComparingTo("1.250");
        assertThat(productService.getProduct(product.id()).lowStock()).isFalse();
    }

    private ProductResponse createProduct(String sku, String minQuantity) {
        var category = productService.createCategory(new CategoryRequest("Cat-" + sku, "test"));
        return productService.createProduct(new ProductRequest(
                sku,
                "Produit " + sku,
                "Test",
                category.id(),
                Unit.KG,
                new BigDecimal(minQuantity),
                new BigDecimal("10.000"),
                "Tunisie",
                true));
    }
}
