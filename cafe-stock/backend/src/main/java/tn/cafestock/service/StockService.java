package tn.cafestock.service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tn.cafestock.domain.MovementType;
import tn.cafestock.domain.Product;
import tn.cafestock.domain.StockMovement;
import tn.cafestock.repo.ProductRepository;
import tn.cafestock.repo.StockMovementRepository;
import tn.cafestock.web.dto.StockDtos.DashboardResponse;
import tn.cafestock.web.dto.StockDtos.MovementRequest;
import tn.cafestock.web.dto.StockDtos.MovementResponse;

@Service
@Transactional
public class StockService {

    private final ProductRepository productRepository;
    private final StockMovementRepository movementRepository;
    private final ProductService productService;

    public StockService(
            ProductRepository productRepository,
            StockMovementRepository movementRepository,
            ProductService productService) {
        this.productRepository = productRepository;
        this.movementRepository = movementRepository;
        this.productService = productService;
    }

    public MovementResponse recordMovement(MovementRequest request, String actor) {
        Product product = productService.requireProduct(request.productId());
        BigDecimal quantity = request.quantity().setScale(3, RoundingMode.HALF_UP);
        BigDecimal current = product.getQuantityOnHand();
        BigDecimal next = switch (request.type()) {
            case IN -> current.add(quantity);
            case OUT, WASTE -> {
                if (current.compareTo(quantity) < 0) {
                    throw new IllegalStateException(
                            "Stock insuffisant pour " + product.getName() + " (" + current + " " + product.getUnit() + ")");
                }
                yield current.subtract(quantity);
            }
            case ADJUSTMENT -> quantity;
        };

        product.setQuantityOnHand(next);

        StockMovement movement = new StockMovement();
        movement.setProduct(product);
        movement.setType(request.type());
        movement.setQuantity(request.type() == MovementType.ADJUSTMENT ? next : quantity);
        movement.setQuantityAfter(next);
        movement.setReason(request.reason());
        movement.setCreatedBy(actor);
        return MovementResponse.from(movementRepository.save(movement));
    }

    @Transactional(readOnly = true)
    public List<MovementResponse> listMovements(Long productId, int limit) {
        int pageSize = Math.min(Math.max(limit, 1), 200);
        List<StockMovement> movements = productId == null
                ? movementRepository.findAllByOrderByCreatedAtDesc(PageRequest.of(0, pageSize))
                : movementRepository.findByProductIdOrderByCreatedAtDesc(productId);
        return movements.stream().limit(pageSize).map(MovementResponse::from).toList();
    }

    @Transactional(readOnly = true)
    public DashboardResponse dashboard() {
        List<Product> products = productRepository.findAllByActiveTrueOrderByNameAsc();
        BigDecimal stockValue = products.stream()
                .map(product -> product.getQuantityOnHand().multiply(product.getCostPrice()))
                .reduce(BigDecimal.ZERO, BigDecimal::add);
        return new DashboardResponse(
                products.size(),
                productRepository.countLowStock(),
                stockValue.setScale(3, RoundingMode.HALF_UP),
                movementRepository.count());
    }
}
