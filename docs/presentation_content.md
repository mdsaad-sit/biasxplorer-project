# BiasXplorer-Mini — Project Presentation

## Title Slide

- Project: BiasXplorer-Mini
- Tagline: Detect, correct and report dataset bias and skewness with an easy file-based workflow
- Author: BiasXplorer Team
- Date: January 2026

---

## Executive Summary

BiasXplorer-Mini is a lightweight toolkit for data practitioners to detect and correct dataset bias (categorical imbalance) and skewness (continuous distributions). It provides a guided, file-based pipeline: Upload → Preview → Select → Preprocess → Detect → Fix → Visualize → Report. The goal is to make bias discovery and remediation accessible without heavy infrastructure.

Key benefits:

- Rapid evaluation of fairness risks in tabular datasets
- Simple remediation options (oversample, undersample, SMOTE, reweight, transformations)
- PDF report generation with embedded visualizations for stakeholders

---

## Problem Statement

- Many ML projects suffer from imbalanced classes and skewed features that harm model fairness and performance.
- Teams often lack a practical, repeatable workflow to surface and fix these issues during data exploration.
- BiasXplorer-Mini fills this gap with a developer-friendly, reproducible pipeline that produces artifacts (corrected CSVs and PDF reports) for audit and handoff.

---

## Technology Stack

- Backend: Python, Flask, flask-smorest, pandas, numpy, scipy, scikit-learn, imbalanced-learn, plotly, reportlab
- Frontend: React + Vite, axios, react-plotly.js, Tailwind CSS
- Storage: Local filesystem (`uploads/`, `corrected/`, `reports/`) — easy to deploy and developer-centric

---

## Architecture Overview

- Frontend SPA calls backend REST endpoints under `/api/*`.
- Backend organized into Blueprints (upload, select, preprocess, bias, reports) and a service layer (FileService, BiasDetectionService, BiasCorrectionService, SkewnessCorrectionService, VisualizationService).
- State: files on disk + small in-memory stores (selected features, column types). No external DB in current design.

Diagram (one-line): Frontend (React) → HTTP → Backend (Flask Blueprints) → Filesystem (uploads/corrected/reports)

---

## Data Flow (Workflow)

1. Upload: Client uploads CSV/XLSX → backend saves `original_<name>` and `working_<name>.csv`.
2. Preview & Select: Inspect columns and choose target/features; mark column types (categorical/continuous).
3. Preprocess: Fill/remove missing values per-column; dedupe rows — modifies `working_` in-place.
4. Detect: Run categorical imbalance detection and continuous skewness analysis.
5. Fix: Apply oversample/undersample/SMOTE/reweight for categorical targets; apply log/sqrt/Yeo-Johnson/Quantile transforms for skewed continuous columns. Corrections saved as `fixing_` or in `corrected/`.
6. Visualize & Report: Generate Plotly charts and embed base64 images into a PDF report for download.

---

## API Summary (developer view)

- POST `/api/upload` — multipart `file` → returns `original_file_path`, `working_file_path`
- POST `/api/preview` — `{ file_path }` → `columns`, `preview`, `missing_values`
- POST `/api/preprocess` — `{ file_path, selected_columns?, fill_strategies? }` → preprocessing summary
- POST `/api/column-types` — `{ file_path, categorical, continuous }` → persists column types in-memory
- POST `/api/features` — `{ file_path, selected_features }` → persists selection in-memory
- POST `/api/bias/detect` — `{ file_path, categorical? }` → per-column imbalance statistics
- POST `/api/bias/fix` — `{ file_path, target_column, method, ... }` → corrected file, before/after
- POST `/api/bias/visualize` — `{ before_path, after_path, target_column }` → charts
- POST `/api/skewness/detect` and `/api/skewness/fix` — continuous analysis and fixes
- POST `/api/reports/generate` — `{ bias_summary, correction_summary, visualizations }` → PDF report path

Reference: See `docs/openapi.yaml` for a machine-readable skeleton of the API.

---

## Demo Steps (for a 10–15 minute demo)

1. Open the app and go to Upload.
2. Upload `Sample_Dataset.csv`.
3. Preview columns, mark `gender` as categorical and `age` as continuous.
4. Run preprocessing (fill strategies: mode for `gender`, mean for `age`).
5. Detect bias on `gender` (observe severity).
6. Apply `smote` or `reweight` to fix imbalance; show before/after charts.
7. Detect and fix skewness on `income` with a log transform; show histograms.
8. Generate and download PDF report to show embedded visuals and summaries.

---

## Key Findings & Recommendations

- Short term:
  - Add structured logging and replace `print` statements.
  - Add unit tests for core services and CI pipeline.
  - Use atomic file writes and per-session file names to reduce risk of accidental overwrite.
- Medium term:
  - Add authentication and user/session scoping for multi-user safety.
  - Move storage to object storage (S3/MinIO) and add a metadata DB to enable concurrent workflows and audit trails.
- Long term:
  - Introduce a job queue for expensive operations and consider containerized deployment with autoscaling for heavy usage.

---

## Risks & Limitations

- Current file-based, in-memory stores are not production-ready for concurrent multi-user scenarios.
- No authentication or access control; not suitable for sensitive production datasets without hardening.

---

## Contact & Next Steps

- Repo: `README.md` describes developer run steps
- To finalize: (1) confirm content placement in your DOCX template (placeholder names), (2) run `scripts/fill_presentation.py` to produce `Project presentation - Filled.docx`, (3) review the generated DOCX and adjust phrasing for slide formatting.

---

_Prepared from code inspection of the BiasXplorer-Mini repository (January 2026)._
