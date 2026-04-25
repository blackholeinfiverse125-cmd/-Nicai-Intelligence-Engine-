print("🔥🔥 THIS IS THE REAL MAIN.PY LOADED 🔥🔥")
from integration_adapter import run_engine
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi import Request
from fastapi.templating import Jinja2Templates
from datetime import datetime, UTC
import json

#this is Fake validation
'''def validate_signal(signal):
    return {
        "status": "SUCCESS",
        "signal_id": "test_id",
        "confidence_score": 0.9,
        "trace_id": "trace_123"
    }'''
#using real validation output
def validate_signal(signal):

    # Required fields
    if not signal.get("signal_id"):
        return {"status": "ERROR", "reason": "Missing signal_id"}

    if not signal.get("timestamp"):
        return {"status": "ERROR", "reason": "Missing timestamp"}

    # Ignore rejected signals
    if signal.get("status") == "REJECT":
        return None
    # MUST HAVE value
    value = signal.get("value")

    if value is None:
        return {"status": "ERROR", "reason": "Missing value"}

    # MUST HAVE location
    if not signal.get("location") and not signal.get("city"):
        return {"status": "ERROR", "reason": "Missing location"}
    

    
    

    # Return structured validated input
    result = {
        "signal_id": signal.get("signal_id"),
        "status": "VALID",
        "confidence_score": signal.get("confidence_score", 0.5),
        "trace_id": signal.get("trace_id", "trace_auto"),
        "reason": signal.get("reason", ""),
        "value": signal.get("value"),
        "timestamp": signal.get("timestamp"),
        "location": signal.get("location", signal.get("city", "unknown")),
        "signal_type": signal.get("signal_type", "environment")
    }

    print("✅ VALIDATED:", result)

    return result
from samachar_input_adapter import load_data, convert_to_signals
from error_handler import error_response, validate_basic_input


app = FastAPI()

templates = Jinja2Templates(directory="templates")

@app.get("/test")
def test():
    print("🔥 TEST ROUTE HIT")
    return {"msg": "working"}
# -----------------------------
#  STANDARD LOGGING (SAFE)
# -----------------------------
def log_data(filename, log_type, data):
    
    try:
        log_entry = {
            "trace_id": data.get("trace_id", "N/A"),
            "timestamp": datetime.now(UTC).isoformat(),
            "type": log_type,
            "data": data
        }
        with open(f"logs/{filename}", "a") as f:
            f.write(json.dumps(log_entry) + "\n")
    except:
        pass


# -----------------------------
# 1️ VALIDATION API
# -----------------------------
@app.post("/validate")
def validate(signal: dict):
    print("validation done")

    try:
        if not isinstance(signal, dict) or not signal:
            return error_response("Invalid or empty input")

        validation = validate_signal(signal)

        # REJECT case
        if validation is None:
            return {"status": "IGNORED"}

        # ERROR case
        if validation.get("status") == "ERROR":
            return validation

        # SAFE LOGGING
        log_data("validation_logs.json", "VALIDATION", validation)

        return validation

    except Exception as e:
        return error_response(str(e))


# -----------------------------
# 2️ PIPELINE API
# -----------------------------
@app.post("/pipeline")
def run_pipeline(signal: dict):
    print("pipelineran ucc")
    try:
        if not isinstance(signal, dict) or not signal:
            return error_response("Invalid or empty input")

        validation = validate_signal(signal)
        
        if validation is None:
            return {"status": "IGNORED"}

        if validation.get("status") == "ERROR":
            return validation
        
        if validation.get("status") not in ["ALLOW", "FLAG"]:
            return {"status": "IGNORED"}

        print("PIPELINE FLOW → Validation completed for:", validation.get("signal_id"))

        analytics = run_engine(signal)
    

        if isinstance(analytics, dict) and analytics.get("status") == "ERROR":
            return analytics

        return {
            "signal_id": validation.get("signal_id"),
            "trace_id": validation.get("trace_id"),
            "risk_level": analytics.get("risk_level"),
            "anomaly_type": analytics.get("anomaly_type"),
            "explanation": analytics.get("explanation"),
            "temporal_context": analytics.get("temporal_context"),
            "spatial_context": analytics.get("spatial_context"),
            "confidence": analytics.get("confidence_score"),
            "recommendation_signal": analytics.get("recommendation_signal")
            }

    except Exception as e:
        return error_response(str(e))


# -----------------------------
# 3️ NICAI FINAL API
# -----------------------------
@app.post("/nicai/evaluate")
def evaluate_signal(signal: dict):
    print("NICAI")
    try:
        if not isinstance(signal, dict) or not signal:
            return error_response("Invalid or empty input")

        validation = validate_signal(signal)

        print("==== VALIDATION DEBUG ====")
        print(validation)
        print("==========================")
        print("VALIDATION OUTPUT:", validation)
        if validation is None:
            return {"status": "IGNORED"}

        if validation.get("status") == "ERROR":
            return validation
        
        print("FORCING PIPELINE PASS")

        # force VALID if structure is correct
        if not isinstance(validation, dict):
            return {"status": "IGNORED"}
        


        analytics = run_engine(signal)
    

        if isinstance(analytics, dict) and analytics.get("status") == "ERROR":
            return analytics

        #  TANTRA COMPLIANT
        
        output = {
            "signal_id": validation.get("signal_id"),
            "trace_id": validation.get("trace_id"),

            "risk_level": analytics.get("risk_level"),
            "anomaly_type": analytics.get("anomaly_type"),
            "explanation": analytics.get("explanation"),

            "temporal_context": analytics.get("temporal_context"),
            "spatial_context": analytics.get("spatial_context"),

            "confidence": analytics.get("confidence_score"),

            "recommendation_signal": analytics.get("recommendation_signal")
        }

        log_data("anomaly_logs.json", "ANALYSIS", output)

        return output

    except Exception as e:
        return error_response(str(e))

class analyze_patterns:
    def __init__(self, results=None):
        self.results = results

    def some_method(self, *args, **kwargs):
        raise NotImplementedError


# -----------------------------
# 4 BATCH RUN
# -----------------------------
@app.get("/run")
def run_full_pipeline():
    print("run")
    try:
        weather, aqi = load_data()
        if weather is None or aqi is None:
            return {"status": "ERROR", "reason": "Data loading failed"}

        signals = convert_to_signals(weather, aqi)

        error = validate_basic_input(signals)
        if error:
            return error

        results = []

        for signal in signals[:50]:

            validation = validate_signal(signal)

            if validation is None:
                continue
            
            if validation.get("status") == "ERROR":
                continue

            

            analytics = run_engine(signal)
    
            if isinstance(analytics, dict) and analytics.get("status") == "ERROR":
                continue

           

            output = {
                "signal_id": str(signal.get("signal_id")),
                
                "trace_id": str(validation.get("trace_id")),
                
                "risk_level": str(analytics.get("risk_level", "LOW")),
                "anomaly_type": str(analytics.get("anomaly_type", "NORMAL")),
                "explanation": str(analytics.get("explanation", "No issue")),
                "temporal_context": analytics.get("temporal_context"),
                "spatial_context": analytics.get("spatial_context"),

                "confidence": analytics.get("confidence_score"),
                "recommendation_signal": analytics.get("recommendation_signal")

                
            }

            results.append(output)

            log_data("anomaly_logs.json", "ANALYSIS", output)

        summary = analyze_patterns(results)

        log_data("pattern_logs.json", "PATTERN", summary)

        return {
            "total_processed": len(results),
            "summary": summary,
            "data": results
        }

    except Exception as e:
        return error_response(str(e))


# -----------------------------
# 5️ DASHBOARD ( FINAL FIX)
# -----------------------------

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):

    print(" DASHBOARD HIT")

    try:
        weather, aqi = load_data()
        print("DATA LOADED")

        signals = convert_to_signals(weather, aqi)
        print("SIGNALS COUNT:", len(signals))

        results = []

        for signal in signals[:20]:
            print("LOOP HIT")

            validation = validate_signal(signal)
            print("VALIDATION:", validation)

            if validation.get("status") != "VALID":
                continue

            analytics = run_engine(validation)
            print("ANALYTICS:", analytics)

            if isinstance(analytics, dict) and analytics.get("status") == "ERROR":
                continue

            results.append({
                "signal_id": signal.get("signal_id"),
                "risk_level": analytics.get("risk_level"),
                "anomaly_type": analytics.get("anomaly_type"),
                "explanation": analytics.get("explanation"),
                "recommendation_signal": analytics.get("recommendation_signal"),
                "trace_id": validation.get("trace_id")
            })

        print("FINAL RESULTS:", results)

        return templates.TemplateResponse("dashboard.html", {
            "request": request,
            "data": results
        })

    except Exception as e:
        import traceback
        traceback.print_exc()

        return HTMLResponse(f"<h1>ERROR: {str(e)}</h1>")


# -----------------------------
# 6️ ACTION ROUTER (SAFE)
# -----------------------------
@app.post("/action")
def trigger_action(data: dict):

    try:
        if not isinstance(data, dict) or not data:
            return error_response("Invalid or empty input")

        action_payload = {
            "trace_id": data.get("trace_id"),
            "action_type": data.get("action_type", "monitor"),
            "target_role": data.get("target_role", "authority"),
            "timestamp": datetime.now(UTC).isoformat(),
            "context": data.get("context", {})
        }

        log_data("action_logs.json", "ACTION", action_payload)

        return {
            "status": "SUCCESS",
            "action": action_payload
        }

    except Exception as e:
        return error_response(str(e))
