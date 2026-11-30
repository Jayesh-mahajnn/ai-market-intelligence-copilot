\# Experiment results



Walk-forward validation (5 folds, expanding window, gap to prevent leakage), 6 NSE stocks, 5 years of daily data.



\## Experiment 1: next-day direction



| Model | Mean accuracy |

|---|---|

| XGBoost | 0.505 |

| Majority class | 0.509 |

| Previous-day direction | 0.491 |



\## Experiment 2: high-volatility regime over the next 5 days



| Model | Mean accuracy |

|---|---|

| XGBoost | 0.523 |

| Majority class | 0.557 |

| Persistence (current regime continues) | 0.568 |



\## Conclusion



On daily data with price-based technical features, XGBoost did not beat simple baselines in either task.

The product therefore does not claim a predictive edge. It provides a transparent volatility-based risk score,

FinBERT news sentiment, and an auditable retrieval agent. Not financial advice.

