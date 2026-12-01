package com.jayesh.copilot;

import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class MarketController {

    private final MlClient ml;

    public MarketController(MlClient ml) {
        this.ml = ml;
    }

    @GetMapping("/risk/{symbol}")
    public Map<String, Object> risk(@PathVariable String symbol) {
        return ml.risk(symbol);
    }

    @GetMapping("/sentiment/{symbol}")
    public Map<String, Object> sentiment(@PathVariable String symbol) {
        return ml.sentiment(symbol);
    }
}