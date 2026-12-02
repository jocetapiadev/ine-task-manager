def estimate_unemployment_trend(history: list[float]) -> dict:
    if len(history) < 2:
        return {
            "trend": "sin_historial",
            "next_rate": history[-1] if history else None,
        }

    delta = history[-1] - history[-2]
    next_rate = round(max(0.0, history[-1] + delta), 2)

    if delta > 0.05:
        trend = "alza"
    elif delta < -0.05:
        trend = "baja"
    else:
        trend = "estable"

    return {"trend": trend, "next_rate": next_rate}
