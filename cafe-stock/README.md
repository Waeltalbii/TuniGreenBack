# CafeStock — gestion de café, module Stock

Première brique d’une solution complète de **gestion de café**.
Ce dépôt contient le module **Stock**. Les modules suivants (achats, caisse, recettes, RH) viendront se brancher sur la même API.

## Architecture

```
iPhone / Android / navigateur          Admin web Angular
        \                                /
         \-------- Angular PWA --------/
                      |
              REST /api  (JWT)
                      |
              Spring Boot 3
                      |
                   MySQL 8
```

| Couche | Techno | Rôle |
| --- | --- | --- |
| API | Spring Boot 3, Java 21, JPA, Security JWT | Catalogue, stock, mouvements |
| Base | MySQL 8 (`docker-compose`) | Source de vérité |
| Web + mobile | Angular 19, PWA, Capacitor | Même application sur desktop, iPhone et Android |

### Module Stock (livré)

- Produits café (grains, lait, gobelets, sirops…)
- Catégories et unités (kg, L, pcs)
- Quantité en stock et seuil d’alerte
- Mouvements : entrée, sortie, ajustement, perte
- Tableau de bord (valeur stock, alertes)

### Modules suivants (non encore codés)

Achats / fournisseurs, caisse, recettes / production, utilisateurs avancés, rapports.

## Démarrer en local (Spring + MySQL + Angular)

```bash
cd cafe-stock
docker compose up -d mysql
cd backend && ./mvnw spring-boot:run
cd ../frontend && npm install && npm run serve
```

Sans Docker, profil H2 :

```bash
cd backend && ./mvnw spring-boot:run -Dspring-boot.run.profiles=dev
```

Compte : `admin@cafestock.tn` / `Admin123!`

## Tests

```bash
cd backend && ./mvnw test
cd frontend && npm test -- --watch=false --browsers=ChromeHeadless
```

## Téléphone

- **iPhone** : un APK Android ne s’installe pas sur iOS. Ouvrez l’app web (PWA), puis *Partager → Sur l’écran d’accueil*.
- **Android** : installez l’APK debug généré (`cafe-stock/frontend/android/...` ou artefact du build).
- Le projet iOS Capacitor est dans le frontend ; un IPA signé demande un Mac et un compte Apple Developer.

Sur le téléphone, le mode **Téléphone / démo** enregistre le stock **sur l’appareil**. Le mode **API Spring** parle au backend MySQL.
