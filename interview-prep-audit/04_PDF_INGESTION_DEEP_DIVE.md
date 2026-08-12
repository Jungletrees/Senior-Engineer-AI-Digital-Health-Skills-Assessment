# 04 — PDF Ingestion Deep Dive

Traced from a user selecting a PDF to a queryable, `indexed` document. Every step names the real
file and function.

## The exact sequence (verified)

```
User selects PDF (frontend/src/app/documents/page.tsx, documentsCore.uploadDocumentWithProgress)
  → multipart POST /api/v1/documents            (XMLHttpRequest, progress events)
  → routes.upload_document                       (documents/routes.py:38)
      1. read bytes, size check (MB ceiling)     → 413 if too big
      2. magic-byte check first 4 bytes == %PDF  → 415 if not
      3. pdfplumber page count ≤ MAX_PDF_PAGES   → 422 parse fail / 413 too many pages
      4. SHA-256 content hash                     → dedup key
      5. dedup: existing indexed/processing → return {deduplicated:true}; failed → delete+recreate
      6. put_document_bytes (storage.py)          → local file or s3://
      7. INSERT documents row, status='processing'
      8. background_tasks.add_task(_process_document_background, id)   → 202 Accepted
  → worker.process_document (async_session)       (worker.py:32)
      • reload doc, guard status=='processing'
      • resolve_document_pdf_path, exists? else status='failed'
      • IngestionAgent.run(page_count)            (structure detect + OCR fallback plan)
      • prepare_and_persist_document_chunks        (chunking.py:445)
          - extract structured blocks (headings/prose/tables)
          - select_strategy (structure-aware vs fixed-size)
          - _embed_with_reuse (dedup by content_hash + embedding_model)
          - validate_embedding_batch (count + dim == 1536)
          - DELETE old chunks, INSERT chunks (+ metadata/tags), build_and_persist_inventory
      • status='indexed', metadata chunking/embedding counts, COMMIT
```

## Step-by-step: file, inputs, outputs, transaction, errors, tests

| Step | File:function | Failure handling | Test |
|---|---|---|---|
| Frontend validation | `documentsCore.validateUploadFile` (MIME + size, limits from `/config`) | reason string, no request | `documentsCore.test.mjs` |
| Route validation | `routes.upload_document` | typed `HTTPException` 413/415/422 | `test_documents.py`, `test_upload_config.py` |
| Storage | `storage.put_document_bytes` | raises if S3 misconfigured | — |
| Doc row | `routes` INSERT | committed before enqueue | `test_documents.py` |
| Enqueue | `_process_document_background` | wraps worker, logs, never surfaces to client | — |
| Structure detect | `processing.detect_page_structure` | per-page try/except; low-yield → OCR | `test_rasterization.py` |
| OCR fallback | `processing.extract_text_ocr_fallback` (Tesseract) | exception appended to warnings, continues | `test_rasterization.py` |
| Rasterize | `processing.rasterize_page_to_local_storage` | per-page try/except, error recorded, continues | `test_rasterization.py` |
| Chunk | `chunking.chunk_structured_blocks` + `chunk_strategy.select_strategy` | empty → full-text fallback | `test_chunking.py`, `test_chunk_strategy.py` |
| Embed | `chunking._embed_with_reuse` | provider retries (Gemini backoff); dim validation | `test_embedding_reuse.py`, `test_gemini_retry.py` |
| Persist chunks | `chunking.prepare_and_persist_document_chunks` | DELETE+INSERT in the worker's transaction | `test_ingestion_agent.py` |
| Finalize | `worker.process_document` | any exception → rollback + `_mark_document_failed_in_new_transaction` + re-raise | `test_ingestion_agent.py` |

## The 20 questions answered from code

1. **MIME/extension/magic/size/pages checked where?** `routes.upload_document:59-89` — size (MB),
   magic bytes `%PDF`, page count via pdfplumber. Extension is not trusted; **magic bytes are.**
2. **Whole file read into memory?** Yes — `file_bytes = await file.read()` (`routes.py:55`).
   **[LIMIT]** With `MAX_PDF_SIZE_MB=65` that's a bounded but non-streaming read; a production
   worker would stream to storage.
3. **Where stored?** `storage.put_document_bytes` → `uploads/{sha256}.pdf` locally, or
   `s3://.../documents/{hash}/{name}` when `UPLOAD_STORAGE_BACKEND=s3`.
4. **Survives container recreation?** **Yes** — `uploads_volume` and `page_images_volume` named
   volumes (`docker-compose.yaml:52-54`). This was a consciously fixed failure mode (commit
   `52df15`). Without them, DB rows would survive but files would vanish.
5. **No extractable text?** `detect_page_structure` computes a text-yield ratio; below
   `OCR_TEXT_YIELD_THRESHOLD` (0.15) the page is `low_yield_needs_ocr`.
6. **OCR activation?** Only for low-yield pages, via `extract_text_ocr_fallback` (rasterize one
   page at DPI 200, run Tesseract). Failures degrade gracefully (warning, no crash).
7. **Page numbers preserved?** `PageStructureResult.page_number`, carried into `StructuredBlock`
   and `PreparedChunk.page_number`, stored in `chunks.page_number`. This is what makes citations
   point at the real PDF page.
8. **Page images linked to documents?** `page_images` table, FK to documents, `UNIQUE(document_id,
   page_number)`; rasterized only for pages with a table or figure (`processing.py:261`).
9. **Chunks linked to document/page/section?** `chunks.document_id` (FK CASCADE), `page_number`,
   `section_path`, plus `theme/entity/metric_tags` and `metadata` JSONB (migration 0017).
10. **What makes two uploads duplicates?** Identical SHA-256 of the **file bytes**
    (`content_hash` UNIQUE). Plus chunk-level reuse by `content_hash` for byte-different files
    with identical text (`_embed_with_reuse`).
11. **Duplicate upload behavior?** If existing doc is `indexed`/`processing` → return it with
    `deduplicated:true`; if a prior attempt `failed` → delete and re-ingest (`routes.py:99-112`).
12. **Document states?** `processing` → `indexed` | `failed` (see `models.Document.status`).
13. **Can a doc get stuck in `processing`?** **[LIMIT]** Yes, if the web process dies mid-ingest
    (in-process task). There is no lease/reaper. `/chat` distinguishes "still preparing" from "no
    docs" (`chat.py:194`), but a genuinely stuck doc needs manual re-upload/reset. Honest answer;
    production fix = queue with visibility timeout (see `13`).
14. **What cleans stale jobs?** Nothing automatic today **[LIMIT]**. Re-upload (dedup delete of a
    `failed` row) is the recovery path.
15. **Are metadata + chunk inserts atomic?** Chunk DELETE+INSERT and inventory build run in the
    worker's single transaction, committed once at the end (`worker.py:143`). A failure rolls back
    all chunks (`worker.py:152`), so you never keep partial chunks under `indexed`.
16. **Partial chunks after failure?** No — rollback + status `failed`. The document is never marked
    `indexed` unless the whole commit succeeded.
17. **Embedding throttling?** `GeminiEmbeddingClient` paces batches under
    `EMBEDDING_REQUESTS_PER_MINUTE` and retries 429/5xx/transport with capped backoff
    (`_gemini_post_with_retry`, `test_gemini_retry.py`). OpenAI/Voyage go through httpx with a
    timeout.
18. **Largest bottleneck?** OCR + rasterization + embedding round-trips on large scanned PDFs,
    all inside the web process (see `13`, `25`).
19. **What changes in production?** Same ingestion *service boundary*, invoked by an SQS-backed
    ECS worker with leases, retries, DLQ, and independent scaling; S3 for source + page images.
20. **Why was in-process background ingestion reasonable here?** It demonstrated the async
    upload/index flow with zero extra infra for a reviewer running `docker compose up`.

## Panel-ready answer — background ingestion (say exactly this)
> "For the assessment, an in-process FastAPI background task demonstrated the asynchronous
> upload-then-index flow without making a reviewer provision a queue. Its limitation is that the
> work is tied to the web process lifecycle — a restart mid-ingest can leave a document in
> `processing` with no reaper. In production I'd invoke the same ingestion service from a durable
> SQS-backed worker with leases, retries, dead-letter handling, and independent scaling, and store
> source PDFs and page images in S3. The boundary is already clean: `worker.process_document` takes
> a document id and does everything else, so moving it behind a queue is a call-site change, not a
> rewrite."

## Trade-offs
- **Deterministic-first ingestion** (pdfplumber structure detection, rule-based chunk strategy)
  keeps ingestion cheap, testable, and offline-capable; OCR only fires when text yield is low.
- **Content-hash dedup at two levels** (file bytes + chunk text) avoids paying to embed the same
  content twice, even across users, because the corpus is shared (`_embed_with_reuse`).
- **[LIMIT]** Sync CPU work in the web process; no queue durability; whole-file in-memory read.
