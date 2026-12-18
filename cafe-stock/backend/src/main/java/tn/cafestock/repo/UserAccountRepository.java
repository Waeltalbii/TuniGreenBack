package tn.cafestock.repo;

import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import tn.cafestock.domain.UserAccount;

public interface UserAccountRepository extends JpaRepository<UserAccount, Long> {
    Optional<UserAccount> findByEmailIgnoreCase(String email);
}
