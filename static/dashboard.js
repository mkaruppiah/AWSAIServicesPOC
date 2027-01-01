"use strict";

// All data is inserted as text, never as HTML.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else node.setAttribute(key, value);
  }
  node.append(...children.filter(child => child !== null && child !== undefined));
  return node;
}

const $ = id => document.getElementById(id);

const LEVELS = {
  CRITICAL: ["critical", "▲"], HIGH: ["serious", "▲"], MEDIUM: ["warning", "◆"], LOW: ["", "●"],
  MALICIOUS: ["critical", "✕"], SUSPICIOUS: ["warning", "◆"], CLEAN: ["good", "✓"], UNKNOWN: ["", "?"],
  SUCCESS: ["good", "✓"], FAILED: ["critical", "✕"], TIMEOUT: ["serious", "◷"],
  PASS: ["good", "✓"], FAIL: ["critical", "✕"],
};

function badge(word, level = word) {
  const [tone, icon] = LEVELS[level] || ["", "●"];
  return el("span", { class: `badge ${tone}` }, el("i", { "aria-hidden": "true" }, icon), word);
}

function emptyRow(columns, text) {
  return el("tr", {}, el("td", { colspan: columns, class: "empty" }, text));
}

async function getJson(url, options) {
  const response = await fetch(url, options);
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.detail || `${url} returned ${response.status}`);
  return body;
}

const state = { vulns: [], severity: "ALL", open: new Set(), posture: null, agents: [], latest: {}, running: null };

// ---- Sign-ins ----------------------------------------------------------
function renderSignins(events) {
  const failed = events.filter(e => e.event_type === "FAILED_LOGIN");
  const total = failed.reduce((sum, e) => sum + e.count, 0);
  const sources = new Set(failed.map(e => e.source_ip)).size;
  $("failed").textContent = events.length ? total : "--";
  $("failedNote").textContent = events.length ? `From ${sources} source IP${sources === 1 ? "" : "s"}` : "No log data";

  const largest = Math.max(1, ...events.map(e => e.count));
  const rows = [...events].sort((a, b) => b.count - a.count).map(e => {
    const bar = el("span", {});
    bar.style.width = `${(e.count / largest) * 100}%`;
    return el("tr", {},
      el("td", {}, e.source_ip),
      el("td", {}, e.username),
      el("td", {}, e.event_type === "FAILED_LOGIN" ? "Failed" : "Successful"),
      el("td", {}, el("div", { class: "attempts" },
        el("span", { class: "inline-bar", "aria-hidden": "true" }, bar), String(e.count))),
      el("td", {}, badge(e.intel.reputation)),
      el("td", { class: "num" }, String(e.intel.risk_score ?? "--")),
      el("td", {}, e.intel.category));
  });
  $("signinRows").replaceChildren(...(rows.length ? rows : [emptyRow(7, "No sign-in events yet.")]));
}

// ---- Vulnerabilities ---------------------------------------------------
function renderVulnSummary() {
  const urgent = state.vulns.filter(v => ["CRITICAL", "HIGH"].includes(v.severity));
  const exposed = urgent.filter(v => v.exposure === "Internet-facing").length;
  $("urgent").textContent = state.vulns.length ? urgent.length : "--";
  $("urgentNote").textContent = state.vulns.length
    ? `Of ${state.vulns.length} findings, ${exposed} urgent and internet-facing`
    : "No vulnerability data";
}

function renderFilters() {
  const options = ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"]
    .filter(s => s === "ALL" || state.vulns.some(v => v.severity === s));
  $("severityFilter").replaceChildren(...options.map(severity => el("button", {
    type: "button",
    class: "ghost",
    "aria-pressed": String(state.severity === severity),
    onclick: () => { state.severity = severity; renderFilters(); renderVulns(); },
  }, severity === "ALL" ? "All" : severity[0] + severity.slice(1).toLowerCase())));
}

function renderVulns() {
  const query = $("search").value.trim().toLowerCase();
  const shown = state.vulns
    .filter(v => state.severity === "ALL" || v.severity === state.severity)
    .filter(v => `${v.id} ${v.asset}`.toLowerCase().includes(query))
    .sort((a, b) => b.cvss - a.cvss);

  const rows = shown.flatMap(v => {
    const open = state.open.has(v.id);
    const row = el("tr", {},
      el("td", {}, el("button", {
        type: "button",
        class: "link",
        "aria-expanded": String(open),
        onclick: () => { open ? state.open.delete(v.id) : state.open.add(v.id); renderVulns(); },
      }, v.id)),
      el("td", {}, badge(v.severity)),
      el("td", { class: "num" }, String(v.cvss)),
      el("td", {}, v.asset),
      el("td", {}, v.exposure));
    if (!open) return [row];
    return [row, el("tr", { class: "detail" }, el("td", { colspan: 5 },
      el("p", {}, v.description || "No description."),
      el("p", {}, `Remediation: ${v.remediation || "Not recorded."}`)))];
  });
  $("vulnRows").replaceChildren(...(rows.length ? rows : [emptyRow(5, "No findings match.")]));
}

// ---- Cloud -------------------------------------------------------------
function renderCloud() {
  const posture = state.posture;
  const has = posture && posture.total > 0;
  $("score").textContent = has ? `${posture.score}%` : "--";
  $("scoreBar").style.width = has ? `${posture.score}%` : "0";
  $("scoreNote").textContent = has
    ? `${posture.passed} of ${posture.total} checks pass (before: ${posture.before.passed} of ${posture.before.total})`
    : "No remediated data";

  const key = c => `${c.resource_id}|${c.control}`;
  const after = new Map((posture?.checks || []).map(c => [key(c), c]));
  const result = c => c
    ? el("span", {}, badge(c.passed ? "Pass" : "Fail", c.passed ? "PASS" : "FAIL"), ` ${c.value}`)
    : "Not run";
  const rows = (posture?.before.checks || [])
    .filter(c => !$("failingOnly").checked || !c.passed)
    .map(c => el("tr", {},
      el("td", {}, c.resource),
      el("td", {}, c.control),
      el("td", {}, result(c)),
      el("td", {}, result(after.get(key(c))))));
  $("cloudRows").replaceChildren(...(rows.length ? rows : [emptyRow(4, "No cloud checks to show.")]));
}

// ---- Agents ------------------------------------------------------------
function renderAgents() {
  const runs = state.agents.map(a => state.latest[a.id]).filter(Boolean);
  const passing = runs.filter(r => r.status === "SUCCESS").length;
  $("agentScore").textContent = runs.length ? `${passing} / ${state.agents.length}` : "--";
  $("agentNote").textContent = runs.length
    ? `${state.agents.length - runs.length} never run`
    : "No runs recorded yet";

  const openCards = new Set([...document.querySelectorAll("#agentCards details[open]")].map(d => d.dataset.agent));

  $("agentCards").replaceChildren(...state.agents.map(agent => {
    const run = state.latest[agent.id];
    const running = state.running === agent.id;
    const status = running ? badge("Running", "TIMEOUT") : run ? badge(run.status) : badge("Never run", "UNKNOWN");
    const when = run
      ? `${new Date(run.timestamp).toLocaleString()}, ${run.duration_seconds}s`
      : agent.script;

    let details = null;
    if (run) {
      details = el("details", { "data-agent": agent.id },
        el("summary", {}, "Last output"),
        run.output ? el("pre", {}, run.output) : null,
        run.error ? el("pre", { class: "error" }, run.error) : null);
      details.open = openCards.has(agent.id);
    }

    const button = el("button", { type: "button", onclick: () => runAgents([agent.id]) }, running ? "Running" : "Run");
    button.disabled = state.running !== null;

    return el("article", { class: "card" },
      el("div", { class: "row" }, el("h3", {}, agent.name), status),
      el("div", { class: "row" }, el("span", { class: "muted" }, when), button),
      details);
  }));
  $("runAll").disabled = state.running !== null;
}

async function runAgents(ids) {
  if (state.running !== null) return;
  const errors = [];
  for (const id of ids) {
    state.running = id;
    renderAgents();
    try {
      state.latest[id] = await getJson(`/api/agents/${encodeURIComponent(id)}/run`,
        { method: "POST", headers: { "X-Maya-Run": "1" } });
    } catch (error) {
      errors.push(`${id}: ${error.message}`);
    }
  }
  state.running = null;
  renderAgents();
  if (errors.length) showNotice(errors.join("\n"));
}

// ---- Loading -----------------------------------------------------------
function showNotice(text) {
  $("notice").textContent = text;
  $("notice").hidden = !text;
}

async function load() {
  $("refresh").disabled = true;
  const urls = ["/api/health", "/api/signins", "/api/report", "/api/posture", "/api/agents", "/api/agents/history"];
  const results = await Promise.allSettled(urls.map(url => getJson(url)));
  const [health, signins, report, posture, agents, history] = results.map(r => r.value);

  $("health").replaceChildren(...badge(health ? "Online" : "Offline", health ? "PASS" : "FAIL").childNodes);
  $("health").className = `badge ${health ? "good" : "critical"}`;

  renderSignins(signins?.events || []);

  state.vulns = Object.entries(report?.vulnerability_records || {}).map(([id, v]) => ({ id, ...v }));
  renderVulnSummary();
  renderFilters();
  renderVulns();

  state.posture = posture || null;
  renderCloud();

  state.agents = agents?.agents || [];
  state.latest = {};
  for (const run of history?.history || []) state.latest[run.agent_id] = run;  // oldest first
  renderAgents();

  const problems = results.filter(r => r.status === "rejected").map(r => r.reason.message);
  if (!signins?.events.length || !report) {
    problems.push("Lab data is missing. Run the create_*.py scripts, then remediate_cloud_security.py and generate_security_report.py, then Refresh.");
  }
  showNotice(problems.join("\n"));

  $("updated").textContent = report
    ? `Report ${new Date(report.generated_at).toLocaleString()}`
    : "No report";
  $("refresh").disabled = false;
}

$("refresh").addEventListener("click", load);
$("search").addEventListener("input", renderVulns);
$("failingOnly").addEventListener("change", renderCloud);
$("runAll").addEventListener("click", () => runAgents(state.agents.map(a => a.id)));

load().then(() => {
  // The old /agents address opens at the agent section.
  if (location.pathname === "/agents") $("agents").scrollIntoView();
});
