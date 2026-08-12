# 08 — Docker, Containers & Local Networking (this exact stack)

Grounded in `docker-compose.yaml`, the three Dockerfiles, and `startup_unix.sh`. Not a generic
Docker tutorial — every statement is about *this* project.

## The four services (from `docker-compose.yaml`)

| Service | Image / build | Host port | Container port | Volumes | Healthcheck |
|---|---|---|---|---|---|
| `backend` | build `backend/Dockerfile` (python:3.12-slim, multi-stage, torch+sentence-transformers ~2.7 GB) | 6100 | 6100 | `uploads_volume`, `page_images_volume` | `GET /health` |
| `frontend` | build `frontend/Dockerfile` (node:20-alpine, `next build`+`start`) | 3000 | 3000 | — | — |
| `chainlit` | build `chainlit_app/Dockerfile` | 8000 | 8000 | — | — |
| `relational_db` | `pgvector/pgvector:pg16` | 5432 | 5432 | `db_volume` | `pg_isready` |

Named volumes: `db_volume`, `uploads_volume`, `page_images_volume`.

## Image vs container (with this repo's specifics)
- **Image** = sealed blueprint. The backend image is a **multi-stage build**: stage 1 installs
  `requirements.txt` and **bakes the cross-encoder weights** (`RUN python -c "CrossEncoder(...)"`),
  stage 2 copies site-packages + weights + app and adds runtime OS packages (`poppler-utils` for
  pdf2image, `tesseract-ocr` for OCR, `libpq5`). `HF_HUB_OFFLINE=1` is set so nothing is fetched
  from Hugging Face at runtime — the reason the first chat request isn't slow and works offline
  (CI guards this: `ci.yml:115`).
- **Container** = a running copy with its own process, filesystem view, env, and network identity.
- **Analogy:** the image is the sealed flat-pack with all parts and instructions; the container is
  the assembled furniture in one room, with its own address.

## Docker Compose (what it does here)
Builds the four images, starts containers on one **user-defined bridge network**, creates the three
named volumes, injects env (model keys, routing, upload limits, storage backend), maps ports, sets
`depends_on` ordering with health conditions (`backend` waits for `relational_db` **healthy**;
`frontend`/`chainlit` wait for `backend` **started**), and `restart: always`.

## Container networking — the `localhost` question (know this cold)

Inside a container, `localhost` means *that container itself*. Compose runs an internal DNS so
containers reach each other by **service name**.

- `backend → relational_db:5432` works: Compose DNS resolves `relational_db` to the DB container.
  The backend's `DATABASE_URL` uses `@relational_db:5432` (compose env).
- `backend → localhost:5432` would **not** reach Postgres — it would look inside the backend
  container, where nothing listens on 5432.
- Host `5432:5432` mapping exists mainly so tools on the developer's laptop (psql, a GUI) can reach
  the DB; container-to-container traffic never uses it.

### The address table (this stack)

| Caller | Destination | Address used | Why |
|---|---|---|---|
| Host browser | Next.js | `localhost:3000` | host-published port |
| Host browser | Chainlit | `localhost:8000` | host-published port |
| Host browser / API client | FastAPI | `localhost:6100` (`/docs`, `/health`) | host-published port |
| **Browser JS (Next.js app)** | FastAPI | `localhost:6100/api/v1` via `NEXT_PUBLIC_API_BASE_URL` | runs in the *browser*, which can't resolve compose names |
| Chainlit **container** | FastAPI | `http://backend:6100` via `BACKEND_URL` | server-side call, compose DNS |
| FastAPI container | PostgreSQL | `relational_db:5432` | compose DNS |
| Backend | External model APIs | internet via host Docker egress | outbound only |

**The subtle, important detail you should raise unprompted:** the Next.js browser code calls the
backend **directly** at `localhost:6100` (`frontend/src/lib/documentsCore.js:getApiBaseUrl`,
`NEXT_PUBLIC_API_BASE_URL`). There is **no Next.js server-side proxy route**. The compose var
`BACKEND_URL=http://backend:6100` is set on the frontend container but is only meaningful to
server-side code; browser JavaScript can't resolve `backend`, so it must use the host-published
`localhost:6100`. This is the canonical "a browser can't use a container-only hostname" point, and
it's handled correctly here. It also means CORS matters: `main.py` allows `http://localhost:3000`
and `:8000`.

**Panel line:** "Inside a container `localhost` is that container. Compose gives internal DNS, so
the backend reaches Postgres as `relational_db:5432`. But the Next.js *browser* code can't use
compose names — it runs on the user's machine — so it calls the host-published `localhost:6100`,
and the backend's CORS allow-list includes the frontend origin. In AWS the equivalent is ECS tasks
reaching RDS by its private DNS endpoint, gated by security groups instead of the bridge network."

## Ports
- `HOST:CONTAINER` maps: `6100:6100`, `3000:3000`, `8000:8000`, `5432:5432`.
- **[LIMIT]** Publishing `5432` collides with any Postgres already running on the dev machine — a
  classic reviewer snag; note it in local-setup guidance.
- Container port is where the process listens; host port is the door from the laptop.

## Volumes (persistence — a real fixed failure mode)
- `db_volume` → `/var/lib/postgresql/data`: DB survives restarts/recreation.
- `uploads_volume` → `/usr/src/LMH/app/uploads`, `page_images_volume` → `/usr/src/LMH/page_images`.
- **Why these two exist (verified from the compose comment + commit history):** under the local
  backend, uploaded PDFs and page images are written to the container's writable layer. Without
  named volumes, a `docker compose up --build`/recreate **wipes the files while the `documents`/
  `chunks` rows survive in `db_volume`** — leaving documents marked `indexed` whose source file is
  gone (re-ingest and page-image fetch then fail). The named volumes keep files consistent with the
  DB across recreation. This was consciously fixed (commit `52df15`).
- **Survives `docker compose down`:** named volumes (all data). **Survives `docker compose down
  -v`:** nothing — `-v` deletes the volumes, so DB + uploads + page images are gone. Know this pair
  cold; it's a favorite question.

## Startup order & readiness
- `depends_on` with `condition: service_healthy` (DB) / `service_started` (backend) controls
  *ordering*, not application readiness by itself.
- **Readiness is layered:** container started → gunicorn running → `alembic upgrade head` completes
  (`startup_unix.sh`) → `/health` returns `{"database":"ok"}`. The DB healthcheck is `pg_isready`;
  the backend healthcheck hits `/health`, which runs `SELECT 1` (`home/routes.py:health`). A healthy
  backend container therefore also proves migrations applied to the volume — CI relies on exactly
  this (`ci.yml:104`).
- **Panel line:** "`depends_on` orders startup; it doesn't guarantee the dependency is *ready*. I
  layer it with health conditions and an entrypoint that migrates before serving, so `docker
  compose up` is sufficient with no manual step."

## Resource constraints
- **[LIMIT]** The compose file sets **no** CPU/memory limits, no log rotation, no `shm_size`. On one
  laptop, torch + the cross-encoder + Postgres + two Node dev servers compete for the same physical
  CPU/RAM; an OCR burst can slow Postgres even in a separate container. Recommended local safeguards
  (memory limits, bounded OCR concurrency, log rotation) are in `25`.
- Backend image ~2.7 GB (torch + sentence-transformers) — CI frees disk before building
  (`ci.yml:84`).

## Docker security posture
- **Good:** backend Dockerfile creates a non-root `container_user`; multi-stage keeps the final
  image lean-ish; pinned base tags (`python:3.12-slim-bullseye`, `pgvector/pgvector:pg16`,
  `node:20-alpine`); `.dockerignore` present.
- **[LIMIT] / [PROD]:** secrets arrive via env vars (fine locally, use a secrets manager in prod);
  no read-only rootfs; no image scanning/SBOM in CI; frontend/chainlit run as their base image's
  default user. Production hardening list is in `10` and `27`.
