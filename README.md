# Secure Academic ERP

A FastAPI + PostgreSQL backend with a Next.js frontend for a secure academic ERP featuring admissions, faculty workload, fees & ledger, attendance, exams, and audit logging.

**Core Modules Implemented**
- Authentication & Authorization (JWT + refresh tokens + RBAC)
- Student lifecycle (admissions, auto roll numbers, document upload/verification)
- Faculty management (profiles + course assignment)
- Fees & ledger (charges, payments, scholarships, balance)
- Payment history + ledger export
- Attendance tracking + percentage summaries
- Exams & marks with GPA/CGPA calculation + marksheet download
- Admin dashboard metrics + audit log listing

**Quick Start**
1. Copy `.env.example` to `.env` and update secrets.
2. Start Postgres:

```bash
cd C:\Users\Yatish Bharambe\Desktop\ERP
docker-compose up -d
```

3. Backend:

```bash
cd C:\Users\Yatish Bharambe\Desktop\ERP\apps\api
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
setx DATABASE_URL "postgresql+asyncpg://erp:erp@localhost:5432/erp"
setx JWT_SECRET "change-this"
setx FERNET_KEY "<base64-32-bytes>"
uvicorn app.main:app --reload
```

4. Frontend:

```bash
cd C:\Users\Yatish Bharambe\Desktop\ERP\apps\web
npm install
npm run dev
```

**Notes**
- `FERNET_KEY` must be a base64-encoded 32-byte key. Example: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`
- Rate limiting is in-memory for now. For production, replace with Redis.
- Audit logs are stored in `audit_logs` and capture logins + key mutations.

**API Docs**
Once the backend is running: `http://localhost:8000/docs`
