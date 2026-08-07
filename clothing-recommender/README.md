# FashionAI — Personalized Clothing Recommendation Platform

An AI-powered web app that recommends clothing products to users based on their preferences, browsing/interaction history, and product attributes, using a content-based filtering engine (cosine similarity).

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| Backend/API | Python · FastAPI · Uvicorn |
| ML | scikit-learn · pandas · numpy |
| Database | MySQL · SQLAlchemy ORM |
| Auth | bcrypt · JWT (python-jose) |
| Visualization | Matplotlib · Plotly |

---

## Project Structure

```
clothing-recommender/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app factory
│   │   ├── database.py          # SQLAlchemy engine + session
│   │   ├── models/              # ORM models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── routers/             # Route handlers
│   │   ├── services/
│   │   │   └── recommender.py   # Cosine similarity engine
│   │   ├── auth/                # Password hashing + JWT
│   │   └── utils/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── streamlit_app.py         # Entry point
│   ├── pages/                   # Multi-page Streamlit pages
│   ├── components/              # Reusable UI helpers
│   └── api_client.py            # HTTP wrapper for FastAPI
├── data/
│   ├── schema.sql               # MySQL DDL (all 6 tables)
│   ├── sample_products.csv      # 80 seed products
│   └── seed_db.py               # Seed runner
├── notebooks/
│   └── recommendation_prototype.ipynb
└── README.md
```

---

## Prerequisites

- Python 3.11+
- MySQL 8.0+
- pip / venv

---

## Setup & Run

### 1 — Clone and create a virtual environment

```bash
git clone <repo-url>
cd clothing-recommender
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### 2 — Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 3 — Configure environment

```bash
cp backend/.env.example backend/.env
# Edit backend/.env and fill in your MySQL credentials + JWT secret
```

### 4 — Initialise the database

```sql
-- In MySQL shell or Workbench:
source data/schema.sql
```

### 5 — Seed sample products

```bash
python data/seed_db.py
```

### 6 — Start the FastAPI backend

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: http://localhost:8000/docs

### 7 — Start the Streamlit frontend (new terminal)

```bash
cd frontend
streamlit run streamlit_app.py
```

App available at: http://localhost:8501

---

## Default Admin Account

| Field | Value |
|---|---|
| Email | admin@clothingrec.com |
| Password | Admin@123 (change immediately) |

---

## Build Phases

| Phase | Status | Description |
|---|---|---|
| 1 | ✅ Done | Scaffold · schema · seed data |
| 2 | 🔲 Pending | Auth module (register/login/JWT) |
| 3 | 🔲 Pending | Product CRUD + browse/search |
| 4 | 🔲 Pending | Interaction logging |
| 5 | 🔲 Pending | Recommendation engine |
| 6 | 🔲 Pending | Full Streamlit frontend |
| 7 | 🔲 Pending | Admin panel + analytics |
| 8 | 🔲 Pending | Hardening pass |

---

## Non-Functional Requirements

- Recommendations ≤ 2–3 seconds (precomputed product vectors, cached on startup)
- Passwords hashed with bcrypt (never stored in plaintext)
- All DB queries via SQLAlchemy ORM (no raw string-concatenated SQL)
- Graceful handling of empty states and missing data
