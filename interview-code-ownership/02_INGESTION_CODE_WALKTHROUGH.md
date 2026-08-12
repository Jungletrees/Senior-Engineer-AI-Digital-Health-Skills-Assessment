# 02 — Ingestion Code Walkthrough (PDF → indexed chunks)

**Analogy (12-year-old).** When you hand in a booklet, the librarian first checks it's really a booklet and
not too thick, stamps it with a fingerprint so the same booklet is never filed twice, puts it on the
"being sorted" shelf, and gives you a ticket. Later — after you've walked away — a helper reads every page,
photographs the pages with pictures/tables, cuts the text into index cards, writes a meaning-fingerprint on
each card, files them, and moves the booklet to the "ready" shelf. If the helper trips, the booklet is
stamped "failed" instead of sitting on "being sorted" forever.

**Two-phase design (IMPLEMENTED).** The HTTP request does only *cheap, synchronous validation + a row
insert*, then returns `202 Accepted`. The *expensive* work (parse, OCR, chunk, embed) runs after the
response via `BackgroundTasks`. This keeps upload latency low but is **not durable** — see failure table.

---

## 1. Sequence diagram

```mermaid
sequenceDiagram
  participant U as Browser (documentsCore.js)
  participant API as POST /api/v1/documents<br/>routes.py:38
  participant ST as storage.put_document_bytes
  participant DB as PostgreSQL
  participant BG as BackgroundTasks
  participant W as process_document<br/>worker.py:32
  participant IA as IngestionAgent<br/>ingestion_agent.py:443
  participant CH as prepare_and_persist_document_chunks<br/>chunking.py:445
  participant EMB as Embedding provider

  U->>API: multipart PDF
  API->>API: size(413) / magic %PDF(415) / pages(413/422)
  API->>API: SHA-256 content_hash
  API->>DB: SELECT by content_hash (dedup)
  alt duplicate (indexed/processing)
    API-->>U: 202 {deduplicated:true}
  else new
    API->>ST: store bytes
    API->>DB: INSERT documents(status='processing')
    API->>BG: add_task(process_document, id)
    API-->>U: 202 {id, status:'processing'}
    BG->>W: (after response)
    W->>DB: re-read; guard status=='processing'
    W->>IA: run(page_count) — per-page structure/OCR/raster
    IA-->>W: assessments + page_images persisted
    W->>CH: chunk + embed + insert
    CH->>EMB: batched embeddings (reuse by content_hash)
    CH->>DB: INSERT chunks (embedding + tsv), document_inventory
    W->>DB: UPDATE documents SET status='indexed'
  end
  U->>API: GET /api/v1/documents/{id} (poll status)
```

---

## 2. Step-by-step with exact anchors

| # | Step | Code | Effect |
| --- | --- | --- | --- |
| 1 | Browser upload (XHR w/ progress) | `frontend/src/lib/documentsCore.js` `uploadDocumentWithProgress` | multipart POST |
| 2 | Body-size middleware (72 MB cap) | `security/guardrails.py` `InputValidationMiddleware` (62-97) | 413 before route if body too large |
| 3 | Route entry | `documents/routes.py:38` `upload_document` | reads bytes once (`:54-56`) |
| 4 | **Size** check → 413 | `routes.py:61-65` | rejects > `max_pdf_size_mb` (65) |
| 5 | **Magic-byte** check → 415 | `routes.py:68-73` | `file_bytes[:4] != b"%PDF"` |
| 6 | **Page-count** parse (pdfplumber) → 422 on parse fail | `routes.py:76-83` | cheap page count before persist |
| 7 | Page-count limit → 413 | `routes.py:85-89` | rejects > `max_pdf_pages` (700) |
| 8 | **SHA-256 hash** | `routes.py:92` | `hashlib.sha256(file_bytes).hexdigest()` |
| 9 | **Dedup** lookup | `routes.py:95-112` | if existing `indexed`/`processing` → return `deduplicated:true`; if `failed` → delete + re-ingest |
| 10 | Storage write (local/S3 abstraction) | `routes.py:115-120` → `documents/storage.py` `put_document_bytes` | file on `uploads_volume` |
| 11 | Insert `documents` (`processing`) | `routes.py:123-132` | one row, `content_hash` UNIQUE |
| 12 | Enqueue background task | `routes.py:133` | `background_tasks.add_task(_process_document_background, id)` |
| 13 | Return `202` | `routes.py:135-141` | `{id, status:'processing'}` |
| 14 | Worker entry | `worker.py:32` `process_document` | opens its **own** `async_session` (`:40`) |
| 15 | Re-read + **status guard** | `worker.py:44-66` | proceeds only if still `processing` (idempotent re-dispatch) |
| 16 | Resolve PDF path | `worker.py:68-82` | missing file → `failed` (`file_loading` stage) |
| 17 | Ingestion agent (per-page) | `worker.py:94-98` → `ingestion_agent.py:443` `IngestionAgent.run` | bounded tool-use loop, `max_iter=min(pages+2, ceiling)` |
| 18 | Structure detection | `documents/processing.py:102-135` `detect_page_structure` | tables/figures/text-yield/headings |
| 19 | **OCR fallback** | `processing.py:138-158` `extract_text_ocr_fallback` | pdf2image + pytesseract when text yield < 0.15 |
| 20 | Rasterization | `processing.py:161-192` `rasterize_page_to_local_storage` | 200-DPI PNG for table/figure pages |
| 21 | Page-image persistence | `ingestion_agent.py:678-709` `_persist_page_image` | INSERT `page_images` (unique doc+page) |
| 22 | Structure metadata onto document | `worker.py:99, 210-236` `_apply_structure_metadata` | `documents.metadata` JSONB |
| 23 | Chunking | `chunking.py:358-394` `chunk_structured_blocks` | sliding token windows, size 480, overlap 0.15 |
| 24 | **Embedding (batched + paced)** | `chunking.py` embedding clients (68-355) | batch ≤ `embedding_batch_limit` (40), ≤ 70 req/min |
| 25 | **Embedding reuse** | `chunking.py:213-278` `_embed_with_reuse` | reuse vector by `content_hash` scoped to `embedding_model` |
| 26 | Batch validation | `chunking.py:519-521, 698-714` `validate_embedding_batch` | dimension/shape guard before insert |
| 27 | Insert `chunks` (vector + tsv) | `chunking.py:542-595` | `CAST(:embedding AS vector)`; `content_tsv` auto-generated |
| 28 | Document inventory | `chunking.py:599-609` → `document_inventory.py` | one structured-facts row |
| 29 | **Status → `indexed`** | `worker.py:135-143` | commit flips status + metadata in one txn |
| 30 | Failure → `failed` | `worker.py:146-155, 182-193` | new transaction so a poisoned session still records the error |
| 31 | Client polls | `GET /api/v1/documents/{id}` `routes.py:152-175` | returns `status` + metadata |
| 32 | Delete flow | `routes.py:200-236` `delete_document` | deletes file + row (CASCADE chunks/images) |

**Cache implication after corpus change (LIMITATION).** New uploads/deletes do **not** proactively purge
answer caches; cached answers for the changed corpus can persist until TTL/hygiene. Covered in `08_…`.

---

## 3. Capability table — background ingestion scheduling

| Field | Content |
| --- | --- |
| Abstract capability | Run expensive ingestion after returning the upload response |
| 12-yr-old analogy | Give the ticket now; the helper sorts the booklet later |
| Implementation status | **IMPLEMENTED / TESTED** (`test_documents.py`, `test_ingestion_agent.py`) |
| Entry point | `routes.py:133` `background_tasks.add_task(...)` |
| Exact source | `routes.py:38-141` (route), `worker.py:32-158` (worker) |
| Primary symbols | `upload_document`, `_process_document_background`, `process_document`, `IngestionAgent.run` |
| Upstream caller | FastAPI after the `202` response is sent |
| Downstream calls | `IngestionAgent.run` → `prepare_and_persist_document_chunks` → embedding provider |
| Input data | `document_id: UUID` |
| Output data | side effects: chunks/page_images/inventory rows; `documents.status='indexed'` |
| Algorithm | validate → dedup → store → insert `processing` → (async) parse/OCR/chunk/embed → `indexed` |
| DB effects | writes `documents`, `chunks`, `page_images`, `document_inventory` |
| External effects | filesystem (`uploads_volume`, `page_images_volume`), embedding + ingestion LLM providers |
| Failure behavior | any exception → `failed` in a fresh txn (`worker.py:182-193`); background failure is logged, never surfaced to client (`routes.py:148-149`) |
| Security relevance | upload is a trust boundary — magic-byte + size + page-count checks precede any parsing |
| Performance relevance | CPU-bound parse/OCR/embedding runs **in the API process** (**LIMITATION**: no separate worker pool) |
| Test evidence | `test_documents.py` (validation + status), `test_ingestion_agent.py`, `test_chunking.py` (persistence) |
| Trade-off | `BackgroundTasks` is zero-infra and fine for an assessment; not durable across restarts |
| Production progression | replace with SQS/Celery + dedicated workers; add visibility-timeout requeue (`14_…`) |
| Interview explanation | "Upload does cheap validation and a status insert, returns 202, and schedules the heavy work in-process. It's simple and correct for a demo, but a restart mid-ingest leaves a doc stuck in `processing` — in production I'd move ingestion to a durable queue with retries." |

---

## 4. Required failure analysis (implemented vs proposed)

| Failure | What happens now | Evidence | Recovery |
| --- | --- | --- | --- |
| Not a PDF | 415 at `routes.py:68-73` before any parsing | `test_documents.py` magic-byte case | Implemented |
| Too large | 413 at `routes.py:61-65` (and 413 body-limit earlier) | `test_documents.py`, `test_upload_config.py` | Implemented |
| Too many pages | 413 at `routes.py:85-89` | `test_documents.py` | Implemented |
| Same PDF twice | dedup returns existing (`deduplicated:true`), no re-ingest | `test_documents.py` | Implemented (idempotent by `content_hash`) |
| Text extraction empty | OCR fallback (`extract_text_ocr_fallback`, yield < 0.15) | `test_rasterization.py` | Implemented |
| OCR fails | page marked low-yield; deterministic per-page fallback still chunks available text | `test_ingestion_agent.py` fallback | Implemented (degraded, not fatal) |
| Provider 429 (embeddings) | `_gemini_post_with_retry` (chunking.py:819-880) 7 attempts, backoff to 60s, honors Retry-After | `test_gemini_retry.py` | Implemented |
| Embedding partially succeeds | `validate_embedding_batch` guards shape; a raised error → whole doc `failed` (no half-indexed commit) | `test_chunking.py` | Implemented (atomic per doc) |
| DB commit fails | exception → rollback → `failed` in new txn | `worker.py:146-155` | Implemented |
| App restarts mid-ingest | **doc stuck in `processing`** — no requeue | (none) | **LIMITATION** → durable queue |
| Source file disappears | `failed` with `file_loading` stage | `worker.py:75-82` | Implemented |
| Stuck in `processing` | chat treats it as "preparing", not "no documents" (`chat.py:191-203`) | `test_chat.py::test_document_still_processing_is_not_told_to_upload_first` | Implemented (UX), but no auto-clear |

**Panel line:** "Every synchronous validation failure returns a precise 4xx before we touch storage.
Asynchronous failures always converge to a terminal `failed` status in a fresh transaction — the one gap
is a crash *between* those states, which is exactly the durability a real queue would add."
