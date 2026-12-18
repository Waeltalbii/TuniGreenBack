package tn.cafestock.repo;

import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import tn.cafestock.domain.Category;

public interface CategoryRepository extends JpaRepository<Category, Long> {
    Optional<Category> findByNameIgnoreCase(String name);
    boolean existsByNameIgnoreCase(String name);
}
