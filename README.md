# CodeArena — ML-Calibrated 1v1 & 2v2 Arena for Codeforces

**CodeArena** is an asymmetric, ML-calibrated competitive programming battle platform built for Codeforces players. Instead of forcing mismatched players or duos onto identical problems, CodeArena uses a LightGBM solve-probability model and time-decayed capability vectors to craft distinct, personalized 5-problem contest sets per team with equalized point weights.

## Key Features

- **Asymmetric Sets, Symmetric Scoring**: Distinct ML-calibrated problem sets per team mapped to identical point slots (`100 / 200 / 300 / 400 / 500 pts`).
- **Two Competitive Game Modes (1v1 & 2v2)**:
  - **ICPC Relay Mode**: 90-minute parallel solve race with 20-minute wrong-submission penalties.
  - **Tactical Lockout Mode**: Shared slot ownership locks opponent access upon first accepted (`OK`) verdict.
- **Handle Ownership Verification**: 60-second compilation-error (`COMPILATION_ERROR`) verification challenge on a target Codeforces problem.
- **Explainable Contest Generation**: 5-slot calibration (`A=85%`, `B=70%`, `C=55%`, `D=35%`, `E=15%` solve probability) with human-readable `ml_reason` weakness tags.
- **Real-Time Lobby & Arena Sync**: Invite-code rooms, live countdowns, and `<250ms` Socket.io verdict broadcasts backed by a centralized Redis token-bucket poller (`1 req / 2.1s`).
- **Post-Match Telemetry & Elo**: Solve-time comparison charts, tag radar visualizations (Recharts), and dynamic Elo updates.

## Architecture Overview

- **Frontend (`frontend/`)**: Next.js 15, TypeScript, Tailwind CSS, Socket.io Client, Recharts
- **Backend (`backend/`)**: FastAPI (Async REST), python-socketio Hub, LightGBM Inference Engine, Asyncio Redis Poller Worker
- **Storage & Caching**: PostgreSQL (SQLAlchemy Async + Alembic) & Redis (24h problemset cache, `active_handles` dedup set, `poll_queue`, idempotent `submission_id` cache)

## Local Setup

1. **Environment variables**:
   ```bash
   cp .env.example .env
   cp frontend/.env.local.example frontend/.env.local
   ```
2. **Backend**:
   ```bash
   cd backend
   python -m venv .venv
   # Activate venv, then:
   pip install -r requirements.txt
   python -m ml.train
   uvicorn app.main:socket_app --reload --port 8000
   ```
3. **Frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
