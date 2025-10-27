# Repository Guidelines

## Project Structure & Module Organization
- `backend/app/`: FastAPI service split into `core/` (config, security), `models/` (SQLAlchemy ORM), `routers/` (API endpoints), `schemas/` (Pydantic DTOs), and `services/` utilities. Tests reside in `backend/tests/`.
- `frontend/src/`: Vue 3 + Element Plus client; route views live in `pages/`, shared UI in `components/`, composables in `stores/` and `api/`.
- `docs/`: Product/design references (`ai_lab_platform_plan.md`) and process docs.
- `storage/`: Default local file store created at runtime; safe to clear in dev.

## Build, Test, and Development Commands
- **Backend venv setup**: `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- **Run backend API**: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`
- **Backend tests**: `python -m pytest backend/tests` (extend suites as features land).
- **Frontend install**: `npm install` (configure internal registry if offline).
- **Frontend dev server**: `npm run dev` (proxies `/api` to http://localhost:8000).

## Coding Style & Naming Conventions
- Python: PEP 8, 4-space indent, snake_case functions, PascalCase models (`SubmissionFile`), RESTful router paths. Keep business logic in services, not routers.
- TypeScript/Vue: 2-space indent, Composition API with `<script setup>`, PascalCase components (`AssignmentDetailPage.vue`), camelCase composables. Group styles in `<style scoped>`.
- Prefer type hints, explicit imports, and descriptive filenames. Shared constants should live in `core/` or `utils/`.

## Testing Guidelines
- Backend uses pytest; mirror module names (e.g., `tests/test_submissions.py`). Cover edge cases: upload limits, role-based access, grading transitions.
- Frontend tests (Vitest/Cypress) should live beside components (`Component.spec.ts`) or under `src/__tests__/`.
- Document coverage gaps in PR descriptions until automated reporting is enabled.

## Commit & Pull Request Guidelines
- Write concise, imperative commit messages: `Add assignment grading API`, `Fix Vue auth guard`.
- PR checklist: summary of changes, test evidence (`pytest …`, `npm run dev` smoke), screenshots/GIFs for UI changes, linked issue/task IDs, and regression considerations.
- Ensure lint/tests pass before requesting review; involve module owners when touching backend + frontend simultaneously.

## Security & Configuration Tips
- Store secrets in `.env`; required keys: `DATABASE_URL`, `JWT_SECRET_KEY`, `FILE_STORAGE_ROOT`, `TEMP_STORAGE_ROOT`, `CORS_ORIGINS`.
- Dev default uses SQLite; production should configure PostgreSQL, hardened JWT secrets, and HTTPS.
- Uploaded files land in `storage/ai-course/`; enforce extension whitelists per assignment and integrate antivirus scanning in production.
