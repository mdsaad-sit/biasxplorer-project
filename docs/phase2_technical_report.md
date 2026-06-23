# Phase 2 — Technical Report (Engineering + Interview Version)

Generated: 2026-01-29

**Note:** This report is derived from static repository inspection of the codebase. Items marked `[INFERRED]` were not explicit in code and are plausible interpretations. Items marked `[UNCLEAR]` need runtime verification or additional documentation.

---

**1. Executive Summary**

- Purpose: BiasXplorer-Mini is a developer-focused toolkit to detect and correct dataset bias (categorical imbalance) and skewness (continuous distributions) using a file-based workflow.
- High-level flow: Upload → Preview → Select features/column types → Preprocess → Detect → Fix → Visualize → Report.
- Primary tech: Python/Flask backend and React + Vite frontend.

**2. Technology Stack**

- Backend: Python 3.x, Flask, flask-smorest, flask-cors, pandas, numpy, scipy, scikit-learn, imbalanced-learn, reportlab, plotly
  - Key files: [backend/app.py](backend/app.py#L1), [backend/requirements.txt](backend/requirements.txt#L1)
- Frontend: React (Vite), axios, react-plotly.js, Tailwind CSS
  - Key files: [frontend/package.json](frontend/package.json#L1), [frontend/src/App.jsx](frontend/src/App.jsx#L1)
- Storage: Local filesystem under `backend/uploads/`, `backend/corrected/`, `backend/reports/` (no DB)

**3. High-level Architecture**

- Frontend SPA interacts with backend REST endpoints under `/api/*`.
- Backend organized by Blueprints: upload, select, preprocess, bias, report.
- Service layer implements core logic: file I/O, detection, correction, visualization.
  - Key services: `FileService`, `BiasDetectionService`, `BiasCorrectionService`, `SkewnessDetectionService`, `SkewnessCorrectionService`, `VisualizationService` ([backend/resources/\*](backend/resources/)).

**4. Data Flow & Lifecycle**

- Upload: client POST `/api/upload` multipart -> backend saves `uploads/original_<name>` and creates `uploads/working_<name>.csv`.
- Working file: modifications occur in-place on `working_` (preprocess) or via `fixing_` copies for sequential corrections.
- Corrected outputs: stored as `uploads/fixing_<name>` or in `corrected/` as appropriate, downloadable via `/api/corrected/download/<filename>`.
- Reports: PDF generated in `backend/reports/` and served via `/api/reports/download/<filename>`.

**5. API Summary (derived)**

- See `docs/openapi.yaml` for an OpenAPI 3.0 skeleton produced from code.
  - Key endpoints include: `/api/upload`, `/api/preview`, `/api/preprocess`, `/api/column-types`, `/api/features`, `/api/bias/detect`, `/api/bias/fix`, `/api/bias/visualize`, `/api/skewness/detect`, `/api/skewness/fix`, `/api/skewness/visualize`, `/api/reports/generate`, `/api/corrected/download/{filename}`.
  - Mapping doc: [FRONTEND_BACKEND_API_MAPPING.md](FRONTEND_BACKEND_API_MAPPING.md#L1)

**6. Detailed Endpoints (selected)**

- `POST /api/upload` — multipart form `file` required. Creates `original_` and `working_` copies. Response includes `original_file_path`, `working_file_path`, and `file_path`.
  - Implementation: [backend/resources/upload_routes.py](backend/resources/upload_routes.py#L1)
- `POST /api/preview` — JSON body `{ file_path }`. Returns `columns`, `preview` rows (10), and `missing_values` counts.
  - Implementation: [backend/resources/upload_routes.py](backend/resources/upload_routes.py#L1)
- `POST /api/preprocess` — JSON `{ file_path, selected_columns?, fill_strategies? }`. Applies sequential column strategies (`keep`, `remove`, `mean`, `median`, `mode`) and modifies working file in-place. Returns detailed statistics and `file_path`.
  - Implementation: [backend/resources/preprocess_routes.py](backend/resources/preprocess_routes.py#L1)
- `POST /api/bias/detect` — JSON `{ file_path, categorical?, selected_columns? }`. Uses `BiasDetectionService.detect_imbalance` and returns per-column distributions and severity.
  - Implementation: [backend/resources/bias_routes.py](backend/resources/bias_routes.py#L1)
- `POST /api/bias/fix` — JSON `{ file_path, target_column, method, threshold?, categorical_columns?, is_first_fix? }`. Methods: `oversample`, `undersample`, `smote`, `reweight`. Creates/uses `uploads/fixing_<name>` and returns before/after distributions and metadata.
  - Implementation: [backend/resources/bias_routes.py](backend/resources/bias_routes.py#L1)
- `POST /api/reports/generate` — JSON `{ bias_summary, correction_summary, visualizations }`. Assembles a PDF with reportlab and embedded charts (base64). Returns `api/reports/download/<filename>` path.
  - Implementation: [backend/resources/report_routes.py](backend/resources/report_routes.py#L1)

**7. Frontend Flow & State**

- Multi-step Dashboard: Upload → Preview → Column classification → Feature selection → Preprocess → Detect → Fix → Visualize → Report.
- Local persistence: `usePersistedState` stores keys in `localStorage` (e.g., `dashboard_workingFilePath`, `dashboard_selectedColumns`, `dashboard_biasResults`) — see [frontend/src/hooks/usePersistedState.js](frontend/src/hooks/usePersistedState.js#L1).
- Calls use `http://localhost:5000` (backend) and expects JSON/Blob responses.

**8. Backend Services & Logic**

- `FileService` — dataset I/O: read CSV/Excel, save CSV, preview helpers. (See `backend/services/file_service.py`.)
- `BiasDetectionService` — compute class distribution and severity thresholds. Severity logic implemented in `bias_routes.py`.
- `BiasCorrectionService` — orchestrates oversample/undersample/SMOTE/SMOTENC and reweight; validates target column and method; returns metadata (class_weights, categorical_columns).
- `SkewnessCorrectionService` — transformations (log, sqrt, power, Yeo-Johnson, QuantileTransformer) applied in `correct_multiple_columns`.
- `VisualizationService` — produces Plotly figure dicts and base64-encoded PNGs for PDF embedding.

**9. Data Models & Formats**

- Primary artifacts: CSV/Excel files saved to disk. Working convention:
  - `uploads/original_<basename>.<ext>` — original uploaded file
  - `uploads/working_<basename>.csv` — working dataset (CSV)
  - `uploads/fixing_<basename>` — intermediate corrected versions created during fixes
  - `corrected/` — (used by some visualize code paths)
  - `reports/report_<ts>.pdf`
- JSON exchange: variable shapes, often dictionaries with distributions, before/after counts, and file path strings.

**10. Security & Validation**

- Filename/path validators are implemented: `FileValidator.validate_filename` and `PathValidator.validate_upload_path` to prevent path traversal and restrict to `uploads/` and `corrected/`.
  - Files: [backend/utils/validators/file_validator.py](backend/utils/validators/file_validator.py#L1), [backend/utils/validators/path_validator.py](backend/utils/validators/path_validator.py#L1)
- No authentication or authorization present; endpoints are public (developer/dev environment assumption).
- CORS is enabled for `http://localhost:5173` in `app.py`.

**11. Deployment & Run Instructions (inferred from README)**

- Backend (dev):

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate  # Windows PowerShell
pip install -r requirements.txt
python app.py  # or set FLASK_APP and flask run
```

- Frontend (dev):

```bash
cd frontend
npm install
npm run dev
```

[UNCLEAR] exact env var usage or production Docker configs — none found in repo; likely a development-only setup.

**12. Testing & Quality**

- No automated unit tests or CI configs detected in scanned files (no `tests/`, `.github/workflows`, or `pytest` configs).
- Some debug `print` statements remain in routes (`bias_routes.py`), indicating development logging rather than structured logging.

**13. Performance, Scalability & Concurrency**

- Design is single-node file-based; concurrent multi-user usage risks race conditions when multiple requests modify the same `working_` or `fixing_` files.
- Suggested scaling: introduce a backing datastore (S3 + RDS / object storage + DB), or per-session namespacing and file locks.

**14. Known Issues & Technical Debt**

- No authentication/authorization.
- In-place modifications of `working_` file (preprocess) are destructive; no versioning or rollback.
- Sequential `fixing_` logic relies on `is_first_fix` flag; may be error-prone for concurrent fixes.
- Debug `print` statements in production paths.
- No tests or CI.

**15. Recommendations & Next Steps**

- Short term (low effort):
  - Replace ad-hoc `print` logging with structured logging (Python `logging`) and configurable log level.
  - Add basic unit tests for `FileService`, `BiasDetectionService`, and `BiasCorrectionService` (small CSV fixtures in `tests/`).
  - Harden file operations: atomic save (write to tmp + move) and file locking or per-session file prefixes.
- Medium term:
  - Add authentication (API key or OAuth) and restrict file access per user/session.
  - Move file storage to object storage (S3 / MinIO) and store metadata in a relational DB to support multi-user workflows.
  - Add CI/CD pipeline (`.github/workflows`) and linting (flake8/black).
- Long term:
  - Replace in-memory Flask app stores with persistent metadata store; add job queue for heavy operations (Celery/RQ).

**16. Unclear / Inferred Items (need verification)**

- [UNCLEAR] Are `corrected/` and `uploads/` both used as final outputs? Code uses both — verify runtime behavior.
- [UNCLEAR] Exact error response shapes beyond simple `{"error": "..."}` — frontend expects `err?.response?.data?.error` per mapping doc.
- [INFERRED] Frontend dev origin: `http://localhost:5173` (from `app.py` CORS and Vite default).
- [INFERRED] Some endpoints accept either `uploads/<file>` or plain filename — code handles both; confirm frontend always uses `uploads/` prefixes per mapping.

---

Appendix: Key code locations

- App factory: [backend/app.py](backend/app.py#L1)
- Upload & Preview: [backend/resources/upload_routes.py](backend/resources/upload_routes.py#L1)
- Preprocess: [backend/resources/preprocess_routes.py](backend/resources/preprocess_routes.py#L1)
- Select / Column types: [backend/resources/select_routes.py](backend/resources/select_routes.py#L1)
- Bias & Skewness routes: [backend/resources/bias_routes.py](backend/resources/bias_routes.py#L1)
- Reports: [backend/resources/report_routes.py](backend/resources/report_routes.py#L1)
- OpenAPI skeleton: `docs/openapi.yaml`
- API mapping doc: `FRONTEND_BACKEND_API_MAPPING.md`

---

If you'd like, I can now:

- Expand `docs/openapi.yaml` with concrete `components/schemas` and example bodies, or
- Begin generating interview-friendly artifacts (STAR stories + Q/A) from this report, or
- Run a quick validation script to confirm `docs/openapi.yaml` syntax.

Which should I do next?
