package tn.cafestock.service;

import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.stereotype.Service;
import tn.cafestock.domain.UserAccount;
import tn.cafestock.repo.UserAccountRepository;
import tn.cafestock.security.JwtService;
import tn.cafestock.web.dto.AuthDtos.AuthResponse;
import tn.cafestock.web.dto.AuthDtos.LoginRequest;

@Service
public class AuthService {

    private final AuthenticationManager authenticationManager;
    private final UserAccountRepository users;
    private final JwtService jwtService;

    public AuthService(
            AuthenticationManager authenticationManager,
            UserAccountRepository users,
            JwtService jwtService) {
        this.authenticationManager = authenticationManager;
        this.users = users;
        this.jwtService = jwtService;
    }

    public AuthResponse login(LoginRequest request) {
        authenticationManager.authenticate(
                new UsernamePasswordAuthenticationToken(request.email(), request.password()));
        UserAccount user = users.findByEmailIgnoreCase(request.email())
                .orElseThrow(() -> new IllegalArgumentException("Utilisateur introuvable"));
        return new AuthResponse(
                jwtService.generateToken(user),
                user.getEmail(),
                user.getFullName(),
                user.getRole().name());
    }
}
