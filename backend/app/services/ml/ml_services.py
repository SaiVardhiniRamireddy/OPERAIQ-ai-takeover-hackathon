"""Business Brain — ML Services
Stock prediction (Holt-Winters), Sales Forecast, Fraud Detection (Isolation Forest), Customer Segmentation (RFM).
All functions operate on pandas DataFrames passed in from callers.
"""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional
import numpy as np


# ── Stock Prediction ──────────────────────────────────────────────────────────
def predict_stockout(daily_sales: list[float], current_stock: int) -> dict:
    """
    Estimates days until stockout using Holt-Winters single exponential smoothing.
    Returns {'days_until_stockout': int | None, 'predicted_velocity': float}.
    """
    if not daily_sales or current_stock <= 0:
        return {"days_until_stockout": 0, "predicted_velocity": 0}

    alpha = 0.3
    smoothed = daily_sales[0]
    for sale in daily_sales[1:]:
        smoothed = alpha * sale + (1 - alpha) * smoothed

    if smoothed <= 0:
        return {"days_until_stockout": None, "predicted_velocity": 0}

    days = round(current_stock / smoothed)
    return {"days_until_stockout": days, "predicted_velocity": round(smoothed, 2)}


# ── Sales Forecast ────────────────────────────────────────────────────────────
def moving_average_forecast(daily_sales: list[float], horizon: int = 7, window: int = 7) -> list[float]:
    """Returns a `horizon`-day forecast using rolling moving average."""
    if not daily_sales:
        return [0.0] * horizon

    series = list(daily_sales)
    forecast = []
    for _ in range(horizon):
        window_data = series[-window:]
        ma = sum(window_data) / len(window_data)
        forecast.append(round(ma, 2))
        series.append(ma)

    return forecast


# ── Fraud Detection ───────────────────────────────────────────────────────────
def detect_fraud_isolation_forest(transactions: list[dict]) -> list[dict]:
    """
    Runs Isolation Forest on transaction features.
    Input: list of dicts with keys: amount, hour_of_day, day_of_week.
    Returns: same list with added 'anomaly_score' and 'is_fraud' fields.
    """
    if len(transactions) < 10:
        for t in transactions:
            t["anomaly_score"] = 0.0
            t["is_fraud"] = False
        return transactions

    try:
        from sklearn.ensemble import IsolationForest

        features = np.array([
            [t.get("amount", 0), t.get("hour_of_day", 12), t.get("day_of_week", 0)]
            for t in transactions
        ])

        model = IsolationForest(contamination=0.05, random_state=42)
        predictions = model.fit_predict(features)
        scores = model.score_samples(features)

        for i, t in enumerate(transactions):
            # score_samples returns negative; closer to 0 = more anomalous
            t["anomaly_score"] = round(float(-scores[i]), 3)
            t["is_fraud"] = bool(predictions[i] == -1)

    except ImportError:
        # Fallback: flag transactions 3+ standard deviations from mean amount
        amounts = [t.get("amount", 0) for t in transactions]
        mean = sum(amounts) / len(amounts)
        std = (sum((a - mean) ** 2 for a in amounts) / len(amounts)) ** 0.5
        for t in transactions:
            deviation = abs(t.get("amount", 0) - mean) / std if std > 0 else 0
            t["anomaly_score"] = round(deviation / 3, 3)
            t["is_fraud"] = deviation > 3

    return transactions


# ── Customer Segmentation (RFM) ───────────────────────────────────────────────
def rfm_segmentation(customer_sales: list[dict]) -> list[dict]:
    """
    Computes RFM scores and assigns segments.
    Input: list of dicts with customer_id, total_amount, created_at (datetime).
    Returns: list of dicts with customer_id, recency, frequency, monetary, segment, rfm_score.
    """
    if not customer_sales:
        return []

    now = datetime.utcnow()
    from collections import defaultdict

    # Group by customer
    groups: dict[str, list] = defaultdict(list)
    for sale in customer_sales:
        groups[sale["customer_id"]].append(sale)

    results = []
    for cid, sales in groups.items():
        dates = [s["created_at"] if isinstance(s["created_at"], datetime) else datetime.fromisoformat(str(s["created_at"])) for s in sales]
        recency = (now - max(dates)).days
        frequency = len(sales)
        monetary = sum(s["total_amount"] for s in sales)
        results.append({
            "customer_id": cid,
            "recency_days": recency,
            "frequency": frequency,
            "monetary": monetary,
        })

    if not results:
        return []

    # Normalize to 1-5 scale
    def _score(values: list[float], reverse: bool = False) -> list[float]:
        sorted_v = sorted(values, reverse=reverse)
        n = len(sorted_v)
        rank_map = {v: min(5, int((sorted_v.index(v) / n) * 5) + 1) for v in set(sorted_v)}
        return [rank_map[v] for v in values]

    recencies = [r["recency_days"] for r in results]
    frequencies = [r["frequency"] for r in results]
    monetaries = [r["monetary"] for r in results]

    r_scores = _score(recencies, reverse=True)  # lower recency = better
    f_scores = _score(frequencies)
    m_scores = _score(monetaries)

    for i, row in enumerate(results):
        rfm = (r_scores[i] + f_scores[i] + m_scores[i]) / 3
        row["rfm_score"] = round(rfm, 2)
        if rfm >= 4:
            row["segment"] = "Champions"
        elif rfm >= 3:
            row["segment"] = "Loyal"
        elif rfm >= 2:
            row["segment"] = "At Risk"
        else:
            row["segment"] = "Lost"

    return results
