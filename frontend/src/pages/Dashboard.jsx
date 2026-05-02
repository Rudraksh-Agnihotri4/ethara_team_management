import { useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, ListChecks, TimerReset } from "lucide-react";

import EmptyState from "../components/EmptyState.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { api } from "../services/api.js";
import { formatDate, statusLabels } from "../utils/format.js";

function StatCard({ title, value, tone, icon: Icon }) {
  return (
    <div className={`stat-card ${tone || ""}`}>
      <div>
        <span>{title}</span>
        <strong>{value}</strong>
      </div>
      <div className="stat-icon"><Icon size={20} /></div>
    </div>
  );
}

export default function Dashboard() {
  const { token, user } = useAuth();
  const [summary, setSummary] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;
    async function load() {
      setLoading(true);
      setError("");
      try {
        const data = await api.dashboard(token);
        if (!ignore) setSummary(data);
      } catch (err) {
        if (!ignore) setError(err.message);
      } finally {
        if (!ignore) setLoading(false);
      }
    }
    load();
    return () => {
      ignore = true;
    };
  }, [token]);

  if (loading) return <div className="panel">Loading dashboard...</div>;
  if (error) return <div className="form-error">{error}</div>;

  const done = summary.status_counts.done || 0;
  const inProgress = summary.status_counts.in_progress || 0;
  const todo = summary.status_counts.todo || 0;
  const completion = summary.total_tasks ? Math.round((done / summary.total_tasks) * 100) : 0;

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>{user.role === "admin" ? "Executive Dashboard" : "My Dashboard"}</h1>
          <p>Real-time view of tasks and delivery status</p>
        </div>
      </div>

      <div className="stat-grid">
        <StatCard title="Total Tasks" value={summary.total_tasks} icon={ListChecks} />
        <StatCard title="In Progress" value={inProgress} icon={TimerReset} tone="blue" />
        <StatCard title="Completed" value={`${done} (${completion}%)`} icon={CheckCircle2} tone="green" />
        <StatCard title="Overdue" value={summary.overdue_tasks} icon={AlertTriangle} tone="red" />
      </div>

      <div className="dashboard-grid">
        <section className="panel">
          <div className="panel-title">
            <h2>Tasks by Status</h2>
          </div>
          <div className="status-bars">
            {Object.entries(statusLabels).map(([key, label]) => {
              const value = summary.status_counts[key] || 0;
              const percent = summary.total_tasks ? Math.round((value / summary.total_tasks) * 100) : 0;
              return (
                <div className="status-row" key={key}>
                  <div>
                    <StatusBadge status={key} />
                    <span>{value}</span>
                  </div>
                  <div className="bar-track">
                    <div className={`bar-fill ${key}`} style={{ width: `${percent}%` }} />
                  </div>
                  <small>{percent}%</small>
                </div>
              );
            })}
          </div>
        </section>

        <section className="panel">
          <div className="panel-title">
            <h2>Tasks per User</h2>
          </div>
          {summary.tasks_per_user.length ? (
            <div className="people-list">
              {summary.tasks_per_user.map((person) => {
                const percent = person.total_tasks
                  ? Math.round((person.done_tasks / person.total_tasks) * 100)
                  : 0;
                return (
                  <div className="person-row" key={person.user_id}>
                    <div>
                      <strong>{person.name}</strong>
                      <span>{person.email}</span>
                    </div>
                    <div className="bar-track">
                      <div className="bar-fill done" style={{ width: `${percent}%` }} />
                    </div>
                    <small>{person.done_tasks}/{person.total_tasks}</small>
                  </div>
                );
              })}
            </div>
          ) : (
            <EmptyState title="No task assignments yet" />
          )}
        </section>
      </div>

      <section className="panel">
        <div className="panel-title">
          <h2>Critical Alerts</h2>
        </div>
        {summary.recent_overdue.length ? (
          <div className="data-table">
            <div className="table-head task-table">
              <span>Task</span>
              <span>Assignee</span>
              <span>Due Date</span>
              <span>Status</span>
            </div>
            {summary.recent_overdue.map((task) => (
              <div className="table-row task-table" key={task.id}>
                <strong>{task.title}</strong>
                <span>{task.assignee.name}</span>
                <span className="danger-text">{formatDate(task.due_date)}</span>
                <StatusBadge status={task.status} />
              </div>
            ))}
          </div>
        ) : (
          <EmptyState title="No overdue tasks" />
        )}
      </section>
    </>
  );
}

