package tn.cafestock.web;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

@SpringBootTest
@AutoConfigureMockMvc
class StockApiTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void loginAndReadDashboard() throws Exception {
        String token = login();

        mockMvc.perform(get("/api/stock/dashboard").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.productCount").value(6))
                .andExpect(jsonPath("$.lowStockCount").value(2));
    }

    @Test
    void unauthenticatedApiIsRejected() throws Exception {
        mockMvc.perform(get("/api/products")).andExpect(status().isForbidden());
    }

    @Test
    void createProductAndReceiveStock() throws Exception {
        String token = login();

        MvcResult categories = mockMvc.perform(get("/api/categories").header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andReturn();
        JsonNode firstCategory = objectMapper.readTree(categories.getResponse().getContentAsString()).get(0);

        mockMvc.perform(post("/api/products")
                        .header("Authorization", "Bearer " + token)
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {
                                  "sku": "KEN-100",
                                  "name": "Kenya AA",
                                  "description": "Café d'essai",
                                  "categoryId": %s,
                                  "unit": "KG",
                                  "minQuantity": 1.5,
                                  "costPrice": 24.0,
                                  "origin": "Kenya",
                                  "active": true
                                }
                                """.formatted(firstCategory.get("id").asLong())))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.sku").value("KEN-100"))
                .andExpect(jsonPath("$.quantityOnHand").value(0.0));
    }

    private String login() throws Exception {
        MvcResult result = mockMvc.perform(post("/api/auth/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("""
                                {"email":"admin@cafestock.tn","password":"Admin123!"}
                                """))
                .andExpect(status().isOk())
                .andReturn();
        return objectMapper.readTree(result.getResponse().getContentAsString()).get("token").asText();
    }
}
