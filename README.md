# TaskFlow Enterprise

TaskFlow Enterprise is a full-stack team task management web application. Users can create projects, add members, assign tasks, update task status, and track team progress from a dashboard.

## Features

- User signup and login with JWT authentication
- Role-based access with `admin` and `member`
- First registered user becomes `admin`
- Admin can create projects, manage members, and create/update/delete tasks
- Member can view assigned projects/tasks and update assigned task status
- Project board with task columns: `To Do`, `In Progress`, `Done`
- Dashboard with total tasks, status counts, tasks per user, and overdue tasks
- Demo seed data with Rudraksh Agnihotri admin account and Indian team members

## Tech Stack

Backend:

- Python
- FastAPI
- SQLAlchemy ORM
- Alembic
- PostgreSQL
- Pydantic
- JWT authentication
- Passlib and bcrypt for password hashing

Frontend:

- React
- Vite
- React Router
- Lucide React
- CSS

Deployment:

- Railway
- Railway PostgreSQL

## Project Structure

```text
backend/
  app/
    controllers/     API route handlers
    services/        Business logic and role checks
    repositories/    SQLAlchemy database queries
    models/          SQLAlchemy database models
    schemas/         Pydantic request/response schemas
    core/            Config, database, JWT, security helpers
    seed_demo.py     Demo data seed script
  alembic/           Database migrations
  requirements.txt   Backend dependencies

frontend/
  src/
    components/      Shared UI components
    context/         Auth context
    pages/           Application pages
    services/        API client
    styles/          App styling
    utils/           Formatting helpers
  package.json       Frontend dependencies and scripts
```

## Database Schema

Tables are defined through SQLAlchemy models and created through Alembic migrations.

`users`

- `id`
- `name`
- `email`
- `hashed_password`
- `role`
- `created_at`
- `updated_at`

`projects`

- `id`
- `name`
- `description`
- `created_by_id`
- `created_at`
- `updated_at`

`project_members`

- `id`
- `project_id`
- `user_id`
- `added_by_id`
- `joined_at`

`tasks`

- `id`
- `project_id`
- `title`
- `description`
- `due_date`
- `priority`
- `status`
- `assignee_id`
- `created_by_id`
- `created_at`
- `updated_at`

## Clone And Start

Clone the repository:

```bash
git clone https://github.com/Rudraksh-Agnihotri4/ethara_team_management.git
cd ethara_team_management
```

Create local PostgreSQL database:

```bash
createdb taskflow
```

Start backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Start frontend in another terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Optional demo data:

```bash
cd backend
source .venv/bin/activate
python -m app.seed_demo
```

Demo login:

```text
Email: rudrakshagnihotri45@gmail.com
Password: RudrakshAgnihotri
```

Local URLs:

```text
Frontend: http://localhost:5173
Backend:  http://localhost:8000
```
