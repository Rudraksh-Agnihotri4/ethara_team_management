import { useEffect, useState } from "react";
import { Plus, Trash2, Users } from "lucide-react";

import EmptyState from "../components/EmptyState.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { api } from "../services/api.js";

function initials(name = "") {
  return name
    .split(" ")
    .map((part) => part[0])
    .join("")
    .slice(0, 2)
    .toUpperCase();
}

export default function Team() {
  const { token } = useAuth();
  const [projects, setProjects] = useState([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");
  const [members, setMembers] = useState([]);
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadProjects() {
      setLoading(true);
      setError("");
      try {
        const data = await api.projects(token);
        setProjects(data);
        if (data.length) setSelectedProjectId(String(data[0].id));
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    loadProjects();
  }, [token]);

  async function loadMembers(projectId = selectedProjectId) {
    if (!projectId) {
      setMembers([]);
      return;
    }
    setError("");
    try {
      setMembers(await api.members(token, projectId));
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadMembers();
  }, [selectedProjectId]);

  async function addMember(event) {
    event.preventDefault();
    setError("");
    try {
      await api.addMember(token, selectedProjectId, { email });
      setEmail("");
      await loadMembers();
    } catch (err) {
      setError(err.message);
    }
  }

  async function removeMember(userId) {
    setError("");
    try {
      await api.removeMember(token, selectedProjectId, userId);
      await loadMembers();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Team Management</h1>
          <p>Manage members inside project workspaces</p>
        </div>
      </div>

      {error ? <div className="form-error">{error}</div> : null}
      {loading ? <div className="panel">Loading team...</div> : null}

      {!loading && projects.length === 0 ? (
        <EmptyState title="No projects available" message="Create a project before adding members." />
      ) : null}

      {projects.length ? (
        <section className="panel">
          <div className="team-toolbar">
            <label>
              Project
              <select value={selectedProjectId} onChange={(event) => setSelectedProjectId(event.target.value)}>
                {projects.map((project) => (
                  <option key={project.id} value={project.id}>{project.name}</option>
                ))}
              </select>
            </label>
            <form className="inline-form" onSubmit={addMember}>
              <input
                placeholder="member@company.com"
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
              />
              <button className="primary-button" type="submit">
                <Plus size={17} />
                Add Member
              </button>
            </form>
          </div>

          {members.length ? (
            <div className="data-table">
              <div className="table-head member-table">
                <span>Member</span>
                <span>Role</span>
                <span>Status</span>
                <span>Actions</span>
              </div>
              {members.map((membership) => (
                <div className="table-row member-table" key={membership.id}>
                  <div className="member-cell">
                    <div className="avatar">{initials(membership.user.name)}</div>
                    <div>
                      <strong>{membership.user.name}</strong>
                      <span>{membership.user.email}</span>
                    </div>
                  </div>
                  <span className="role-pill">{membership.user.role}</span>
                  <span className="active-dot"><Users size={15} /> Active</span>
                  <button
                    className="icon-button danger"
                    onClick={() => removeMember(membership.user.id)}
                    title="Remove member"
                    type="button"
                  >
                    <Trash2 size={17} />
                  </button>
                </div>
              ))}
            </div>
          ) : (
            <EmptyState title="No members found" />
          )}
        </section>
      ) : null}
    </>
  );
}

