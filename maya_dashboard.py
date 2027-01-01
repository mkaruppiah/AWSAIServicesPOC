import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import posture
import threat_data
from agent_operations import router as agent_router

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
REPORT_FILE = BASE_DIR / "maya_security_assessment_report.json"

PAGE_HEADERS = {
    # Only this app's own scripts may run, and no other site may frame the page.
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
    "Cache-Control": "no-cache",
}

app = FastAPI(title="Maya AI Security Operations Center", version="2.1")

# Reject requests that reach the app under another host name (DNS rebinding).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(agent_router)


def load_json(filename, default):
    path = BASE_DIR / filename
    if not path.exists():
        return default
    with open(path, "r", encoding="utf-8-sig") as file:
        return json.load(file)


@app.get("/")
@app.get("/agents")
def dashboard():
    return FileResponse(STATIC_DIR / "index.html", headers=PAGE_HEADERS)


@app.get("/api/report")
def get_report():
    report = load_json(REPORT_FILE.name, None)
    if report is None:
        raise HTTPException(status_code=404, detail="Security report not found")
    return report


@app.get("/api/report/download")
def download_report():
    if not REPORT_FILE.exists():
        raise HTTPException(status_code=404, detail="Security report not found")
    return FileResponse(
        path=REPORT_FILE,
        media_type="application/json",
        filename="Maya_AI_Security_Assessment_Report.json"
    )


@app.get("/api/posture")
def get_posture():
    before = posture.evaluate(load_json("cloud_security_data.json", {}))
    after = posture.evaluate(load_json("cloud_security_data_remediated.json", {}))
    return {
        **posture.summarise(after),
        "classification": "SYNTHETIC LAB VALIDATION",
        "checks": after,
        "before": {**posture.summarise(before), "checks": before},
    }


@app.get("/api/signins")
def get_signins():
    events = load_json("security_logs.json", [])
    return {
        "events": [
            {**event, "intel": threat_data.lookup(event.get("source_ip"))}
            for event in events
        ]
    }


@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "Maya AI Security Operations Center"
    }
