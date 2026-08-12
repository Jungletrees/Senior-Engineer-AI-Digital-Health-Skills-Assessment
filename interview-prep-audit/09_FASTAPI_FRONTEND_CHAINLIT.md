# 09 — FastAPI, Next.js & Chainlit Internals

## FastAPI backend

### App creation & lifecycle
- `main.py` builds the app with a `lifespan` context that constructs the generation client **once**
  (`app.state.generation_client`) and starts schedulers, tearing them down on shutdown. Building the
  client per request would open a new HTTP client and re-log provider warnings every turn.
- **Middleware order (matters):** added innermost-first — `InputValidationMiddleware` →
  `SecurityHeadersMiddleware` → `CORSMiddleware` → `UnhandledErrorMiddleware` (outermost of the
  custom ones). The code comment explains why `UnhandledErrorMiddleware` sits **inside** CORS: a raw
  Starlette 500 skips CORS headers, so the browser would report a phantom CORS error instead of the
  real failure. Know this — it's a senior detail.
- **Routers:** `home` (`/`, `/health`), `auth`, `config`, `documents` (`/api/v1/documents`), `chat`
  (`/api/v1/chat`).
- **Exception handler:** `AppError → app_error_handler` renders typed error envelopes
  (`core/errors.py`).

### Dependency injection & DB session lifecycle
- `get_db` (`database.py`) yields an `AsyncSession`, rolls back on exception, closes in `finally`.
  Injected via `Depends(get_db)`. One session per request.
- Provider/reranker/embedding clients are read off `request.app.state` with a lazy fallback
  (`chat._generation_client`, `_embedding_client`), so tests can inject fakes.

### Answers to the 10 FastAPI questions
1. **Why FastAPI?** Async-native, Pydantic validation, auto OpenAPI `/docs`, first-class DI — fits
   an I/O-bound RAG API.
2. **What does `async` improve?** Concurrency while *waiting* on DB and provider I/O; more
   simultaneous in-flight requests per process.
3. **CPU-heavy PDF parsing in the event loop?** It blocks that worker. Ingestion is offloaded to a
   `BackgroundTask`, but that task still runs in the process — the honest scaling caveat.
4. **Sync ML model in an async route?** The cross-encoder `predict` is synchronous and, during
   `/chat`, runs inline — it can block the event loop for its duration. Bounded because only ≤20
   candidates are reranked; at scale, move to a worker/pool.
5. **When thread pools/workers?** When CPU work (OCR, rerank, parsing) must not block request I/O —
   i.e., under real concurrency. Production splits ingestion to workers (`13`, `26`).
6. **DB sessions created/released?** Per request via `get_db`; committed at the end of `/chat`;
   duplicate-poll path explicitly closes the session between sleeps to free the pooled connection.
7. **Uncaught exception?** `UnhandledErrorMiddleware` → JSON 500 *with* CORS headers; logged.
8. **OpenAPI generation?** Automatic from Pydantic models + routes at `/docs`. **[LIMIT]** Not every
   route has a rich `summary`/`description` (polish item).
9. **Rate limiting?** In `/chat` before retrieval, DB-backed, per session + per IP (`rate_limit.py`).
10. **Idempotency?** Unique `query_audit_log.idempotency_key = {session}:{turn_seq}`; duplicate
    INSERT → `IntegrityError` → poll for the original answer.

**Panel line on async:** "Async buys concurrency on I/O waits — DB and provider calls — not CPU
speed. OCR, PDF parsing, and local inference are CPU-bound and can block the process, so at scale
they belong in worker processes or execution pools, which is exactly where my production plan moves
ingestion."

### Gunicorn/serving
`startup_unix.sh`: `alembic upgrade head` then `gunicorn -k uvicorn.workers.UvicornWorker -w
${WEB_CONCURRENCY:-4} --preload --timeout 120 --keep-alive 120`. `--preload` loads the app (and the
reranker via lifespan) once before forking; 4 workers per container by default.

## Next.js frontend

- **App Router**, two pages: `src/app/page.tsx` (chat) and `src/app/documents/page.tsx` (upload +
  document manager). Shared shell `components/AppShell.tsx`; logic extracted to
  `src/lib/chatCore.js` and `documentsCore.js` so it's unit-testable with `node --test` (no browser).
- **API client:** `getApiBaseUrl()` = `NEXT_PUBLIC_API_BASE_URL` or `http://localhost:6100/api/v1`.
  `postChat` (chat), `uploadDocumentWithProgress` (XHR with progress events), `requestJson`.
- **Polling:** the documents page polls `GET /api/v1/documents/{id}` until status leaves
  `processing` (documented behavior; `documentsCore` merge logic tested).
- **Citations:** `splitCitationMarkers` splits superscript runs; `referenceLines` builds the
  `Sources` list; **never interprets HTML**, so a document can't inject markup via an answer.
- **Server vs client / secrets:** only `NEXT_PUBLIC_*` reaches the browser — and only
  `NEXT_PUBLIC_API_BASE_URL` is exposed, which is not a secret. No API keys are `NEXT_PUBLIC_*`.
  **Panel line:** "Anything a browser needs must be `NEXT_PUBLIC_`, and by definition it's public, so
  no provider key is ever `NEXT_PUBLIC_`. The browser only knows the backend URL."
- **CORS:** because browser JS calls `localhost:6100` cross-origin from `localhost:3000`, the backend
  allow-lists both origins.
- **Responsiveness:** fluid grid + hamburger drawer; `chat-ui.spec.ts` asserts no horizontal overflow
  and no control overlap at 375/768/1024/1440 on both surfaces.

## Chainlit

- `chainlit_app/app/chat.py`: `@cl.on_message` → `BackendChatClient.ask` → `POST
  {BACKEND_URL}/api/v1/chat` with optional bearer token; 202 → "still working" message; renders a
  loading placeholder then replaces it in place.
- `render_answer_with_citations` **mirrors** the backend presenter — it does not re-derive citations;
  it shows the `Sources` list from returned citation metadata and prepends the degraded-mode notice
  when `model_status.mode == "degraded"`. Starters + welcome copy are jargon-free (tested).
- **No RAG logic is duplicated** — it's a thin client of the same contract.

**Why both surfaces (panel line):** "Next.js demonstrates product engineering and document
management; Chainlit demonstrates rapid conversational prototyping. Both consume the same backend
contract, so retrieval, safety, rate limiting, auditing, and citations stay identical — behavioral
parity is the point, and the tests assert it on both."
