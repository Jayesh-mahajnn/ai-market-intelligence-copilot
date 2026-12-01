package com.jayesh.copilot;

import java.security.Principal;
import java.util.Map;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class MarketController {

    private final MlClient ml;
    private final AuditService audit;

    public MarketController(MlClient ml, AuditService audit) {
        this.ml = ml;
        this.audit = audit;
    }

    @GetMapping("/risk/{symbol}")
    public Map<String, Object> risk(@PathVariable String symbol, Principal principal) {
        audit.record(principal.getName(), "RISK_QUERY", symbol);
        return ml.risk(symbol);
    }

    @GetMapping("/sentiment/{symbol}")
    public Map<String, Object> sentiment(@PathVariable String symbol, Principal principal) {
        audit.record(principal.getName(), "SENTIMENT_QUERY", symbol);
        return ml.sentiment(symbol);
    }
}