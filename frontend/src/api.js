const API_BASE = "http://127.0.0.1:8000";

export async function createWeather(data) {
  const response = await fetch(`${API_BASE}/weather`, {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.detail || "Request failed");
  return result;
}

export async function getRecords() {
  const response = await fetch(`${API_BASE}/records`);
  const result = await response.json();
  if (!response.ok) throw new Error(result.detail || "Request failed");
  return result;
}

export async function updateRecord(id, data) {
  const response = await fetch(`${API_BASE}/records/${id}`, {
    method: "PUT",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data)
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.detail || "Request failed");
  return result;
}

export async function deleteRecord(id) {
  const response = await fetch(`${API_BASE}/records/${id}`, {
    method: "DELETE"
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.detail || "Request failed");
  return result;
}

export function exportCSV() {
  window.open(`${API_BASE}/export/csv`, "_blank");
}

export function exportJSON() {
  window.open(`${API_BASE}/export/json`, "_blank");
}