# MAYA AI Security Operations Center

A local lab that uses Amazon Bedrock agents to analyse security alerts, IP reputation, vulnerabilities, authentication logs and AWS configuration, with a FastAPI dashboard.

All data is **synthetic**. The remediation step edits a local JSON file only. It does not change any AWS resource.

## Requirements

- Python 3.10 or later
- To run the agents: AWS credentials that can call `amazon.nova-micro-v1:0` in `ap-southeast-2`, with `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream`. Agent runs are billed by AWS.

The dashboard and data scripts work without AWS.

## Setup (Windows PowerShell)

Run all commands from the project folder.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Generate the lab data

The data files are not stored in Git. Create them in this order:

```powershell
python create_security_logs.py
python create_vulnerability_db.py
python create_cloud_security_data.py
python remediate_cloud_security.py
python generate_security_report.py
```

## Start the dashboard

```powershell
python -m uvicorn maya_dashboard:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. `/agents` opens the same page at the agent section.

## Run the agents

Use **Run** or **Run all agents** on the dashboard, or run all five from the terminal:

```powershell
python maya_orchestrator.py
```

`bedrock_simple_test.py` is a quick check that Bedrock access works.

## API

| Method | Path | Returns |
|---|---|---|
| GET | `/api/health` | Application status |
| GET | `/api/report` | Assessment report |
| GET | `/api/report/download` | Report as a file |
| GET | `/api/posture` | Cloud checks before and after remediation |
| GET | `/api/signins` | Sign-in events with threat intelligence |
| GET | `/api/agents` | Available agents |
| GET | `/api/agents/history` | Last 100 agent runs |
| POST | `/api/agents/{id}/run` | Runs one agent. Needs the header `X-Maya-Run: 1` |

## Files

| File | Purpose |
|---|---|
| `maya_dashboard.py` | Web app and API |
| `static/` | Dashboard page, styles and script |
| `posture.py` | Cloud checks shared by the app and the command line |
| `threat_data.py` | Synthetic threat intelligence |
| `agent_operations.py` | Agent API and run history |
| `*_agent.py` | Specialist and supervisor agents |
| `maya_orchestrator.py` | Runs the five specialists |
| `create_*.py` | Synthetic data generators |
| `remediate_cloud_security.py`, `verify_cloud_remediation.py` | Simulated remediation and review |
| `security_posture_score.py` | Posture score on the command line |

## Security

- The app has **no sign-in**. Keep it bound to `127.0.0.1`.
- It accepts only the host names `127.0.0.1` and `localhost`, and agent runs need a custom header, so other websites cannot start them from your browser.
- Never commit credentials, `.env` files or real security data.

## Known limitations

- Each agent answers a fixed question. It does not act on what you select in the dashboard.
- `supervisor_agent.py` recommends specialists but does not start them.
- The downloaded report is a snapshot. Run `generate_security_report.py` to update it.
