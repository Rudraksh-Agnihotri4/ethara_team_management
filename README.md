# TaskFlow Enterprise

TaskFlow Enterprise is a full-stack team task management application. Teams can create projects, add members, assign tasks, update task status, and monitor progress from a dashboard.

The app is built for the assignment requirement: a simplified Trello/Asana-style collaborative workspace with authentication, role-based access, PostgreSQL data storage, REST APIs, and Railway deployment.

## Features

- User signup and login with JWT authentication
- Global roles: `admin` and `member`
- First registered user becomes `admin`; later users become `member`
- Admins can create projects, add/remove registered users as project members, create/update/delete tasks, and assign tasks
- Members can view assigned projects/tasks and update only their assigned task status
- Dashboard with total tasks, task status counts, tasks per user, and overdue tasks
- Clean backend layering: controllers, services, repositories, models, schemas, and core utilities
- Professional React dashboard UI inspired by enterprise task management tools

## Tech Stack

Backend:

- Python
- FastAPI
- SQLAlchemy ORM
- Alembic migrations
- PostgreSQL
- Pydantic
- JWT with `python-jose`
- Password hashing with `passlib` and `bcrypt`

Frontend:

- React
- Vite
- React Router
- Lucide React icons
- CSS modules via plain app stylesheet

Deployment:

- Railway PostgreSQL
- Railway backend service
- Railway frontend service

## Project Structure

```text
backend/
  app/
    controllers/     API routes only; no direct DB calls
    services/        Business logic, validation, permission checks
    repositories/    SQLAlchemy database queries
    models/          SQLAlchemy database models
    schemas/         Pydantic request/response schemas
    core/            Config, database, security, auth dependencies
  alembic/           Database migration environment and versions

frontend/
  src/
    components/      Shared UI components
    context/         Auth context and user session state
    pages/           App pages
    services/        API client
    styles/          Main stylesheet
```

## Database Schema

Tables are created through SQLAlchemy models and Alembic migrations. Do not manually create tables in DbGate or Railway.

Main tables:

- `users`: user profile, email, password hash, role
- `projects`: project details and creator
- `project_members`: project membership mapping
- `tasks`: task title, description, due date, priority, status, assignee, creator

Initial migration:

```text
backend/alembic/versions/001_initial_schema.py
```

## Clone And Install

```bash
git clone <your-github-repo-url>
cd ethara_team_management
```

## Backend Setup

Create a PostgreSQL database locally:

```bash
createdb taskflow
```

Install backend dependencies:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Update `backend/.env`:

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/taskflow
JWT_SECRET=change-this-to-a-long-random-secret
JWT_EXPIRE_MINUTES=1440
FRONTEND_ORIGIN=http://localhost:5173
```

Run migrations:

```bash
alembic upgrade head
```

Start backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

Health check:

```text
http://localhost:8000/health
```

## Optional Demo Data

For a ready-to-show demo account with Indian team members, run:

```bash
cd backend
source .venv/bin/activate
python -m app.seed_demo
```

Demo admin login:

```text
Email: rudrakshagnihotri45@gmail.com
Password: RudrakshAgnihotri
```

This creates:

- Rudraksh Agnihotri as `admin`
- Indian demo users: Ridim, Rahul, Abhishek, Aarohi, Avinash, Karan, Himanshu, Devyansh, Pratham
- Multiple projects, project memberships, tasks, overdue tasks, and status distribution data

The seed command resets existing data in the connected database, so use it only for local/demo environments.

## Frontend Setup

Install frontend dependencies:

```bash
cd frontend
npm install
cp .env.example .env
```

Update `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000/api
```

Start frontend:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## Application Flow

1. User signs up or logs in.
2. Backend returns a JWT access token.
3. Frontend stores the token and calls `GET /api/auth/me`.
4. UI opens based on user role.
5. Admins can manage projects, members, and tasks.
6. Members can view assigned work and update assigned task status.
7. Dashboard aggregates task progress and overdue work.

## Main API Endpoints

Auth:

- `POST /api/auth/signup`
- `POST /api/auth/login`
- `GET /api/auth/me`

Projects:

- `GET /api/projects`
- `POST /api/projects`
- `GET /api/projects/{id}`
- `GET /api/projects/{id}/members`
- `POST /api/projects/{id}/members`
- `DELETE /api/projects/{id}/members/{user_id}`

Tasks:

- `POST /api/projects/{id}/tasks`
- `GET /api/tasks`
- `GET /api/tasks/{id}`
- `PATCH /api/tasks/{id}`
- `PATCH /api/tasks/{id}/status`
- `DELETE /api/tasks/{id}`

Dashboard:

- `GET /api/dashboard/summary`

## Railway Deployment

Create three Railway services:

1. PostgreSQL database service
2. Backend service with root directory `backend`
3. Frontend service with root directory `frontend`

Backend environment variables:

```env
DATABASE_URL=${{Postgres.DATABASE_URL}}
JWT_SECRET=use-a-long-random-production-secret
JWT_EXPIRE_MINUTES=1440
FRONTEND_ORIGIN=https://your-frontend-domain.up.railway.app
```

Backend deploy settings:

```text
Pre-deploy command: alembic upgrade head
Start command: uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Frontend environment variables:

```env
VITE_API_URL=https://your-backend-domain.up.railway.app/api
```

Frontend deploy settings:

```text
Build command: npm ci && npm run build
Start command: npm run preview -- --host 0.0.0.0 --port $PORT
```

To seed demo data on Railway, run this once in the backend service shell after migrations:

```bash
python -m app.seed_demo
```

## Important Notes

- `node_modules`, `.venv`, `dist`, `.env`, Python caches, and local `.db` files are intentionally ignored.
- Railway/PostgreSQL tables should be created by Alembic migrations, not manually through DbGate.
- The backend does not depend on frontend build files; both are deployed as separate Railway services.
- Keep `JWT_SECRET` private and different between local and production environments.

