import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(
    title="Maya AI Security Operations Center",
    version="2.0"
)

BASE_DIR = Path(__file__).resolve().parent

def load_json(filename):
    path = BASE_DIR / filename
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Maya AI | Security Operations Center</title>
<style>
* { box-sizing: border-box; }
body {
    margin: 0;
    background: #0b1220;
    color: #e5edf7;
    font-family: Arial, sans-serif;
}
header {
    padding: 22px 30px;
    background: #111c2e;
    border-bottom: 1px solid #26364b;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.brand { font-size: 23px; font-weight: bold; color: #36d6bd; }
.subtitle { color: #91a4ba; font-size: 12px; margin-top: 6px; }
.status { color: #36d6bd; font-size: 13px; }
nav {
    background: #101a2a;
    padding: 13px 30px;
    color: #9db0c7;
    font-size: 13px;
    border-bottom: 1px solid #26364b;
}
main { padding: 25px 30px; max-width: 1500px; margin: auto; }
h2 { font-size: 17px; margin: 26px 0 15px; }
.grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 15px;
}
.two { grid-template-columns: repeat(2, 1fr); }
.card {
    background: #152238;
    border: 1px solid #263a55;
    padding: 19px;
    border-radius: 9px;
}
.label { color: #9db0c7; font-size: 12px; }
.metric { font-size: 30px; font-weight: bold; margin-top: 12px; }
.green { color: #38d6ae; }
.red { color: #ff737d; }
.orange { color: #ffbd69; }
.blue { color: #70b7ff; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td {
    padding: 13px 10px;
    text-align: left;
    border-bottom: 1px solid #293b52;
}
th { color: #9db0c7; font-weight: normal; }
.badge {
    padding: 5px 9px;
    border-radius: 5px;
    background: #173c36;
    color: #55e0b8;
    font-size: 11px;
}
.badge.red { background: #49252d; color: #ff8992; }
.badge.orange { background: #49351e; color: #ffca7b; }
.progress {
    height: 9px;
    background: #26364b;
    border-radius: 8px;
    overflow: hidden;
    margin-top: 13px;
}
.bar { height: 100%; background: #36d6bd; }
button {
    background: #087e76;
    color: white;
    border: 0;
    padding: 11px 17px;
    border-radius: 5px;
    cursor: pointer;
}
button:hover { background: #0b9b8e; }
pre {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    color: #a9c4df;
    font-size: 12px;
}
footer {
    color: #8195ad;
    font-size: 11px;
    padding: 25px 30px;
    border-top: 1px solid #26364b;
    margin-top: 30px;
}
@media(max-width:850px) {
    .grid, .two { grid-template-columns: repeat(2, 1fr); }
}
@media(max-width:550px) {
    .grid, .two { grid-template-columns: 1fr; }
    header { padding: 18px; }
    main { padding: 18px; }
}
</style>
</head>
<body>

<header>
 <div>
  <div class="brand">MAYA AI | SECURITY OPERATIONS CENTER</div>
  <div class="subtitle">Enterprise Multi-Agent Cybersecurity Platform</div>
 </div>
 <div class="status">● LOCAL LAB ONLINE</div>
</header>

<nav>OVERVIEW &nbsp; / &nbsp; THREAT INTELLIGENCE &nbsp; / &nbsp;
VULNERABILITY MANAGEMENT &nbsp; / &nbsp; CLOUD SECURITY &nbsp; / &nbsp; AGENTS</nav>

<main>
 <h2>Executive Security Overview</h2>
 <div class="grid">
  <div class="card">
   <div class="label">FAILED LOGIN ATTEMPTS</div>
   <div class="metric orange" id="failed">--</div>
   <div class="label">Synthetic authentication events</div>
  </div>
  <div class="card">
   <div class="label">SUCCESSFUL LOGINS</div>
   <div class="metric blue" id="successful">--</div>
   <div class="label">Synthetic authentication events</div>
  </div>
  <div class="card">
   <div class="label">VULNERABILITY RECORDS</div>
   <div class="metric red" id="vulnCount">--</div>
   <div class="label">Synthetic CVE records</div>
  </div>
  <div class="card">
   <div class="label">CLOUD RESOURCES</div>
   <div class="metric green" id="resourceCount">--</div>
   <div class="label">Synthetic AWS resources</div>
  </div>
 </div>

 <h2>Security Intelligence</h2>
 <div class="grid two">
  <div class="card">
   <div class="label">THREAT INTELLIGENCE — SYNTHETIC TEST RECORD</div>
   <div class="metric red">95 / 100</div>
   <p>IP: 198.51.100.20</p>
   <p>Classification: MALICIOUS (synthetic dataset)</p>
   <span class="badge red">SIMULATED HIGH RISK</span>
  </div>
  <div class="card">
   <div class="label">CLOUD SECURITY POSTURE</div>
   <div class="metric green" id="posture">--</div>
   <div class="label">Six local remediation validation checks</div>
   <div class="progress"><div class="bar" id="postureBar" style="width:0%"></div></div>
   <p id="postureText">Loading validation results...</p>
  </div>
 </div>

 <h2>Vulnerability Management</h2>
 <div class="card">
  <table>
   <thead><tr><th>Vulnerability</th><th>Severity</th><th>CVSS</th><th>Asset</th><th>Exposure</th></tr></thead>
   <tbody id="vulnerabilityRows"></tbody>
  </table>
 </div>

 <h2>Cloud Security Remediation</h2>
 <div class="card">
  <table>
   <thead><tr><th>Resource</th><th>Security control</th><th>Before</th><th>After</th><th>Status</th></tr></thead>
   <tbody id="cloudRows"></tbody>
  </table>
 </div>

 <h2>Specialist Agent Operations</h2>
 <div class="card">
  <table>
   <thead><tr><th>Specialist</th><th>Execution status</th></tr></thead>
   <tbody id="agentRows"></tbody>
  </table>
 </div>

 <h2>Consolidated Security Report</h2>
 <div class="card">
  <button onclick="loadDashboard()">Refresh Security Data</button>
  <button onclick="window.open('/api/report','_blank')">View JSON Report</button>
  <p id="updated" class="label"></p>
  <pre id="error"></pre>
 </div>
</main>

<footer>
 MAYA AI SECURITY OPERATIONS CENTER | MRDJ |
 Synthetic security lab environment. No production AWS changes.
</footer>

<script>
async function loadDashboard() {
 try {
  const response = await fetch('/api/report');
  if (!response.ok) throw new Error('Report API returned ' + response.status);
  const d = await response.json();

  document.getElementById('failed').textContent =
    d.authentication_findings.failed_login_attempts;
  document.getElementById('successful').textContent =
    d.authentication_findings.successful_login_attempts;

  const vulns = Object.entries(d.vulnerability_records || {});
  document.getElementById('vulnCount').textContent = vulns.length;

  document.getElementById('resourceCount').textContent =
    (d.cloud_security_after.resources || []).length;

  document.getElementById('vulnerabilityRows').innerHTML = vulns.map(([id,v]) => {
    const severity = v.severity || 'UNKNOWN';
    const cls = severity === 'CRITICAL' ? 'red' :
                severity === 'HIGH' ? 'orange' : '';
    return `<tr><td>${id}</td><td><span class="badge ${cls}">${severity}</span></td>
    <td>${v.cvss}</td><td>${v.asset}</td><td>${v.exposure}</td></tr>`;
  }).join('');

  const before = d.cloud_security_before.resources || [];
  const after = d.cloud_security_after.resources || [];
  const afterMap = Object.fromEntries(after.map(x => [x.resource_id, x]));
  const rows = [];

  for (const b of before) {
    const a = afterMap[b.resource_id] || {};
    if (b.resource_type === 'S3_BUCKET') {
      rows.push([b.name,'Public access',String(b.public_access),String(a.public_access),a.remediation_status]);
      rows.push([b.name,'Encryption',String(b.encryption),String(a.encryption),a.remediation_status]);
    } else if (b.resource_type === 'SECURITY_GROUP') {
      rows.push([b.name,'SSH exposure','0.0.0.0/0',
        (a.inbound_rules || []).filter(r => r.port === 22).map(r => r.source).join(', '),
        a.remediation_status]);
    } else if (b.resource_type === 'IAM_ROLE') {
      rows.push([b.name,'IAM policy',b.policy,a.policy,a.remediation_status]);
    } else if (b.resource_type === 'CLOUDTRAIL') {
      rows.push([b.name,'Logging',String(b.enabled),String(a.enabled),a.remediation_status]);
    }
  }

  document.getElementById('cloudRows').innerHTML = rows.map(r =>
    `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td>
    <td>${r[3]}</td><td><span class="badge">${r[4] || 'UNKNOWN'}</span></td></tr>`
  ).join('');

  const agents = d.specialist_execution || {};
  document.getElementById('agentRows').innerHTML =
    Object.entries(agents).map(([name,status]) =>
      `<tr><td>${name.replaceAll('_',' ').toUpperCase()}</td>
      <td><span class="badge">${status}</span></td></tr>`
    ).join('');

  const scoreResponse = await fetch('/api/posture');
  const score = await scoreResponse.json();
  document.getElementById('posture').textContent = score.score + ' / 100';
  document.getElementById('postureBar').style.width = score.score + '%';
  document.getElementById('postureText').textContent =
    score.passed + ' of ' + score.total + ' controls passed';

  document.getElementById('updated').textContent =
    'Report generated: ' + d.generated_at;
  document.getElementById('error').textContent =
    'DATA CLASSIFICATION: ' + d.data_classification;
 } catch (e) {
  document.getElementById('error').textContent = 'Dashboard error: ' + e.message;
 }
}
loadDashboard();
</script>
</body>
</html>
    """

@app.get("/api/report")
def get_report():
    report = load_json("maya_security_assessment_report.json")
    if not report:
        return {"error": "Security report not found"}
    return report

@app.get("/api/posture")
def get_posture():
    data = load_json("cloud_security_data_remediated.json")
    checks = []

    for resource in data.get("resources", []):
        kind = resource.get("resource_type")

        if kind == "S3_BUCKET":
            checks.append(not resource.get("public_access", True))
            checks.append(resource.get("encryption", False))

        elif kind == "SECURITY_GROUP":
            ssh = [r for r in resource.get("inbound_rules", [])
                   if r.get("port") == 22]
            checks.append(bool(ssh) and all(
                r.get("source") != "0.0.0.0/0" for r in ssh
            ))

        elif kind == "IAM_ROLE":
            checks.append(
                resource.get("policy") != "AdministratorAccess"
            )

        elif kind == "CLOUDTRAIL":
            checks.append(resource.get("enabled", False))
            checks.append(resource.get("log_encryption", False))

    total = len(checks)
    passed = sum(checks)
    score = round(passed / total * 100, 1) if total else 0

    return {
        "score": score,
        "passed": passed,
        "total": total,
        "classification": "SYNTHETIC LAB VALIDATION"
    }

@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "application": "Maya AI Security Operations Center"
    }


# MAYA_REPORT_DOWNLOAD_ENDPOINT
from fastapi.responses import FileResponse
from pathlib import Path

@app.get("/api/report/download")
def download_report():
    report_path = Path(__file__).parent / "maya_security_assessment_report.json"

    if not report_path.exists():
        return {"error": "Security report not found"}

    return FileResponse(
        path=str(report_path),
        media_type="application/json",
        filename="Maya_AI_Security_Assessment_Report.json"
    )


# MAYA_AGENT_OPERATIONS_ROUTER
from agent_operations import router as agent_router
app.include_router(agent_router)

# MAYA_INTERACTIVE_AGENT_CONSOLE
from fastapi.responses import HTMLResponse

@app.get("/agents", response_class=HTMLResponse)
def interactive_agent_console():
    return """
<!DOCTYPE html>
<html>
<head>
<title>MAYA AI - SOC Agent Console</title>
<style>
body {
    background:#101820;
    color:#e8edf2;
    font-family:Arial,sans-serif;
    margin:35px;
}
h1 {color:#55c8ff;}
.card {
    background:#1c2935;
    border:1px solid #34495e;
    border-radius:10px;
    padding:18px;
    margin:15px 0;
}
button {
    background:#087fba;
    color:white;
    border:0;
    padding:10px 18px;
    border-radius:5px;
    cursor:pointer;
}
button:disabled {opacity:.5;cursor:wait;}
.status {font-weight:bold;margin-left:12px;}
pre {
    background:#080d12;
    color:#b9e6c9;
    padding:15px;
    white-space:pre-wrap;
    overflow-wrap:anywhere;
    max-height:350px;
    overflow:auto;
}
a {color:#55c8ff;}
</style>
</head>
<body>
<h1>MAYA AI | SOC AGENT OPERATIONS</h1>
<p>Local AI Security Operations Center - Agent Execution Console</p>
<p><a href="/">Back to Main Dashboard</a></p>
<div id="agents">Loading specialist agents...</div>

<script>
async function loadAgents() {
    const container = document.getElementById("agents");
    try {
        const response = await fetch("/api/agents");
        if (!response.ok) throw new Error("Could not load agents");
        const data = await response.json();
        container.replaceChildren();

        data.agents.forEach(agent => {
            const card = document.createElement("div");
            card.className = "card";

            const title = document.createElement("h2");
            title.textContent = agent.name;

            const script = document.createElement("p");
            script.textContent = "Script: " + agent.script;

            const button = document.createElement("button");
            button.textContent = "RUN AGENT";

            const status = document.createElement("span");
            status.className = "status";
            status.textContent = "READY";

            const output = document.createElement("pre");
            output.textContent = "Agent has not been executed yet.";

            button.onclick = async () => {
                button.disabled = true;
                status.textContent = "RUNNING...";
                output.textContent = "Agent execution in progress. Please wait.";

                try {
                    const result = await fetch(
                        "/api/agents/" + encodeURIComponent(agent.id) + "/run",
                        {method:"POST"}
                    );

                    const record = await result.json();

                    if (!result.ok) {
                        throw new Error(record.detail || "Agent execution failed");
                    }

                    status.textContent = record.status;
                    output.textContent =
                        "Agent: " + record.agent_name +
                        "\nStatus: " + record.status +
                        "\nDuration: " + record.duration_seconds + " seconds" +
                        "\n\nOUTPUT:\n" + (record.output || "No output") +
                        "\n\nERROR:\n" + (record.error || "None");

                } catch (error) {
                    status.textContent = "ERROR";
                    output.textContent = error.message;
                } finally {
                    button.disabled = false;
                }
            };

            card.append(title, script, button, status, output);
            container.appendChild(card);
        });
    } catch (error) {
        container.textContent = "Error loading agents: " + error.message;
    }
}
loadAgents();
</script>
</body>
</html>
"""

