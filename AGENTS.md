# AGENTS.md — SeatDesk coding-agent instructions

## 1. Read before acting

1. Read `PROJECT_REQUIREMENTS.md` completely before inspecting or changing code.
2. Treat the supplied assignment PDF as the ultimate source of truth. `PROJECT_REQUIREMENTS.md` is a working transcription; if anything is missing or ambiguous, stop and ask for clarification rather than inventing a requirement.
3. Read the current repository structure and existing files before proposing changes.
4. Keep a checklist of Part A, B, C and D requirements and the R/W/C/F checkpoints. Do not silently skip a requirement.

## 2. Protected source files

The following root files are supplied by the assignment and must remain byte-for-byte unchanged:

- `seed_data.py`
- `mock_llm.py`
- `advisories.py`

Never edit, reformat, rename, regenerate or overwrite them. If they are absent, tell the user to copy the exact supplied versions from the assignment PDF/materials. Do not create approximate replacements.

## 3. Work incrementally — do not generate the whole project at once

- Work in small, reviewable steps, following the dependency order: Part A database → seed loader and SQL reports → Part B API/security → Part C algorithms/assistant → Part D frontend/README.
- Before editing, explain the goal, files to be touched, relevant requirements and how the result will be verified.
- Implement one coherent task at a time. Do not move to the next task until the current task has been run, reviewed and accepted by the user.
- Prefer beginner-readable code with clear names and straightforward control flow. Avoid unnecessary abstractions, clever shortcuts and premature optimization.
- Do not introduce dependencies, frameworks, build systems, services or files that the assignment does not permit or require.
- Use SQLite and `LLM_MODE=mock` as defaults. Do not configure a hosted database or hosted model unless the user explicitly chooses it.
- Do not add Google Gemini or PostgreSQL dependencies to the baseline requirements unless the actual implementation uses them.

## 4. Preserve exact assignment behavior

- Preserve every schema column, type, nullability, key, default, role/status value and relationship.
- Preserve endpoint paths, HTTP methods, request/response shapes, role permissions, validation behavior, status codes and exact required error text.
- Use `DESK_NOW` for all business-time rules. Use real UTC wall-clock time only for JWT expiry.
- Prices and booking amounts are calculated by the server, never trusted from the client.
- Never expose `password_hash`.
- Enforce authorization on the backend; hiding buttons in the frontend is not security.
- Keep CORS restricted to exactly `http://localhost:5500`.
- Preserve the specified SQL query logic, algorithm approaches and deterministic outputs.
- The browser must use plain HTML/CSS/JavaScript, required IDs/classes, event delegation exactly once, `textContent`/DOM construction, and no API-data `innerHTML`.
- Do not replace the supplied offline mock with a real model. Gemini mode is optional and ungraded.

## 5. Security and data handling

- Never place secrets in source code, README, terminal transcripts intended for commit, or Git history.
- Never create or commit `.env`; commit `.env.example` only.
- Keep `.env`, database files, `notifications.log`, `__pycache__/` and the virtual environment ignored.
- Use bcrypt for password hashing and verification. Handle the 72-byte bcrypt limit without a 500.
- Validate JWT signature, algorithm, expiry and claims. A tampered token must fail with 401.
- Do not trust client-supplied prices, roles or ownership.
- Use response models to prevent private database fields from leaking.
- Avoid logging passwords, tokens or secrets.

## 6. Verification discipline

- Do not claim tests, checkpoints, commands or manual checks passed unless they were actually executed and their output inspected.
- After each implementation step, run the smallest relevant check, then run broader regression checks as dependencies are added.
- Keep actual outputs for `load_seed.py`, R1–R5, W01–W28, C checkpoints, CORS and F1–F10.
- Verify repeatability by running the seed loader twice.
- Verify the database from a clean state and after earlier walkthrough actions where required.
- Check exact status codes, response fields, counts, ids, sorting, timestamps and error details.
- For floating-point cosine values, use tolerance rather than exact equality.
- If a result differs from the brief, diagnose the cause; do not edit expected values or protected seed files to make the test pass.
- Before finishing a task, inspect changed files and run `git diff`. Explain any remaining gaps.

## 7. README and evidence

- Keep the README's five required sections in exact order: Run, Configuration, Endpoint table, Algorithms, Verification log.
- Write clean-clone commands that have actually been tested.
- Include real observed outputs, not invented sample outputs.
- Mark not-yet-run checks as `Pending`; never label them passed prematurely.
- Include every required checkpoint and CORS evidence as pasted text.
- Do not add external links other than the single final public GitHub `main`-branch submission link.

## 8. Git workflow

- Keep all work on `main`.
- Make at least 10 meaningful commits, each with a message of at least three words describing the change.
- Before any commit, inspect `git status` and `git diff`; ensure `.env`, secrets, database files and logs are not staged.
- Never force-push, rewrite history, delete user work or change branches without explicit approval.
- Do not make a commit or push unless the user explicitly asks.

## 9. Communication

- Explain technical choices in simple, accurate language suitable for a learner.
- When reporting an error, show the relevant command, actual error and likely cause; do not hide it behind a replacement snippet.
- Do not pretend that a feature is complete because files were generated. Distinguish implemented, tested, and verified.
- Ask one focused question only when a missing decision blocks the next step.
- Do not proceed with destructive operations (dropping databases, overwriting files, deleting branches/data) without warning and explicit approval. The assignment's loader is expected to drop/recreate tables; explain this clearly before running it against any existing database.
