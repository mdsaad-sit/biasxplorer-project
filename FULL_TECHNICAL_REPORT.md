**Executive Summary**

- **Purpose**: BiasXplorer‑Mini is a full‑stack tool for detecting and correcting dataset bias (categorical imbalance and continuous skewness) through an upload → preprocess → detect → fix → visualize → report workflow.
- **Stacks**: Backend Python (Flask + Flask‑Smorest) with Pandas, scikit‑learn, imbalanced‑learn, SciPy, Plotly, reportlab; Frontend React + Vite + Tailwind + Plotly.
- **State & Storage**: File-based persistence under `uploads/`, `corrected/`, `reports/`; ephemeral in-memory stores in Flask `app.config` for selected features and column types.
- **Key Risk Summary**: No authentication, synchronous heavy operations (SMOTE/transformations) in request handlers, no server-side upload size enforcement, in-memory per-process state not safe for multi-worker deployments.

**Repository Entry Points (quick links)**

- Backend app: [backend/app.py](backend/app.py)
- Backend requirements: [backend/requirements.txt](backend/requirements.txt)
- Core routes: [backend/resources/bias_routes.py](backend/resources/bias_routes.py), [backend/resources/upload_routes.py](backend/resources/upload_routes.py), [backend/resources/preprocess_routes.py](backend/resources/preprocess_routes.py), [backend/resources/report_routes.py](backend/resources/report_routes.py)
- Service layer: [backend/services/bias_detection_service.py](backend/services/bias_detection_service.py), [backend/services/bias_correction_service.py](backend/services/bias_correction_service.py), [backend/services/visualization_service.py](backend/services/visualization_service.py)
- Transformers & validators: [backend/utils/transformers/categorical.py](backend/utils/transformers/categorical.py), [backend/utils/transformers/continuous.py](backend/utils/transformers/continuous.py), [backend/utils/validators/path_validator.py](backend/utils/validators/path_validator.py)
- Frontend entry & main pages: [frontend/src/main.jsx](frontend/src/main.jsx), [frontend/src/App.jsx](frontend/src/App.jsx), [frontend/src/pages/Dashboard.jsx](frontend/src/pages/Dashboard.jsx), [frontend/src/pages/ReportPage.jsx](frontend/src/pages/ReportPage.jsx)
- Frontend key components: [frontend/src/components/FileUpload.jsx](frontend/src/components/FileUpload.jsx), [frontend/src/components/DatasetPreview.jsx](frontend/src/components/DatasetPreview.jsx), [frontend/src/components/Visualization.jsx](frontend/src/components/Visualization.jsx)
- Frontend helpers: [frontend/src/hooks/usePersistedState.js](frontend/src/hooks/usePersistedState.js)

**High‑Level Architecture**

- **Client (Browser)**: React SPA orchestrates a 7‑step workflow in `Dashboard.jsx`: Upload → Preview → Select Features → Classify Types → Preprocess → Detect → Fix → Visualize → Report. LocalStorage persists workflow state via `usePersistedState`.
- **Server (Flask)**: App factory registers Blueprints in `app.py`. Each blueprint delegates to a service class in `backend/services/`. File operations performed via `FileService`, detection via `BiasDetectionService` and `SkewnessDetectionService`, corrections via `BiasCorrectionService` and `SkewnessCorrectionService`. Visualization uses Plotly figure dicts serialized to JSON.
- **Data lifecycle**:
  - Upload → saved as `uploads/original_<name>.<ext>` and working copy `uploads/working_<name>.csv`.
  - Preprocess modifies `working_` in-place (still under `uploads/`).
  - Categorical fixes create `fixing_<name>` or save to `corrected/` depending on flow.
  - Reports saved under `reports/` and available for download.

**API Contract: Endpoints, Inputs & Outputs**

- All endpoints accept/return JSON except `POST /api/upload` which is multipart form-data.
- Key endpoint summaries and examples:

1. POST /api/upload

- Purpose: upload CSV/XLS/XLSX
- Request: multipart form field `file`
- Response sample:
  - `{ "original_file_path":"uploads/original_data.csv", "working_file_path":"uploads/working_data.csv", "file_path":"uploads/working_data.csv" }`
- Handler: [backend/resources/upload_routes.py](backend/resources/upload_routes.py)
- Notes: Client UI expects these fields; server uses `secure_filename` and `FileValidator`.

2. POST /api/preview

- Purpose: preview schema & small sample
- Request: `{ "file_path": "uploads/working_data.csv" }`
- Response sample:
  - `{ "columns": ["age","gender"], "preview": [{...}, ...], "missing_values": {"age": 5} }`
- Handler: [backend/resources/select_routes.py](backend/resources/select_routes.py)

3. POST /api/features

- Purpose: store selected features in server memory
- Request: `{ "file_path": "...", "selected_features": ["age","gender"] }`
- Response: `{ "message": "Features selected" }`
- Handler: [backend/resources/select_routes.py](backend/resources/select_routes.py)

4. POST /api/column-types

- Purpose: store column type classification
- Request: `{ "file_path": "...", "categorical": [...], "continuous": [...] }`
- Response: `{ "message": "Column types saved" }`
- Handler: [backend/resources/select_routes.py](backend/resources/select_routes.py)

5. POST /api/preprocess

- Purpose: apply missing-value strategies and dedupe
- Request: `{ "file_path": "...", "selected_columns":[...], "fill_strategies": { "colA":"mean", ... } }`
- Response: `{ "rows_before":N, "rows_after":M, "duplicates_removed":X, "file_path":"uploads/working_..." }`
- Handler: [backend/resources/preprocess_routes.py](backend/resources/preprocess_routes.py)

6. POST /api/bias/detect

- Purpose: compute categorical distributions and severity
- Request: `{ "file_path":"...", "categorical":["gender", ...] }`
- Response sample:
  - `{ "gender": { "Male": 0.75, "Female": 0.25, "severity":"Severe" } }`
- Handler: [backend/resources/bias_routes.py](backend/resources/bias_routes.py)

7. POST /api/bias/fix

- Purpose: correct categorical imbalance
- Request example:
  - `{ "file_path":"uploads/working.csv", "target_column":"gender", "method":"smote", "threshold":0.5, "categorical_columns":["country"], "is_first_fix": true }`
- Response sample:
  - `{ "message":"Bias correction completed", "method":"smote", "before":{...}, "after":{...}, "file_path":"uploads/fixing_data.csv", "columns": { "gender": { "method":"smote", "before":..., "after":... } } }`
- Supported methods: `smote` (and SMOTE‑NC), `oversample`, `undersample`, `reweight`.
- Handler: [backend/resources/bias_routes.py](backend/resources/bias_routes.py)
- Notes: SMOTE requires numeric features; SMOTE‑NC used when categorical feature indices provided (frontend shows a modal to select categorical columns).

8. POST /api/skewness/detect and POST /api/skewness/fix

- Detection uses `scipy.stats.skew`; fix applies `sqrt`, `log`, `power`, `yeo-johnson`, or `QuantileTransformer`.
- Handlers: [backend/resources/bias_routes.py](backend/resources/bias_routes.py) (skew endpoints are in the same module).

9. POST /api/bias/visualize and POST /api/skewness/visualize

- Return Plotly figure JSON or base64 images used by frontend `Visualization.jsx`.
- Handler: [backend/resources/bias_routes.py](backend/resources/bias_routes.py) and [backend/services/visualization_service.py](backend/services/visualization_service.py)

10. POST /api/reports/generate & GET /api/reports/download/<filename>

- Server builds PDF embedding charts (ReportLab + base64 images) and returns download path. Handler: [backend/resources/report_routes.py](backend/resources/report_routes.py)

**Frontend → Backend Mapping**

- See comprehensive mapping: [FRONTEND_BACKEND_API_MAPPING.md](FRONTEND_BACKEND_API_MAPPING.md) — this file enumerates exact component → endpoint calls and sample payloads.
- Frontend uses direct `http://localhost:5000/api/...` calls (Vite proxy configured in `frontend/vite.config.js`), and persists intermediate results in localStorage via `usePersistedState`.

**State Management & Session Handling**

- Volatile session: selections and types stored in `app.config` maps keyed by filename; these are process-local and lost on restart or with multiple workers.
- Recommendation: replace with a small persistent store (Redis or DB) and associate state with a session token.

**Security Assessment (detailed)**

- **Authentication / Authorization**: None — endpoints and file downloads are unauthenticated. Risk: data exposure and unauthorized access.
  - Fix: Add authentication (JWT or session), restrict download endpoints, and implement per-user isolation.
- **Path traversal / file validation**: `FileValidator` and `PathValidator` exist. Verify every route uses these validators; some code paths attempt fallback logic which warrants audit.
  - Fix: centralize path validation; only accept file identifiers (IDs) rather than raw paths where possible.
- **Upload limits**: No server-enforced size limits; the frontend suggests 50MB but can be bypassed.
  - Fix: enforce `MAX_CONTENT_LENGTH` in Flask and validate file sizes on upload.
- **Exception messages**: Some endpoints return raw exceptions to clients (may leak secrets).
  - Fix: centralize error handler, return sanitized messages and log details server-side.
- **Denial of Service**: CPU/memory heavy tasks (SMOTE, QuantileTransformer) executed synchronously; attackers may upload large files to exhaust resources.
  - Fix: require authentication + quotas, offload heavy work to background jobs with rate limiting and worker pool limits.

**Performance & Scalability**

- Current model suits small/medium datasets. For larger datasets:
  - Use background workers (Celery/RQ) for SMOTE and PDF generation.
  - Use chunked reads or Dask for very large CSVs.
  - Replace in-process Flask dev server with a WSGI server (gunicorn/uvicorn) behind a reverse proxy, and use Redis for job/state.
  - Add async endpoints for polling job state.

**Testing & Observability**

- No automated tests found. Action items:
  - Add unit tests for `utils/*` and `services/*`.
  - Add integration tests using Flask test client for each route.
  - Add structured logging (Python logging), and optionally Sentry for error collection.

**Known Functional & UX Notes**

- Frontend expects `working_file_path` and `original_file_path` consistently from upload responses — backend returns these, but keep response stable for backward compatibility.
- The UI performs many client-side transforms and persistent caching; be mindful of stale localStorage values if files are re-uploaded with same filename.
- Preprocess step can remove rows and duplicates — UI indicates this but ensure users confirm destructive actions.

**Priority Remediation Plan (concrete, ordered)**

1. Add server upload size limit and early rejection in `backend/resources/upload_routes.py`.
   - Implementation: set `app.config["MAX_CONTENT_LENGTH"]` and check `request.content_length`.
2. Add centralized error handling middleware to sanitize messages.
   - Implementation: register `app.register_error_handler(Exception, handler)` in [backend/app.py](backend/app.py).
3. Introduce authentication and per-user isolation for uploads and downloads.
   - Implementation: simple JWT or session; store file ownership metadata in DB or Redis.
4. Offload heavy processing to a job queue.
   - Implementation: add Celery + Redis, change `/api/bias/fix` and `/api/skewness/fix` to enqueue jobs and return task IDs; frontend polls status.
5. Replace `app.config` ephemeral stores with Redis keyed by session.
6. Add server-side file-type validation and re-check inside processing endpoints.

**Concrete Quick Fix Example (recommended small patch)**

- Add file size enforcement in upload route and app config (example change to apply):
  - In `backend/app.py`, set `app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024` (50MB).
  - In `backend/resources/upload_routes.py`, before saving, check `if request.content_length and request.content_length > app.config["MAX_CONTENT_LENGTH"]` → return 413 error.

(I can implement this quick fix now and run basic checks if you want.)

**Operational Run Instructions**

- Backend (Windows PowerShell):

```powershell
cd backend
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
# Run in development:
flask run --port 5000
# Or production (example using gunicorn on WSL/Linux):
# gunicorn --bind 0.0.0.0:5000 app:create_app
```

- Frontend:

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

- Dev notes: Vite proxies `/api` to `http://localhost:5000` (see `frontend/vite.config.js`).

**Assumptions & Missing Items (what I inferred)**

- No user accounts exist; application assumed single-user local use.
- Some endpoints return slightly different response fields for compatibility (both `file_path` and `working_file_path`); frontend handles both.
- No tests or CI present — inference: repo is early-stage or intended as demo.

**Deliverables I've Produced**

- Full code scan and mapping (all key backend and frontend routes and services were read).
- This formal technical report including risk, remediation, run steps, and prioritized action plan.

**Options — pick next action**

- A) I will produce a full printable PDF report (formatted) that you can download.
- B) I will implement the quick backend fix: enforce `MAX_CONTENT_LENGTH` and sanitize upload errors (small patch + test).
- C) I will implement authentication scaffolding (JWT) and protect download endpoints (multi-file change).
- D) I will start converting heavy operations to background jobs (enqueue refactor).

Which option do you want me to do next?
