import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FolderKanban, Plus } from "lucide-react";

import EmptyState from "../components/EmptyState.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { api } from "../services/api.js";
import { formatDate } from "../utils/format.js";

export default function Projects() {
  const { token, isAdmin } = useAuth();
  const [projects, setProjects] = useState([]);
  const [form, setForm] = useState({ name: "", description: "" });
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  async function loadProjects() {
    setLoading(true);
    setError("");
    try {
      setProjects(await api.projects(token));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadProjects();
  }, [token]);

  async function handleCreate(event) {
    event.preventDefault();
    setError("");
    try {
      await api.createProject(token, form);
      setForm({ name: "", description: "" });
      setShowForm(false);
      await loadProjects();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Projects</h1>
          <p>{isAdmin ? "Manage team workspaces" : "Your assigned workspaces"}</p>
        </div>
        {isAdmin ? (
          <button className="primary-button" onClick={() => setShowForm((value) => !value)} type="button">
            <Plus size={18} />
            New Project
          </button>
        ) : null}
      </div>

      {showForm ? (
        <form className="panel compact-form" onSubmit={handleCreate}>
          <label>
            Project name
            <input
              value={form.name}
              onChange={(event) => setForm({ ...form, name: event.target.value })}
              required
            />
          </label>
          <label>
            Description
            <textarea
              value={form.description}
              onChange={(event) => setForm({ ...form, description: event.target.value })}
            />
          </label>
          <div className="form-actions">
            <button className="ghost-button" onClick={() => setShowForm(false)} type="button">Cancel</button>
            <button className="primary-button" type="submit">Create Project</button>
          </div>
        </form>
      ) : null}

      {error ? <div className="form-error">{error}</div> : null}
      {loading ? <div className="panel">Loading projects...</div> : null}

      {!loading && projects.length === 0 ? (
        <EmptyState title="No projects found" message={isAdmin ? "Create a project to begin." : "Ask an admin to add you to a project."} />
      ) : null}

      <div className="project-grid">
        {projects.map((project) => (
          <Link className="project-card" key={project.id} to={`/projects/${project.id}`}>
            <div className="card-menu">...</div>
            <div className="project-icon"><FolderKanban size={18} /></div>
            <h2>{project.name}</h2>
            <p>{project.description || "No description"}</p>
            <div className="project-meta">
              <span>{project.member_count} members</span>
              <span>{project.task_count} tasks</span>
            </div>
            <div className="progress-line">
              <div style={{ width: project.task_count ? "65%" : "8%" }} />
            </div>
            <small>Created {formatDate(project.created_at.slice(0, 10))}</small>
          </Link>
        ))}
      </div>
    </>
  );
}

