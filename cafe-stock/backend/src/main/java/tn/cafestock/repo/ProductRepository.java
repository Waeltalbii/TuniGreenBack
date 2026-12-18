package tn.cafestock.repo;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import tn.cafestock.domain.Product;

public interface ProductRepository extends JpaRepository<Product, Long> {
    Optional<Product> findBySkuIgnoreCase(String sku);

    boolean existsBySkuIgnoreCase(String sku);

    List<Product> findAllByActiveTrueOrderByNameAsc();

    List<Product> findAllByCategoryIdOrderByNameAsc(Long categoryId);

    @Query("select p from Product p where p.quantityOnHand <= p.minQuantity and p.active = true order by p.name")
    List<Product> findLowStock();

    @Query("select count(p) from Product p where p.quantityOnHand <= p.minQuantity and p.active = true")
    long countLowStock();
}
