package tn.cafestock.web;

import jakarta.validation.Valid;
import java.util.List;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import tn.cafestock.service.StockService;
import tn.cafestock.web.dto.StockDtos.DashboardResponse;
import tn.cafestock.web.dto.StockDtos.MovementRequest;
import tn.cafestock.web.dto.StockDtos.MovementResponse;

@RestController
@RequestMapping("/api/stock")
public class StockController {

    private final StockService stockService;

    public StockController(StockService stockService) {
        this.stockService = stockService;
    }

    @GetMapping("/dashboard")
    public DashboardResponse dashboard() {
        return stockService.dashboard();
    }

    @GetMapping("/movements")
    public List<MovementResponse> movements(
            @RequestParam(required = false) Long productId,
            @RequestParam(defaultValue = "50") int limit) {
        return stockService.listMovements(productId, limit);
    }

    @PostMapping("/movements")
    public MovementResponse record(@Valid @RequestBody MovementRequest request, Authentication authentication) {
        String actor = authentication == null ? "system" : authentication.getName();
        return stockService.recordMovement(request, actor);
    }
}
