# ResumeBell (PHP) ↔ Mediation Server (Python) — Integration Map

Two separate, unmerged codebases, connected only via REST APIs.

```
ResumeBell-PHP/                     MediationServer-Python/
├── api/
│   └── candidates-ingest.php  <──POST── python/mediation_api.py  (/api/process-zip pushes here)
├── includes/functions.php
│   ├── rx_fetch_candidate_contact() ──GET──> /api/candidates/<resume_id>/contact
│   ├── rx_update_candidate_contact()         (saves the response locally)
│   ├── rx_import_candidate_from_data()  <── called BY candidates-ingest.php
│   └── rx_fulfill_mediation_order()   ──POST──> /api/fulfill-order
└── cart.php  (checkout: calls contact retrieval + fulfill-order)
```

## Field mapping (Python → PHP)

`python/resume_pipeline.py: ResumeRecord.to_resumebell_payload()` produces the
exact keys `includes/functions.php: rx_import_candidate_from_data()` expects —
no translation layer needed:

| Field | Python attribute | PHP / JSON key |
|---|---|---|
| Resume ID | `resume_id` | `resume_id` → stored as `id` |
| Synopsis ID | `synopsis_id` | `synopsis_id` |
| Name | `name` | `name` |
| Email | `email` | `email` |
| Mobile | `phone` | `mobile` |
| Location | `location` | `location` |
| Address | `address` | `address` |
| Core Skills | `core_skills` | `core_skills` |
| Supportive Skills | `supportive_skills` | `supportive_skills` |
| Current Designation | `designation` | `designation` |
| Total Experience | `experience` | `experience` |
| Current Company | `current_company` | `current_company` |
| Past Companies | `past_companies` | `past_companies` |
| CTC | `ctc` | `ctc` |
| ECTC | `ectc` | `ectc` |
| Notice Period | `notice_period` | `notice_period` |
| Synopsis | `synopsis` | `synopsis` |

## Endpoints

| Endpoint | Host | Called by | Purpose |
|---|---|---|---|
| `POST /api/process-zip` | Python | you (upload) | Extract a ZIP of resumes, push each to PHP |
| `POST /api/candidates-ingest.php` | PHP | Python | Store one candidate (existing `rx_import_candidate_from_data`) |
| `GET /api/candidates/{resume_id}/contact` | Python | PHP (`cart.php`) | Full contact retrieval at publish/checkout |
| `POST /api/fulfill-order` | Python | PHP (`cart.php`, existing call) | Order/invoice notification |
| `GET /api/synopses` | Python | PHP (existing, optional legacy pull) | Masked candidate list fallback |

All authenticated with a shared `X-API-KEY` header — same value on both sides:
- PHP: `.env` → `MEDIATION_API_KEY`, `MEDIATION_SERVER_URL`
- Python: env vars → `SHARED_API_KEY`, `RESUMEBELL_BASE_URL`

## End-to-end flow

1. Upload a DXN resumes ZIP to Python's `/api/process-zip`.
2. Python extracts fields (existing `resume_pipeline.py` logic, unchanged) →
   generates `resume_id`/`synopsis_id` → pushes each candidate to PHP's
   `api/candidates-ingest.php`.
3. PHP stores it via existing `rx_import_candidate_from_data()` →
   `storage/records.json` + `storage/technologies/<tech>/<id>/metadata.json`.
4. Recruiter sees the synopsis on ResumeBell's existing pages — no changes
   needed there, it already reads local records.
5. Recruiter adds to cart, checks out in `cart.php`.
6. On payment confirmation: PHP calls Python's contact endpoint for any
   candidate missing email/mobile, persists it locally, then builds the
   resume ZIP + GST invoice + email exactly as before.
7. PHP notifies Python via the existing `/api/fulfill-order` call.

Full setup instructions, run commands, and a testing checklist are in
`MediationServer-Python/python/INTEGRATION.md`.
