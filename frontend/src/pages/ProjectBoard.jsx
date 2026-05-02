import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { CalendarDays, Plus, Trash2, X } from "lucide-react";

import EmptyState from "../components/EmptyState.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { api } from "../services/api.js";
import { formatDate, isOverdue, priorityLabels, statusLabels } from "../utils/format.js";

const columns = [
  { key: "todo", title: "To Do" },
  { key: "in_progress", title: "In Progress" },
  { key: "done", title: "Done" },
];

function emptyTask(members) {
  return {
    title: "",
    description: "",
    due_date: new Date().toISOString().slice(0, 10),
    priority: "medium",
    status: "todo",
    assignee_id: members[0]?.user?.id ? String(members[0].user.id) : "",
  };
}

function TaskDialog({ task, members, isAdmin, onClose, onSave, onDelete }) {
  const isCreate = !task;
  const [form, setForm] = useState(() =>
    task
      ? {
          title: task.title,
          description: task.description || "",
          due_date: task.due_date,
          priority: task.priority,
          status: task.status,
          assignee_id: String(task.assignee_id),
        }
      : emptyTask(members)
  );
  const [error, setError] = useState("");
  const canEditFullTask = isAdmin;

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      if (canEditFullTask) {
        await onSave({
          ...form,
          assignee_id: Number(form.assignee_id),
        });
      } else {
        await onSave({ status: form.status });
      }
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="modal-backdrop">
      <form className="task-modal" onSubmit={submit}>
        <div className="modal-head">
          <span>{isCreate ? "New Task" : `Task #${task.id}`}</span>
          <button className="icon-button" onClick={onClose} type="button"><X size={18} /></button>
        </div>
        {error ? <div className="form-error">{error}</div> : null}

        <label>
          Title
          <input
            disabled={!canEditFullTask}
            value={form.title}
            onChange={(event) => setForm({ ...form, title: event.target.value })}
            required
          />
        </label>
        <label>
          Description
          <textarea
            disabled={!canEditFullTask}
            value={form.description}
            onChange={(event) => setForm({ ...form, description: event.target.value })}
          />
        </label>

        <div className="form-grid">
          <label>
            Due date
            <input
              disabled={!canEditFullTask}
              type="date"
              value={form.due_date}
              onChange={(event) => setForm({ ...form, due_date: event.target.value })}
              required
            />
          </label>
          <label>
            Priority
            <select
              disabled={!canEditFullTask}
              value={form.priority}
              onChange={(event) => setForm({ ...form, priority: event.target.value })}
            >
              {Object.entries(priorityLabels).map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </label>
          <label>
            Status
            <select value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value })}>
              {Object.entries(statusLabels).map(([value, label]) => (
                <option key={value} value={value}>{label}</option>
              ))}
            </select>
          </label>
          <label>
            Assignee
            <select
              disabled={!canEditFullTask}
              value={form.assignee_id}
              onChange={(event) => setForm({ ...form, assignee_id: event.target.value })}
              required
            >
              {members.map((membership) => (
                <option key={membership.user.id} value={membership.user.id}>
                  {membership.user.name}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="modal-actions">
          {!isCreate && isAdmin ? (
            <button className="danger-button" onClick={onDelete} type="button">
              <Trash2 size={17} />
              Delete Task
            </button>
          ) : <span />}
          <div>
            <button className="ghost-button" onClick={onClose} type="button">Cancel</button>
            <button className="primary-button" type="submit">Save Changes</button>
          </div>
        </div>
      </form>
    </div>
  );
}

function TaskCard({ task, onClick }) {
  return (
    <button className={`task-card ${isOverdue(task) ? "overdue" : ""}`} onClick={onClick} type="button">
      <div className="task-card-top">
        <span className={`priority-pill ${task.priority}`}>{priorityLabels[task.priority]}</span>
        <span>TS-{String(task.id).padStart(3, "0")}</span>
      </div>
      <h3>{task.title}</h3>
      <p>{task.description || "No description"}</p>
      <div className="task-card-bottom">
        <span><CalendarDays size={14} /> {formatDate(task.due_date)}</span>
        <span>{task.assignee.name}</span>
      </div>
    </button>
  );
}

export default function ProjectBoard() {
  const { projectId } = useParams();
  const { token, isAdmin } = useAuth();
  const [project, setProject] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [members, setMembers] = useState([]);
  const [dialogTask, setDialogTask] = useState(null);
  const [isCreating, setIsCreating] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadBoard() {
    setLoading(true);
    setError("");
    try {
      const [projectData, taskData, memberData] = await Promise.all([
        api.project(token, projectId),
        api.tasks(token, projectId),
        api.members(token, projectId),
      ]);
      setProject(projectData);
      setTasks(taskData);
      setMembers(memberData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadBoard();
  }, [projectId, token]);

  const groupedTasks = useMemo(() => {
    return columns.reduce((accumulator, column) => {
      accumulator[column.key] = tasks.filter((task) => task.status === column.key);
      return accumulator;
    }, {});
  }, [tasks]);

  async function saveTask(payload) {
    if (isCreating) {
      await api.createTask(token, projectId, payload);
      setIsCreating(false);
    } else if (isAdmin) {
      await api.updateTask(token, dialogTask.id, payload);
    } else {
      await api.updateTaskStatus(token, dialogTask.id, payload);
    }
    setDialogTask(null);
    await loadBoard();
  }

  async function deleteTask() {
    await api.deleteTask(token, dialogTask.id);
    setDialogTask(null);
    await loadBoard();
  }

  if (loading) return <div className="panel">Loading project board...</div>;

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>{project?.name || "Project Board"}</h1>
          <p>{project?.description || "Task board"}</p>
        </div>
        {isAdmin ? (
          <button
            className="primary-button"
            disabled={!members.length}
            onClick={() => setIsCreating(true)}
            type="button"
          >
            <Plus size={18} />
            Add Task
          </button>
        ) : null}
      </div>

      {error ? <div className="form-error">{error}</div> : null}

      <div className="board-shell">
        {columns.map((column) => (
          <section className="board-column" key={column.key}>
            <div className="column-head">
              <h2>{column.title}</h2>
              <span>{groupedTasks[column.key]?.length || 0}</span>
            </div>
            <div className="column-body">
              {groupedTasks[column.key]?.length ? (
                groupedTasks[column.key].map((task) => (
                  <TaskCard key={task.id} task={task} onClick={() => setDialogTask(task)} />
                ))
              ) : (
                <EmptyState title="No tasks" />
              )}
            </div>
          </section>
        ))}
      </div>

      {dialogTask || isCreating ? (
        <TaskDialog
          task={isCreating ? null : dialogTask}
          members={members}
          isAdmin={isAdmin}
          onClose={() => {
            setDialogTask(null);
            setIsCreating(false);
          }}
          onDelete={deleteTask}
          onSave={saveTask}
        />
      ) : null}
    </>
  );
}

