package com.jayesh.copilot;

import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;

@Component
public class MlClient {

    private final RestClient client;

    public MlClient(@Value("${ml.base-url}") String baseUrl) {
        this.client = RestClient.builder().baseUrl(baseUrl).build();
    }

    public Map<String, Object> risk(String symbol) {
        return get("/risk/{symbol}", symbol);
    }

    public Map<String, Object> sentiment(String symbol) {
        return get("/sentiment/{symbol}", symbol);
    }

    private Map<String, Object> get(String path, String symbol) {
        return client.get()
                .uri(path, symbol)
                .retrieve()
                .body(new ParameterizedTypeReference<Map<String, Object>>() {});
    }
}