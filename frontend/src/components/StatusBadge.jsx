const labels = {
  todo: "To Do",
  in_progress: "In Progress",
  done: "Done",
};

export default function StatusBadge({ status }) {
  return <span className={`status-badge ${status}`}>{labels[status] || status}</span>;
}

