import { useEffect, useState } from "react";

import EmptyState from "../components/EmptyState.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { api } from "../services/api.js";
import { formatDate, isOverdue, priorityLabels, statusLabels } from "../utils/format.js";

export default function MyTasks() {
  const { token, user } = useAuth();
  const [tasks, setTasks] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadTasks() {
    setLoading(true);
    setError("");
    try {
      setTasks(await api.tasks(token));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTasks();
  }, [token]);

  async function changeStatus(taskId, status) {
    setError("");
    try {
      await api.updateTaskStatus(token, taskId, { status });
      await loadTasks();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>{user.role === "admin" ? "Tasks" : "My Tasks"}</h1>
          <p>{user.role === "admin" ? "All assigned work across projects" : "Assigned work and status updates"}</p>
        </div>
      </div>

      {error ? <div className="form-error">{error}</div> : null}
      {loading ? <div className="panel">Loading tasks...</div> : null}

      {!loading && tasks.length === 0 ? <EmptyState title="No tasks found" /> : null}

      <div className="task-list">
        {tasks.map((task) => (
          <article className={`task-list-card ${isOverdue(task) ? "overdue" : ""}`} key={task.id}>
            <div>
              <div className="task-card-top">
                <span className={`priority-pill ${task.priority}`}>{priorityLabels[task.priority]}</span>
                {isOverdue(task) ? <span className="danger-text">Overdue</span> : null}
              </div>
              <h2>{task.title}</h2>
              <p>{task.description || "No description"}</p>
            </div>
            <div className="task-list-meta">
              <span>Due {formatDate(task.due_date)}</span>
              <span>{task.assignee.name}</span>
              <StatusBadge status={task.status} />
              <select value={task.status} onChange={(event) => changeStatus(task.id, event.target.value)}>
                {Object.entries(statusLabels).map(([value, label]) => (
                  <option key={value} value={value}>{label}</option>
                ))}
              </select>
            </div>
          </article>
        ))}
      </div>
    </>
  );
}

