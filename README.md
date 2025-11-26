# CRUD Project (Node + Postgres)

Backend: Express + pg (Postgres). Frontend: static HTML/JS.

Quick start:

1. Edit `backend/.env` and set `DATABASE_URL` to your Postgres database.
2. From `project-root/backend` run:

```powershell
npm install
npm run dev
```

The server will create simple tables if they do not exist.

API endpoints are under `/api/*` (auth, companies, inventory).
