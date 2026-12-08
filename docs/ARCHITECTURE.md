# CodeArena System Architecture

## Decoupled Event-Driven Service Topology

1. **Next.js 15 Client** (`frontend/`): TypeScript + Tailwind CSS + Socket.io Client + Recharts.
2. **FastAPI Core + WS Hub** (`backend/`): Async REST API + `python-socketio` ASGI hub + LightGBM inference + Asyncio round-robin poller worker.
3. **PostgreSQL + Redis**: Relational match/user state, 24-hour cached Codeforces problemset metadata, `active_handles` & `poll_queue` sets, and idempotent `submission_id` tracking.
4. **Codeforces JSON API**: `user.status` and `problemset.problems` gated behind a strict `1 req / 2.1s` global rate-limit ceiling.

## Slot Calibration Curve

| Slot | Role | Points | Target P(Solve) |
| ---- | ---- | ------ | --------------- |
| A | Warmup | 100 pt | 85% |
| B | Core | 200 pt | 70% |
| C | Weakness | 300 pt | 55% |
| D | Stretch | 400 pt | 35% |
| E | Boss | 500 pt | 15% |
