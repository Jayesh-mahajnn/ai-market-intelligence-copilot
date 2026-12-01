package com.jayesh.copilot;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Service;

@Service
public class AuditService {

    private final JdbcTemplate jdbc;

    public AuditService(JdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    /** The symbol goes in as a query parameter, never glued into the SQL text. */
    public void record(String username, String action, String symbol) {
        jdbc.update(
            "INSERT INTO audit_log(username, action, payload) "
                + "VALUES (?, ?, jsonb_build_object('symbol', ?::text))",
            username, action, symbol);
    }
}