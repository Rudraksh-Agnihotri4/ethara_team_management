export const statusLabels = {
  todo: "To Do",
  in_progress: "In Progress",
  done: "Done",
};

export const priorityLabels = {
  low: "Low",
  medium: "Medium",
  high: "High",
};

export function formatDate(value) {
  if (!value) return "-";
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    year: "numeric",
  }).format(new Date(`${value}T00:00:00`));
}

export function isOverdue(task) {
  if (!task?.due_date || task.status === "done") return false;
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  return new Date(`${task.due_date}T00:00:00`) < today;
}

