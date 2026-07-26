const API_BASE = "";
const SESSION_ID = `crimora-web-${Date.now()}`;

let currentPage = "dashboardPage";
let networkGraph = null;
const chartStore = {};
let allDistrictRecords = [];

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("sessionLabel").textContent = SESSION_ID.slice(-8);
  bindNavigation();
  bindTabs();
  bindChatKeyboard();
  checkBackend();
  loadDashboard();
  loadForecastOptions();
});

function api(path) {
  return `${API_BASE}${path}`;
}

async function fetchJSON(path, options = {}) {
  const response = await fetch(api(path), options);
  if (!response.ok) {
    let detail = `HTTP ${response.status}`;
    try {
      const body = await response.json();
      detail = body.detail || body.message || detail;
    } catch (_) {}
    throw new Error(detail);
  }
  return response.json();
}

function bindNavigation() {
  document.querySelectorAll(".nav-item[data-page]").forEach(button => {
    button.addEventListener("click", () => openPage(button.dataset.page));
  });
}

function openPage(pageId) {
  currentPage = pageId;
  document.querySelectorAll(".page").forEach(page => page.classList.remove("active"));
  document.querySelectorAll(".nav-item[data-page]").forEach(item => item.classList.remove("active"));

  document.getElementById(pageId).classList.add("active");
  document.querySelector(`.nav-item[data-page="${pageId}"]`)?.classList.add("active");

  const titles = {
    dashboardPage: "Intelligence Dashboard",
    chatPage: "AI Crime Assistant",
    investigationPage: "Unified FIR Investigation",
    networkPage: "Criminal Network Analysis",
    forecastPage: "Crime Forecasting",
    reportsPage: "Investigation Reports"
  };
  document.getElementById("pageTitle").textContent = titles[pageId] || "Crimora AI";

  if (pageId === "networkPage" && networkGraph) {
    setTimeout(() => {
      networkGraph.resize();
      networkGraph.fit();
    }, 120);
  }
}

function bindTabs() {
  document.querySelectorAll(".tab").forEach(tab => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach(item => item.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach(panel => panel.classList.remove("active"));
      tab.classList.add("active");
      document.getElementById(tab.dataset.tab).classList.add("active");
    });
  });
}

function bindChatKeyboard() {
  document.getElementById("questionInput").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendQuestion();
    }
  });
}

async function checkBackend() {
  const status = document.getElementById("backendStatus");
  const dot = document.querySelector(".status-dot");
  try {
    await fetchJSON("/api/chat/health");
    status.textContent = "Backend online";
    dot.classList.add("online");
  } catch (error) {
    status.textContent = "Backend unavailable";
    dot.classList.remove("online");
  }
}

function showToast(message) {
  const toast = document.getElementById("toast");
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => toast.classList.remove("show"), 3500);
}

function formatNumber(value) {
  return Number(value || 0).toLocaleString();
}

function safe(value, fallback = "Not available") {
  return value === null || value === undefined || value === "" ? fallback : String(value);
}

function renderChart(id, type, labels, values, extra = {}) {
  if (chartStore[id]) chartStore[id].destroy();
  const element = document.getElementById(id);
  if (!element) return;

  chartStore[id] = new Chart(element, {
    type,
    data: {
      labels,
      datasets: [{
        label: extra.label || "Cases",
        data: values,
        borderWidth: 2,
        tension: .25
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: extra.legend ?? false } },
      indexAxis: extra.indexAxis || "x"
    }
  });
}

async function loadDashboard() {
  try {
    const data = await fetchJSON("/api/analytics/summary");
    document.getElementById("metricTotalCrimes").textContent = formatNumber(data.total_crimes);
    document.getElementById("metricOpenCases").textContent = formatNumber(data.open_cases);
    document.getElementById("metricClosedCases").textContent = formatNumber(data.closed_cases);
    document.getElementById("metricClosureRate").textContent = `${Number(data.closure_rate || 0).toFixed(1)}%`;

    renderChart(
      "crimeTypeChart",
      "bar",
      (data.top_crime_types || []).map(item => item.name),
      (data.top_crime_types || []).map(item => item.count),
      { indexAxis: "y" }
    );

    renderChart(
      "districtChart",
      "bar",
      (data.top_districts || []).map(item => item.name),
      (data.top_districts || []).map(item => item.count)
    );
  } catch (error) {
    showToast(`Dashboard error: ${error.message}`);
  }
}

function addMessage(content, role, sources = []) {
  document.getElementById("welcomeCard")?.remove();
  const messages = document.getElementById("messages");
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;

  if (sources.length) {
    const source = document.createElement("div");
    source.className = "source-list";
    source.textContent = `Sources: ${sources.map(item => item.fir_number).filter(Boolean).join(", ")}`;
    bubble.appendChild(source);
  }

  wrapper.appendChild(bubble);
  messages.appendChild(wrapper);
  messages.scrollTop = messages.scrollHeight;
  return wrapper;
}

function useSuggestion(text) {
  document.getElementById("questionInput").value = text;
  sendQuestion();
}

async function sendQuestion() {
  const input = document.getElementById("questionInput");
  const button = document.getElementById("sendButton");
  const question = input.value.trim();
  if (!question) return;

  addMessage(question, "user");
  input.value = "";
  button.disabled = true;
  button.textContent = "Thinking...";

  const loading = addMessage("Searching linked intelligence and preparing an answer...", "assistant");

  try {
    const data = await fetchJSON("/api/chat/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        language: document.getElementById("chatLanguage").value,
        session_id: SESSION_ID
      })
    });
    loading.remove();
    addMessage(data.answer, "assistant", data.sources || []);
  } catch (error) {
    loading.remove();
    addMessage(`Unable to complete the request: ${error.message}`, "assistant");
  } finally {
    button.disabled = false;
    button.textContent = "Send";
  }
}

function startVoiceInput() {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    showToast("Voice recognition is not supported in this browser.");
    return;
  }
  const recognition = new Recognition();
  recognition.lang = document.getElementById("chatLanguage").value === "kn" ? "kn-IN" : "en-IN";
  recognition.interimResults = false;
  recognition.onresult = event => {
    document.getElementById("questionInput").value = event.results[0][0].transcript;
  };
  recognition.onerror = () => showToast("Voice recognition failed.");
  recognition.start();
}

function metricCard(label, value, subtitle) {
  return `<div class="metric-card"><span>${label}</span><strong>${formatNumber(value)}</strong><small>${subtitle}</small></div>`;
}

async function loadInvestigation() {
  const fir = document.getElementById("firInput").value.trim();
  if (!fir) return showToast("Enter an FIR number.");

  try {
    const [investigation, risk] = await Promise.all([
      fetchJSON(`/api/investigation/fir/${encodeURIComponent(fir)}`),
      fetchJSON(`/api/risk-alerts/fir/${encodeURIComponent(fir)}`).catch(() => null)
    ]);

    const summary = investigation.summary || {};
    document.getElementById("investigationSummary").innerHTML = [
      metricCard("Victims", summary.victims, "Linked victim records"),
      metricCard("Timeline", summary.timeline_events, "Investigation events"),
      metricCard("Vehicles", summary.vehicles, "Linked vehicles"),
      metricCard("CCTV", summary.cctv_records, "Evidence records")
    ].join("");

    renderRiskAlert(risk);
    renderTimeline(investigation.timeline || []);
    renderTable("vehiclesTab", investigation.vehicles || [], [
      ["vehicle_id", "Vehicle ID"], ["registration_number", "Registration"], ["manufacturer", "Manufacturer"],
      ["model", "Model"], ["owner_name", "Owner"], ["vehicle_status", "Status"], ["involvement_type", "Involvement"]
    ]);
    renderTable("cctvTab", investigation.cctv || [], [
      ["cctv_id", "CCTV ID"], ["camera_location", "Location"], ["captured_at", "Captured"],
      ["detection_type", "Detection"], ["confidence_score", "Confidence"], ["evidence_status", "Status"],
      ["footage_path", "Footage Path"]
    ]);
    renderTable("transactionsTab", investigation.transactions || [], [
      ["transaction_id", "Transaction"], ["transaction_time", "Time"], ["sender_name", "Sender"],
      ["receiver_name", "Receiver"], ["amount", "Amount"], ["risk_level", "Risk"], ["is_suspicious", "Suspicious"]
    ]);
    renderTable("cdrTab", investigation.call_detail_records || [], [
      ["call_id", "Call ID"], ["call_time", "Time"], ["caller_number", "Caller"],
      ["receiver_number", "Receiver"], ["duration_seconds", "Duration"], ["risk_level", "Risk"], ["is_suspicious", "Suspicious"]
    ]);
    renderTable("victimsTab", investigation.victims || [], [
      ["victim_id", "Victim ID"], ["victim_name", "Name"], ["age", "Age"], ["gender", "Gender"],
      ["injury_level", "Injury"], ["victim_status", "Status"], ["support_status", "Support"]
    ]);

    document.getElementById("reportFirInput").value = fir;
    document.getElementById("networkFirInput").value = fir;
    showToast(`Investigation loaded for ${fir}`);
  } catch (error) {
    showToast(`Investigation error: ${error.message}`);
  }
}

function renderRiskAlert(risk) {
  const box = document.getElementById("riskAlertBox");
  if (!risk) {
    box.innerHTML = '<div class="empty-state">No risk alert available.</div>';
    return;
  }
  const level = String(risk.alert_level || "Low").toLowerCase();
  box.innerHTML = `
    <div class="risk-banner ${level}">
      <h4>${safe(risk.alert_level)} Risk — ${safe(risk.risk_score, 0)}/100</h4>
      <strong>Indicators</strong>
      <ul>${(risk.alert_reasons || []).map(item => `<li>${safe(item)}</li>`).join("")}</ul>
      <strong>Recommended actions</strong>
      <ul>${(risk.recommended_actions || []).map(item => `<li>${safe(item)}</li>`).join("")}</ul>
    </div>`;
}

function renderTimeline(records) {
  const box = document.getElementById("timelineBox");
  if (!records.length) {
    box.innerHTML = '<div class="empty-state">No timeline events found.</div>';
    return;
  }
  box.innerHTML = records.map(item => `
    <div class="list-item">
      <h5>${safe(item.sequence_number)}. ${safe(item.event_name)}</h5>
      <p>${safe(item.event_date)} · ${safe(item.event_status)}</p>
      <p>Officer: ${safe(item.assigned_officer)}</p>
    </div>`).join("");
}

function renderTable(containerId, records, columns) {
  const container = document.getElementById(containerId);
  if (!records.length) {
    container.innerHTML = '<div class="empty-state">No linked records found.</div>';
    return;
  }
  container.innerHTML = `
    <div class="data-table-wrap">
      <table class="data-table">
        <thead><tr>${columns.map(([, label]) => `<th>${label}</th>`).join("")}</tr></thead>
        <tbody>
          ${records.map(record => `
            <tr>${columns.map(([key]) => `<td>${safe(record[key])}</td>`).join("")}</tr>
          `).join("")}
        </tbody>
      </table>
    </div>`;
}

function downloadInvestigationReport() {
  const fir = document.getElementById("firInput").value.trim();
  if (!fir) return showToast("Enter an FIR number.");
  window.open(api(`/api/reports/investigation/${encodeURIComponent(fir)}`), "_blank");
}

function downloadReportFromPage() {
  const fir = document.getElementById("reportFirInput").value.trim();
  if (!fir) return showToast("Enter an FIR number.");
  window.open(api(`/api/reports/investigation/${encodeURIComponent(fir)}`), "_blank");
}

async function loadNetwork() {
  const fir = document.getElementById("networkFirInput").value.trim();
  if (!fir) return showToast("Enter an FIR number.");

  try {
    const data = await fetchJSON(`/api/network/fir/${encodeURIComponent(fir)}`);
    renderNetwork(data);
  } catch (error) {
    showToast(`Network error: ${error.message}`);
  }
}

function renderNetwork(data) {
  const nodes = (data.nodes || []).map(node => ({ data: node }));
  const edges = (data.edges || []).map((edge, index) => ({
    data: {
      id: `edge-${index}`,
      source: edge.source,
      target: edge.target,
      relationship: edge.relationship || edge.relation || "linked"
    }
  }));

  if (networkGraph) networkGraph.destroy();

  networkGraph = cytoscape({
    container: document.getElementById("networkGraph"),
    elements: [...nodes, ...edges],
    style: [
      { selector: "node", style: {
        "label": "data(label)", "font-size": "9px", "color": "#fff",
        "text-outline-width": 2, "text-outline-color": "#07101d",
        "background-color": "#71849a", "width": 38, "height": 38
      }},
      { selector: 'node[type = "fir"]', style: { "background-color": "#2f8cff", "shape": "round-rectangle", "width": 78 }},
      { selector: 'node[type = "victim"]', style: { "background-color": "#f59e0b" }},
      { selector: 'node[type = "vehicle"]', style: { "background-color": "#00b7a5", "shape": "round-rectangle" }},
      { selector: 'node[type = "person"]', style: { "background-color": "#ef4444" }},
      { selector: 'node[type = "phone"]', style: { "background-color": "#8b5cf6", "shape": "diamond" }},
      { selector: 'node[type = "bank_account"]', style: { "background-color": "#10b981", "shape": "hexagon" }},
      { selector: 'node[type = "transaction"]', style: { "background-color": "#ec4899", "shape": "triangle" }},
      { selector: 'node[type = "cctv"]', style: { "background-color": "#eab308", "shape": "rectangle" }},
      { selector: "edge", style: {
        "line-color": "#425a75", "target-arrow-color": "#425a75",
        "target-arrow-shape": "triangle", "curve-style": "bezier", "width": 1.5
      }}
    ],
    layout: { name: "cose", animate: true, padding: 34, nodeRepulsion: 9000, idealEdgeLength: 100 }
  });

  networkGraph.on("tap", "node", event => {
    const node = event.target.data();
    document.getElementById("nodeDetails").innerHTML = `
      <h4>${safe(node.label)}</h4>
      ${Object.entries(node).filter(([key]) => !["id", "label"].includes(key))
        .map(([key, value]) => `<p><b>${key.replaceAll("_", " ")}:</b> ${safe(value)}</p>`).join("")}`;
  });

  const summary = data.summary || {};
  document.getElementById("networkSummary").innerHTML = `
    <div class="list-item"><h5>Total nodes</h5><p>${formatNumber(summary.total_nodes)}</p></div>
    <div class="list-item"><h5>Total relationships</h5><p>${formatNumber(summary.total_edges)}</p></div>
    <div class="list-item"><h5>Suspicious transactions</h5><p>${formatNumber(summary.suspicious_transactions)}</p></div>
    <div class="list-item"><h5>Suspicious calls</h5><p>${formatNumber(summary.suspicious_calls)}</p></div>`;
}

async function loadForecastOptions() {
  try {
    const data = await fetchJSON("/api/forecast/districts");
    allDistrictRecords = data.records || [];
    const stateSelect = document.getElementById("forecastState");
    const states = [...new Set(allDistrictRecords.map(item => item.state))].sort();
    stateSelect.innerHTML = states.map(state => `<option value="${state}">${state}</option>`).join("");
    if (states.includes("KARNATAKA")) stateSelect.value = "KARNATAKA";
    loadDistrictOptions();
  } catch (error) {
    showToast(`Forecast options error: ${error.message}`);
  }
}

function loadDistrictOptions() {
  const state = document.getElementById("forecastState").value;
  const districtSelect = document.getElementById("forecastDistrict");
  const districts = allDistrictRecords
    .filter(item => item.state === state)
    .map(item => item.district)
    .sort();
  districtSelect.innerHTML = districts.map(district => `<option value="${district}">${district}</option>`).join("");
  const preferred = districts.find(item => item.includes("BANGALORE"));
  if (preferred) districtSelect.value = preferred;
}

async function runForecast() {
  const state = document.getElementById("forecastState").value;
  const district = document.getElementById("forecastDistrict").value;
  const year = document.getElementById("forecastYear").value;

  if (!state || !district || !year) return showToast("Choose state, district and year.");

  try {
    const params = new URLSearchParams({ state, district, target_year: year });
    const data = await fetchJSON(`/api/forecast/district?${params.toString()}`);

    document.getElementById("forecastMetrics").innerHTML = [
      metricCard("Latest Year", data.latest_available_year, "Historical NCRB data"),
      metricCard("Latest Crimes", data.latest_total_ipc_crimes, "Recorded total IPC crimes"),
      metricCard("Predicted Crimes", data.predicted_total_ipc_crimes, `Forecast for ${data.target_year}`),
      metricCard("Change", `${Number(data.percentage_change || 0).toFixed(1)}%`, data.trend)
    ].join("");

    const history = data.historical_records || [];
    renderChart(
      "forecastHistoryChart",
      "line",
      history.map(item => item.year),
      history.map(item => item.total_ipc_crimes),
      { label: "Total IPC Crimes", legend: true }
    );

    document.getElementById("forecastSummary").innerHTML = `
      <div class="list-item"><h5>District</h5><p>${safe(data.district)}, ${safe(data.state)}</p></div>
      <div class="list-item"><h5>Trend</h5><p>${safe(data.trend)}</p></div>
      <div class="list-item"><h5>Risk Level</h5><p>${safe(data.risk_level)}</p></div>
      <div class="list-item"><h5>Predicted Change</h5><p>${safe(data.predicted_change)} (${safe(data.percentage_change)}%)</p></div>
      <div class="list-item"><h5>Model Notice</h5><p>${safe(data.warning)}</p></div>`;
  } catch (error) {
    showToast(`Forecast error: ${error.message}`);
  }
}

function refreshCurrentPage() {
  if (currentPage === "dashboardPage") loadDashboard();
  else if (currentPage === "investigationPage") loadInvestigation();
  else if (currentPage === "networkPage") loadNetwork();
  else if (currentPage === "forecastPage") runForecast();
  else checkBackend();
}
