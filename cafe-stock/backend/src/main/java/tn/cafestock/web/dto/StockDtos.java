package tn.cafestock.web.dto;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.math.BigDecimal;
import java.time.Instant;
import tn.cafestock.domain.MovementType;
import tn.cafestock.domain.StockMovement;
import tn.cafestock.domain.Unit;

public final class StockDtos {

    private StockDtos() {}

    public record MovementRequest(
            @NotNull Long productId,
            @NotNull MovementType type,
            @NotNull @DecimalMin("0.001") BigDecimal quantity,
            @Size(max = 400) String reason) {}

    public record MovementResponse(
            Long id,
            Long productId,
            String productName,
            String sku,
            MovementType type,
            BigDecimal quantity,
            BigDecimal quantityAfter,
            Unit unit,
            String reason,
            Instant createdAt,
            String createdBy) {

        public static MovementResponse from(StockMovement movement) {
            return new MovementResponse(
                    movement.getId(),
                    movement.getProduct().getId(),
                    movement.getProduct().getName(),
                    movement.getProduct().getSku(),
                    movement.getType(),
                    movement.getQuantity(),
                    movement.getQuantityAfter(),
                    movement.getProduct().getUnit(),
                    movement.getReason(),
                    movement.getCreatedAt(),
                    movement.getCreatedBy());
        }
    }

    public record DashboardResponse(
            long productCount,
            long lowStockCount,
            BigDecimal stockValue,
            long movementCount) {}
}
