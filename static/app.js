const form = document.getElementById("scanForm");
const scanButton = document.getElementById("scanButton");
const buttonText = document.getElementById("buttonText");
const errorBox = document.getElementById("errorBox");
const timeout = document.getElementById("timeout");
const timeoutValue = document.getElementById("timeoutValue");
const resultsBody = document.getElementById("resultsBody");
const exportButton = document.getElementById("exportButton");
let latestResults = [];

timeout.addEventListener("input", () => timeoutValue.value = `${Number(timeout.value).toFixed(1)} sec`);
document.getElementById("commonPorts").addEventListener("click", () => {
  document.getElementById("ports").value = "21,22,23,25,53,80,110,143,443,445,3306,3389,5432,8080,8443";
});

function showError(message) {
  errorBox.textContent = message;
  errorBox.style.display = "block";
}
function clearError() {
  errorBox.textContent = "";
  errorBox.style.display = "none";
}
function setLoading(loading) {
  scanButton.disabled = loading;
  buttonText.textContent = loading ? "Scanning target…" : "Launch scan";
  document.getElementById("resultBadge").className = "result-badge";
  document.getElementById("resultBadge").innerHTML = loading ? "<i></i> SCANNING" : "<i></i> WAITING";
}
function renderResults(data) {
  latestResults = data.results;
  document.getElementById("statTarget").textContent = data.resolved_ip;
  document.getElementById("statScanned").textContent = data.scanned;
  document.getElementById("statOpen").textContent = data.open_count;
  document.getElementById("resolvedIp").textContent = data.resolved_ip;
  document.getElementById("resultCount").textContent = `${data.results.length} open port record${data.results.length === 1 ? "" : "s"}`;
  const badge = document.getElementById("resultBadge");
  badge.className = "result-badge done";
  badge.innerHTML = "<i></i> SCAN COMPLETE";
  if (!data.results.length) {
    resultsBody.innerHTML = `<tr class="empty-row"><td colspan="4"><div class="empty-state"><div class="empty-orbit">✓</div><strong>No open ports detected</strong><span>${data.scanned} TCP ports checked on ${escapeHtml(data.resolved_ip)}.</span></div></td></tr>`;
  } else {
    resultsBody.innerHTML = data.results.map(item => `
      <tr>
        <td>${item.port}</td><td><span class="open-state">OPEN</span></td>
        <td>${escapeHtml(item.service)}</td><td>TCP</td>
      </tr>`).join("");
  }
  exportButton.disabled = data.results.length === 0;
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
form.addEventListener("submit", async event => {
  event.preventDefault();
  clearError();
  setLoading(true);
  try {
    const response = await fetch("/api/scan", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        target: document.getElementById("target").value,
        ports: document.getElementById("ports").value,
        timeout: timeout.value
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Scan could not be completed.");
    renderResults(data);
  } catch (error) {
    showError(error.message || "Unable to connect to the scanner service.");
    document.getElementById("resultBadge").innerHTML = "<i></i> ERROR";
  } finally {
    scanButton.disabled = false;
    buttonText.textContent = "Launch scan";
  }
});
exportButton.addEventListener("click", () => {
  if (!latestResults.length) return;
  const rows = [["Port","State","Service","Protocol"], ...latestResults.map(r => [r.port,r.state,r.service,"TCP"])];
  const csv = rows.map(row => row.map(v => `"${String(v).replace(/"/g,'""')}"`).join(",")).join("\n");
  const blob = new Blob([csv], {type:"text/csv"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = "port-scan-results.csv"; a.click();
  URL.revokeObjectURL(url);
});
