import json
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException

BASE_DIR = Path(__file__).resolve().parent
HISTORY_FILE = BASE_DIR / "agent_execution_history.json"

router = APIRouter()
run_lock = threading.Lock()

AGENTS = {
    "security_alert": {
        "name": "Security Alert Analyst",
        "script": "security_agent.py"
    },
    "ip_reputation": {
        "name": "IP Reputation Analyst",
        "script": "ip_reputation_agent.py"
    },
    "vulnerability": {
        "name": "Vulnerability Intelligence Analyst",
        "script": "vulnerability_agent.py"
    },
    "log_analysis": {
        "name": "Security Log Analysis Agent",
        "script": "log_analysis_agent.py"
    },
    "cloud_security": {
        "name": "Cloud Security Analyst",
        "script": "cloud_security_agent.py"
    }
}


def read_history():
    if not HISTORY_FILE.exists():
        return []
    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def save_history(history):
    HISTORY_FILE.write_text(
        json.dumps(history[-100:], indent=2),
        encoding="utf-8"
    )


@router.get("/api/agents")
def list_agents():
    return {
        "agents": [
            {
                "id": key,
                "name": value["name"],
                "script": value["script"]
            }
            for key, value in AGENTS.items()
        ]
    }


@router.get("/api/agents/history")
def agent_history():
    return {"history": read_history()}


@router.post("/api/agents/{agent_name}/run")
def run_agent(agent_name: str):
    if agent_name not in AGENTS:
        raise HTTPException(status_code=404, detail="Unknown agent")

    if not run_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Another agent is currently running. Try again later."
        )

    started = time.time()
    agent = AGENTS[agent_name]
    script_path = BASE_DIR / agent["script"]

    try:
        if not script_path.is_file():
            raise HTTPException(
                status_code=404,
                detail=f"Agent script not found: {agent['script']}"
            )

        try:
            result = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                timeout=180,
                shell=False
            )

            status = "SUCCESS" if result.returncode == 0 else "FAILED"
            output = (result.stdout or "")[-12000:]
            error = (result.stderr or "")[-4000:]

        except subprocess.TimeoutExpired as exc:
            status = "TIMEOUT"
            output = str(exc.stdout or "")[-12000:]
            error = "Agent execution exceeded the 180-second timeout."

        duration = round(time.time() - started, 2)

        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agent_id": agent_name,
            "agent_name": agent["name"],
            "status": status,
            "duration_seconds": duration,
            "output": output,
            "error": error
        }

        history = read_history()
        history.append(record)
        save_history(history)

        return record

    finally:
        run_lock.release()
