package tn.cafestock.config;

import java.math.BigDecimal;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;
import tn.cafestock.domain.Category;
import tn.cafestock.domain.MovementType;
import tn.cafestock.domain.Product;
import tn.cafestock.domain.Role;
import tn.cafestock.domain.Unit;
import tn.cafestock.domain.UserAccount;
import tn.cafestock.repo.CategoryRepository;
import tn.cafestock.repo.ProductRepository;
import tn.cafestock.repo.UserAccountRepository;
import tn.cafestock.service.StockService;
import tn.cafestock.web.dto.StockDtos.MovementRequest;

@Configuration
public class DataSeeder {

    @Bean
    CommandLineRunner seedStock(
            UserAccountRepository users,
            CategoryRepository categories,
            ProductRepository products,
            StockService stockService,
            PasswordEncoder passwordEncoder) {
        return args -> {
            if (users.count() == 0) {
                UserAccount admin = new UserAccount();
                admin.setEmail("admin@cafestock.tn");
                admin.setFullName("Admin Café");
                admin.setPasswordHash(passwordEncoder.encode("Admin123!"));
                admin.setRole(Role.ADMIN);
                users.save(admin);
            }
            if (categories.count() > 0) {
                return;
            }

            Category beans = category(categories, "Café en grains", "Cafés verts et torréfiés");
            Category milk = category(categories, "Lait & alternatives", "Lait frais et végétal");
            Category packing = category(categories, "Emballages", "Gobelets, couvercles, sachets");
            Category extras = category(categories, "Consommables", "Sucre, sirops, chocolat");

            Product ethiopia = product(products, "ETH-250", "Éthiopie Yirgacheffe", beans, Unit.KG, "1.000", "28.500", "Éthiopie");
            Product colombia = product(products, "COL-250", "Colombie Supremo", beans, Unit.KG, "2.000", "22.000", "Colombie");
            Product brazil = product(products, "BRA-250", "Brésil Santos", beans, Unit.KG, "3.000", "16.000", "Brésil");
            Product wholeMilk = product(products, "MLK-001", "Lait entier", milk, Unit.L, "10.000", "1.400", "Tunisie");
            Product cup = product(products, "CUP-12", "Gobelet 12 oz", packing, Unit.UNIT, "120.000", "0.180", null);
            Product syrup = product(products, "SYR-VAN", "Sirop vanille", extras, Unit.L, "1.000", "9.500", null);

            stockService.recordMovement(new MovementRequest(ethiopia.getId(), MovementType.IN, new BigDecimal("3.000"), "Réception initiale"), "seed");
            stockService.recordMovement(new MovementRequest(colombia.getId(), MovementType.IN, new BigDecimal("8.000"), "Réception initiale"), "seed");
            stockService.recordMovement(new MovementRequest(brazil.getId(), MovementType.IN, new BigDecimal("1.200"), "Réception initiale"), "seed");
            stockService.recordMovement(new MovementRequest(wholeMilk.getId(), MovementType.IN, new BigDecimal("18.000"), "Réception initiale"), "seed");
            stockService.recordMovement(new MovementRequest(cup.getId(), MovementType.IN, new BigDecimal("100.000"), "Réception initiale"), "seed");
            stockService.recordMovement(new MovementRequest(cup.getId(), MovementType.OUT, new BigDecimal("20.000"), "Service du matin"), "seed");
            stockService.recordMovement(new MovementRequest(syrup.getId(), MovementType.IN, new BigDecimal("2.500"), "Réception initiale"), "seed");
        };
    }

    private static Category category(CategoryRepository repo, String name, String description) {
        Category category = new Category();
        category.setName(name);
        category.setDescription(description);
        return repo.save(category);
    }

    private static Product product(
            ProductRepository repo,
            String sku,
            String name,
            Category category,
            Unit unit,
            String min,
            String cost,
            String origin) {
        Product product = new Product();
        product.setSku(sku);
        product.setName(name);
        product.setCategory(category);
        product.setUnit(unit);
        product.setMinQuantity(new BigDecimal(min));
        product.setCostPrice(new BigDecimal(cost));
        product.setOrigin(origin);
        return repo.save(product);
    }
}
