# Alma Lead Management System

This is a full-stack application built with **Next.js** (Frontend) and **FastAPI** (Backend), powered by **PostgreSQL**.

It features a public-facing lead submission form and an internal dashboard for attorneys to review, manage, and engage with submitted leads.

---

## Prerequisites

- **Docker** and **Docker Compose** (for Dockerized setup)
- **Node.js** v18+ and **npm** (for local setup)
- **Python** 3.11+ and **pip** (for local setup)
- **PostgreSQL** (for local setup)

---

## Environment Variables Setup

Before running the application using either method, you must set up your environment variables. 
A template `.env.example` file is provided in the root directory.

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and fill in any required secure values (like `SECRET_KEY`).

---

## 🐳 Option 1: Running with Docker (Recommended)

The easiest way to get the entire stack running is using Docker Compose. We provide both development and production configurations.

1. Ensure Docker Desktop is running.

### Development Mode (Hot Reloading)
This runs the Next.js dev server and FastAPI with `--reload`.
```bash
docker compose up --build -d
```

### Production Mode (Optimized)
This builds the optimized Next.js production bundle and runs FastAPI without hot-reloading.
```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```

### Accessing the application
- **Frontend UI**: [http://localhost:3000](http://localhost:3000)
- **Backend API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

**To stop the application:**
```bash
docker compose down
```

---

## 💻 Option 2: Running Locally (Without Docker)

If you prefer to run the services directly on your host machine without Docker, follow these steps:

### 1. Database Setup
Ensure you have a local PostgreSQL instance running. 
Create a database and a user that match the credentials in your `.env` file (by default: user `alma_user`, password `alma_password`, db `alma_db`).

Update your `.env` file to point `DATABASE_URL` to your local instance instead of the `db` container:
```env
DATABASE_URL=postgresql://alma_user:alma_password@localhost:5432/alma_db
```

### 2. Backend (FastAPI) Setup
Open a new terminal window:
```bash
cd backend

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations to create the tables
alembic upgrade head

# Start the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
*The API will be available at [http://localhost:8000](http://localhost:8000).*

### 3. Frontend (Next.js) Setup
Open a second terminal window:
```bash
cd frontend

# Install Node dependencies
npm install

# Start the Next.js development server
npm run dev
```
*The UI will be available at [http://localhost:3000](http://localhost:3000).*
