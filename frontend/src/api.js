const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api";

export async function api(path, { method = "GET", body } = {}) {
  const token = localStorage.getItem("token");
  const headers = {};
  if (token) headers.Authorization = `Token ${token}`;

  if (body && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }

  const response = await fetch(BASE + path, { method, headers, body });

  if (response.status === 401 && token) {
    localStorage.removeItem("token");
    window.location.reload();
  }

  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const message = data ? Object.values(data).flat().join(" ") : "Something went wrong";
    throw new Error(message);
  }
  return data;
}