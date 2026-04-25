from sanskar_engine import SanskarEngine

engine = SanskarEngine()

def map_input(data):
    value = data.get("value") or {}

    try:
        temperature = float(value.get("temperature", 0))
    except:
        temperature = 0

    try:
        pollution = float(value.get("aqi", 0))
    except:
        pollution = 0

    return {
        "temperature": temperature,
        "pollution": pollution,
        "trend": float(data.get("trend", 0.5)),
        "zone": [data.get("location", "unknown")]
    }

def run_engine(data):
    try:
        signals = map_input(data)

        output = engine.process(signals)

        # Safety: ensure dict output
        if not isinstance(output, dict):
            return {"status": "ERROR", "reason": "Invalid engine output"}

        # Normalize for NICAI dashboard/API
        return {
            "risk_level": output.get("risk_level", "LOW"),
            "anomaly_type": output.get("anomaly_type", "NORMAL"),
            "explanation": output.get("explanation", "No issue"),
            "temporal_context": output.get("temporal_context"),
            "confidence_score": output.get("confidence_score", 0.5),
            "recommendation_signal": output.get("recommendation_signal", "monitor")
        }

    except Exception as e:
        return {
            "status": "ERROR",
            "reason": str(e)
        }