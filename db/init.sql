CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS prices (
    symbol      TEXT NOT NULL,
    trade_date  DATE NOT NULL,
    open        DOUBLE PRECISION,
    high        DOUBLE PRECISION,
    low         DOUBLE PRECISION,
    close       DOUBLE PRECISION,
    volume      BIGINT,
    PRIMARY KEY (symbol, trade_date)
);

CREATE TABLE IF NOT EXISTS audit_log (
    id          BIGSERIAL PRIMARY KEY,
    ts          TIMESTAMPTZ NOT NULL DEFAULT now(),
    username    TEXT,
    action      TEXT NOT NULL,
    payload     JSONB
);

-- 768 dimensions = nomic-embed-text (Ollama)
CREATE TABLE IF NOT EXISTS news_chunks (
    id            BIGSERIAL PRIMARY KEY,
    symbol        TEXT,
    source        TEXT,
    url           TEXT,
    published_at  TIMESTAMPTZ,
    content       TEXT NOT NULL,
    embedding     vector(768)
);
CREATE INDEX IF NOT EXISTS idx_news_symbol ON news_chunks(symbol);
