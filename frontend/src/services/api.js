const API_BASE = (
  import.meta.env.VITE_API_URL ||
  (window.location.hostname === "localhost"
    ? "http://localhost:8000/api"
    : "https://etharateammanagement-production.up.railway.app/api")
).replace(/\/$/, "");

async function request(path, options = {}) {
  const { token, body, headers, ...rest } = options;

  const response = await fetch(`${API_BASE}${path}`, {
    ...rest,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...headers,
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  const data = response.status === 204 ? null : await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(data?.detail || "Request failed");
  }

  return data;
}

export const api = {
  signup: (body) => request("/auth/signup", { method: "POST", body }),
  login: (body) => request("/auth/login", { method: "POST", body }),
  me: (token) => request("/auth/me", { token }),
  dashboard: (token) => request("/dashboard/summary", { token }),

  projects: (token) => request("/projects", { token }),
  createProject: (token, body) =>
    request("/projects", { method: "POST", token, body }),
  project: (token, id) => request(`/projects/${id}`, { token }),

  members: (token, projectId) =>
    request(`/projects/${projectId}/members`, { token }),
  addMember: (token, projectId, body) =>
    request(`/projects/${projectId}/members`, {
      method: "POST",
      token,
      body,
    }),
  removeMember: (token, projectId, userId) =>
    request(`/projects/${projectId}/members/${userId}`, {
      method: "DELETE",
      token,
    }),

  tasks: (token, projectId) =>
    request(`/tasks${projectId ? `?project_id=${projectId}` : ""}`, { token }),
  task: (token, id) => request(`/tasks/${id}`, { token }),
  createTask: (token, projectId, body) =>
    request(`/projects/${projectId}/tasks`, {
      method: "POST",
      token,
      body,
    }),
  updateTask: (token, taskId, body) =>
    request(`/tasks/${taskId}`, {
      method: "PATCH",
      token,
      body,
    }),
  updateTaskStatus: (token, taskId, body) =>
    request(`/tasks/${taskId}/status`, {
      method: "PATCH",
      token,
      body,
    }),
  deleteTask: (token, taskId) =>
    request(`/tasks/${taskId}`, {
      method: "DELETE",
      token,
    }),
};
