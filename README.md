# SeatDesk — Secured Seat-Booking Desk

> Capstone project. All seed data, routes, operators, prices and policies are synthetic and fictional. All amounts are INR.

## Run

> **Verification status:** Local `git clone --branch main` verification passed at `009fff0` (`Python 3.12.10` fresh `.venv`, `pip install -r requirements.txt` with `opentelemetry-api==1.45.2` pinned, `.env.example` → `.env`, `python load_seed.py` twice, Uvicorn on `127.0.0.1:18004`, and `python -m http.server 15504` in `web/` while ports `8000`/`5500` were occupied). Part D reflects screenshot-verified manual checks (`F1`, `F6`), earlier Console-based `sessionStorage` refresh testing, manual Book-button testing on disposable `f9_f10_test.db` (bookings `#111` and `#112` for `INR 620`, leaving `39` seats on Trip `42`), and user-confirmed manual checks (`F2`–`F5`, `F7`, `F8`, `F10`, failed-login `Test B`/`Test C`). Automated Chrome testing remains unavailable (`DevToolsActivePort` `ENOENT`), and public GitHub push/clone remains pending.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python load_seed.py
uvicorn main:app --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root:

```powershell
cd web
python -m http.server 5500
```

Open `http://localhost:5500`. The browser origin must be `localhost`, because the API permits exactly `http://localhost:5500`.

### macOS / Linux / Git Bash

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python load_seed.py
uvicorn main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```bash
cd web
python -m http.server 5500
```

Open `http://localhost:5500`.

## Configuration

The baseline configuration uses a local SQLite database and the offline assistant mock. No database account, API key or network-based AI service is required.

Create `.env` from `.env.example`. Required keys:

| Key | Purpose | Baseline |
|---|---|---|
| `DATABASE_URL` | SQLAlchemy database connection | `sqlite:///./seatdesk.db` |
| `JWT_SECRET` | HS256 token signing secret | Development-only value of at least 32 characters |
| `JWT_EXPIRE_MINUTES` | JWT lifetime | `60` |
| `LLM_MODE` | Assistant implementation | `mock` |
| `GEMINI_API_KEY` | Optional hosted Gemini mode only | blank |

Never commit `.env` or a real secret. `.env.example` must contain safe, runnable development values.

Business-time rules use `DESK_NOW` from `seed_data.py` (`2026-12-01 09:00:00`), not the machine clock. JWT expiry uses real UTC time. The seed loader drops and recreates the project tables; do not run it against a database containing data you need to keep.

SQLite is the default. PostgreSQL is optional and not required for grading. If PostgreSQL is selected, installing explicit primary-key ids does not advance its sequences; reset the sequence for each of the five tables after seeding as described in `PROJECT_REQUIREMENTS.md`.

`LLM_MODE=mock` is the default and is sufficient for all graded assistant requirements. Hosted Gemini mode is optional and ungraded; only configure it if intentionally implemented, and read its key from `GEMINI_API_KEY`.

## Endpoint table

> Complete this table against the implemented API. The contract below is the assignment requirement; update it only if a verified implementation detail requires clarification, not to conceal a mismatch.

| Method | Path | Access | Success | Failure statuses |
|---|---|---|---|---|
| GET | `/health` | Public | 200 | — |
| POST | `/auth/register` | Public | 201 | 400, 422 |
| POST | `/auth/login` | Public | 200 | 401 |
| GET | `/auth/me` | Signed-in user | 200 | 401 |
| GET | `/trips` | Public | 200 | 422 |
| GET | `/trips/{trip_id}` | Public | 200 | 404 |
| POST | `/bookings` | Passenger | 201 | 400, 401, 403, 404, 422 |
| GET | `/bookings` | Passenger (own records) or operator (all) | 200 | 401, 403 |
| POST | `/bookings/{booking_id}/pay` | Owning passenger | 200 | 400, 401, 403, 404 |
| PATCH | `/bookings/{booking_id}/status` | Operator or conductor | 200 | 400, 401, 403, 404, 422 |
| POST | `/bookings/{booking_id}/cancel` | Owning passenger | 200 | 400, 401, 403, 404 |
| GET | `/operator/summary` | Operator | 200 | 401, 403 |
| POST | `/operator/release-stale-holds` | Operator | 200 | 401, 403 |
| GET | `/routes/{route_id}/timetable` | Public | 200 | 404, 422 |
| POST | `/ai/search` | Public | 200 | 422, 502 |
| GET | `/advisories/search` | Public | 200 | 422 |

All errors use the standard JSON shape `{"detail": ...}`. Response models must prevent `password_hash` from appearing in any response.

## Algorithms

| Function | Required approach | Time complexity | Measured work |
|---|---|---:|---:|
| `merge_sorted` | Two-pointer stable merge; ties take from first list | O(n + m) | One pass (`[360, 375, 540, 540, 900, 1320]`, tie-stable) |
| `second_highest_fare` | One pass, track two largest distinct values | O(n) | One pass over 50 seed fares (`1500`; max `1530`) |
| `duplicate_bookings` | One-pass dictionary counts | O(n) | One pass over 110 seed bookings (`4` pairs) |
| `pairs_for_budget_nested` | Compare every i < j pair | O(n²) | `1225` comparisons for 50 fares (`4` pairs @ 1000, `11` pairs @ 1500) |
| `pairs_for_budget_hashed` | One pass with dictionary of earlier indices; sort result pairs | O(n) pass plus result sort | `50` dictionary lookups for 50 fares (`4` pairs @ 1000, `11` pairs @ 1500) |

The hashed implementation performs one dictionary lookup per fare (`budget - fare`) against earlier seen indices instead of comparing every `(i, j)` pair, reducing the 50-fare search from 1,225 pair comparisons to 50 lookups.

- **Free-text search (`C3`):** `TripQuery` defines explicit nullable fields (`origin`, `destination`, `max_fare_inr`, `bus_type` with `| None = None`). `extract_trip_query()` defaults to `LLM_MODE=mock`, calls `mock_parse_trip_request()`, rejects empty/invalid replies, and validates JSON via `TripQuery.model_validate_json()`. `POST /ai/search` returns `200` `{parsed, total, trips}` (first 5 matches sorted by `id` asc, filtered by `>= DESK_NOW`, `total` before limit) or `502` on invalid/empty model replies.
- **Advisory search (`C4`):** `cosine_similarity(a, b)` manually computes `dot / (|a| * |b|)` using Python standard library only, returning `0.0` if either vector has zero magnitude. `GET /advisories/search` validates `q` (`len >= 3`) and `top_k` (`1..8`, default `3`), embeds `q` with `mock_embed()`, ranks against precomputed `mock_embed(title + " " + text)` vectors (`(-score, id)`), and rounds scores to 4 decimals.

## Verification log

**Do not fill this section with assumed successes.** Run the checks against the project and replace each `Pending` with the actual request/command, status and observed key output. If an expected result differs, record the actual result and investigate it.

### Part A — seed loader

- First `python load_seed.py`: `loaded: users=20 routes=10 trips=50 bookings=110 ledger=102`
- Second `python load_seed.py`: `loaded: users=20 routes=10 trips=50 bookings=110 ledger=102`
- Expected exact line each time: `loaded: users=20 routes=10 trips=50 bookings=110 ledger=102`

### Part A — SQL reports

- R1 output (10 rows):
  `('Bengaluru', 'Chennai', 6, 24, 16440)`, `('Bengaluru', 'Hyderabad', 11, 27, 33070)`, `('Chennai', 'Bengaluru', 9, 21, 12230)`, `('Goa', 'Mumbai', 16, 38, 37440)`, `('Hyderabad', 'Bengaluru', 7, 21, 27900)`, `('Hyderabad', 'Pune', 10, 18, 14220)`, `('Mumbai', 'Goa', 7, 17, 15450)`, `('Mumbai', 'Pune', 10, 29, 9730)`, `('Pune', 'Goa', 8, 24, 22100)`, `('Pune', 'Mumbai', 8, 21, 6620)`
- R2 output (2 rows):
  `('AC Seater', 67750)`, `('AC Sleeper', 70000)`
- R3 output (4 rows):
  `(13, 'Bengaluru', 'Hyderabad', 0)`, `(17, 'Hyderabad', 'Bengaluru', 0)`, `(20, 'Hyderabad', 'Bengaluru', 0)`, `(50, 'Hyderabad', 'Pune', 0)`
- R4 output (12 rows):
  `(8, '2026-12-01 08:40:00')`, `(11, '2026-12-01 08:02:00')`, `(14, '2026-12-01 08:34:00')`, `(25, '2026-12-01 08:02:00')`, `(28, '2026-12-01 08:07:00')`, `(58, '2026-12-01 08:41:00')`, `(63, '2026-12-01 08:44:00')`, `(78, '2026-12-01 08:29:00')`, `(104, '2026-12-01 08:36:00')`, `(105, '2026-12-01 08:09:00')`, `(106, '2026-12-01 08:20:00')`, `(107, '2026-12-01 08:21:00')`
- R5 output (2 rows):
  `('charge', 90, 195670)`, `('refund', 12, 12965)`

R3 interpretation: an INNER JOIN returns 46 trips because four trips have no booking. For each of those four trips, `COUNT(*)` after a LEFT JOIN would be 1 because the join emits a NULL-extended row; `COUNT(b.id)` returns 0 because the booking id is NULL.

### Part B — API walkthrough W01–W28

Record the actual status and key response values for every step in order. Full expected values are in `PROJECT_REQUIREMENTS.md`.

| Check | Actual result |
|---|---|
| W01–W04 health, login failure, current user, missing token | W01: 200 `{'status': 'ok'}` (`X-Process-Time=0.001864`); W02: 401 `{'detail': 'Wrong email or password'}` (`X-Process-Time=0.362869`); W03: 200 `{'id': 5, 'email': 'aarav@mail.test', 'full_name': 'Aarav Rao', 'role': 'passenger'}`; W04: 401 `{'detail': 'Not authenticated'}` |
| W05–W07 registration success, duplicate, short password | W05: 201 `token_type='bearer'`; W06: 400; W07: 422 |
| W08–W14 trip listing, filters, pagination, validation and detail | W08: 200 total=40 page=1 limit=10 ids=`[2, 3, 4, 5, 7, 8, 9, 10, 12, 13]` (`X-Process-Time=0.054350`, trip 2 fare=920 seats_left=26); W09: 200 total=4 ids=`[42, 43, 44, 45]`; W10: 200 total=12 ids=`[5, 8, 9, 10, 22, 23, 24, 25, 27, 28]`; W11: 200 total=2 ids=`[42, 43]`; W12: 200 total=40 ids=`[20, 22, 23, 24, 25, 27, 28, 29, 30, 32, 33, 34, 35, 37, 38]`; W13: 422, 422; W14: `/trips/22` 200 seats_left=35, `/trips/999` 404 (`X-Process-Time=0.006806`) |
| W15–W18 role check, operator summary, stale holds and updated summary | W15: 403 `{'detail': 'Insufficient permissions'}`; W16: 200 revenue=182705 `{cancelled:18, completed:16, confirmed:62, held:14}` busiest=`Goa to Mumbai` (38); W17: first 200 released=12 ids=`[8, 11, 14, 25, 28, 58, 63, 78, 104, 105, 106, 107]`, second 200 released=0; W18: 200 revenue=182705 `{cancelled:30, completed:16, confirmed:62, held:2}` busiest=`Goa to Mumbai` (34) |
| W19–W21 booking creation, invalid cases and capacity limit | W19: 201 id=111 amount=840 held `created_at='2026-12-01 09:00:00'`, trip 22 seats_left=32, `notifications.log` starts `booking 111:`; W20: 422, 422, 404, 400, 403, 401; W21: ids=`[112, 113, 114, 115]` amounts=`8940` each, trip 15 seats_left=0, next request 400 `'Only 0 seats left'` |
| W22–W25 payment, lifecycle, cancellation and refunds | W22: diya 403, aarav 200 (`confirmed`), repeat 400; W23: 200 revenue=183545 `{cancelled:30, completed:16, confirmed:63, held:6}` busiest=`Bengaluru to Hyderabad` (47); W24: 403, 400, 422, 200 (`boarded`), 400, 200 (`completed`), cancel 400; W25: b3 200 refund=740, b18 200 refund=2034, b1 200 refund=0, b1 repeat 400, b6 200 refund=0, b2 non-owner 403 |
| W26–W28 booking visibility and final operator summary | W26: 200 total=5 ids=`[38, 112, 113, 114, 115]`; W27: aarav 200 total=15 ids=`[22, 27, 28, 35, 41, 62, 72, 82, 91, 106]`, conductor 403, operator 200 total=115; W28: 200 revenue=180771 `{cancelled:34, completed:17, confirmed:59, held:5}` busiest=`Bengaluru to Hyderabad` (45); ledger total=105, refunds=14 |
| Tampered JWT rejected with 401 | `GET /auth/me` with modified payload `role='operator'`: 401 `{'detail': 'Invalid or expired token'}` |

### CORS evidence

- Preflight `OPTIONS /bookings` with Origin `http://localhost:5500`, `Access-Control-Request-Method: POST`: `200`, `access-control-allow-origin: http://localhost:5500`
- Preflight `OPTIONS /bookings` with Origin `http://evil.test`, `Access-Control-Request-Method: POST`: `400` (`Disallowed CORS origin`), no `access-control-allow-origin` header
- Preflight `OPTIONS /bookings` with Origin `http://127.0.0.1:5500`, `Access-Control-Request-Method: POST`: `400` (`Disallowed CORS origin`), no `access-control-allow-origin` header

### Part C — algorithms and assistant

- Five algorithm function checkpoints: `merge_sorted` `[360, 375, 540, 540, 900, 1320]` / `[5]` / tie-stable `[(1, 'a'), (1, 'b'), (2, 'a'), (2, 'b')]`; `second_highest_fare` `700` / `None` / `None` / seed `1500` (max `1530`); `duplicate_bookings` `[(1, 2)]` / seed `[(6, 15), (15, 48), (18, 47), (20, 43)]`; budget `1000` (`4` pairs) and `1500` (`11` pairs) both matched across nested (`1225` comparisons) and hashed (`50` lookups)
- Timetable route 1, swapped operators, unknown operator and unknown route: Route 1 (`Coastline Express` + `Highway Kings`) → 200 `[2, 3, 4, 5]` (`Highway Kings` `2026-12-01 18:00:00`, `Coastline Express` `2026-12-02 06:15:00`, `Highway Kings` `2026-12-02 21:45:00`, `Coastline Express` `2026-12-03 10:00:00`); swapped operators → 200 identical list; `Highway Kings` + `Nobody` → 200 `[2, 4]`; two unknown → 200 `[]`; route `999` → 404; missing params → 422
- `/ai/search` five successful mock queries and two 502 queries: `Pune to Goa under 800` → 200 total=2 `[42, 43]`; `AC sleeper Mumbai to Goa below INR 1,200` → 200 total=0 `[]`; `non ac bus Hyderabad to Pune` → 200 total=2 `[47, 48]`; `anything leaving Chennai` → 200 total=4 `[7, 8, 9, 10]`; `cheap bus to Bengaluru within 600 rupees` → 200 total=3 `[8, 9, 10]`; `hello there` → 502; `Delhi to Jaipur under 500` → 502; `under 2000` → 200 total=40 first5=`[2, 3, 4, 5, 7]`; missing `query` → 422
- Five cosine-similarity unit values (tolerance `abs_tol=1e-9`): `[1,0]·[1,0]=1.0`, `[1,0]·[0,1]=0.0`, `[0,0]·[1,0]=0.0`, `[1,0]·[0,0]=0.0`, `[1,2,3]·[2,4,6]=1.0`, `[1,1,0]·[1,0,1]=0.4999999999999999`
- Four advisory ranking queries and q=ab validation (tolerance `±0.0005`): `refund for cancelling a ticket` → `[(1, 0.4042), (3, 0.3397), (8, 0.2981)]`; `luggage kg allowance` → `[(2, 0.6236), (6, 0.2722), (3, 0.2265)]`; `pay seat hold within minutes` → `[(5, 0.6025), (7, 0.2683), (3, 0.2631)]`; `child ticket` → `[(7, 0.4243), (3, 0.2774), (8, 0.1826)]`; `q=ab`, missing `q`, `top_k=0`, `top_k=9` → 422; zero-score tie `q=zzzzzz` → `[1, 2, 3]` (`0.0`)

### Part D — browser walkthrough F1–F10 (December 4, 2026)

| Check | Actual result |
|---|---|
| F1 initial page: 10 cards, 40 trips found | **Screenshot verified:** `40 trips found` and `10` trip cards displayed |
| F2 Pune to Goa: four cards and correct request | **User-confirmed manual observation:** Pune-to-Goa search results displayed (underlying Network request not independently verified) |
| F3 invalid max fare abc and 0: no request | **User-confirmed manual observation:** both invalid fare inputs (`abc` and `0`) rejected (zero Network requests not independently verified) |
| F4 max fare 600: 12 found, 10 cards | **User-confirmed manual observation:** maximum fare `600` results displayed |
| F5 Delhi: empty state | **User-confirmed manual observation:** Delhi empty state displayed |
| F6 signed-out booking blocked | **Screenshot verified:** `"Please log in first"` displayed when booking while logged out (zero Network booking requests not independently verified) |
| F7 wrong password: no token stored | **User-confirmed manual observation:** incorrect login rejected and token removed/absent |
| F8 correct login: token stored | **User-confirmed manual observation:** successful login (`Logged in as diya@mail.test`) and `seatdesk_token` storage confirmed |
| F9 trip 42 booking message persists after refresh | **Console refresh test + manual Book-button check (disposable DB verified):** Earlier Console `setMessage()` test passed browser refresh restoration via `sessionStorage`; later manual Book-button testing against disposable `f9_f10_test.db` created bookings `#111` and `#112` (`trip 42`, `1` seat each, `INR 620`, status `held`). Post-click `#112` browser refresh DOM persistence and Network captures were not independently observed; automated Chrome testing remains unavailable |
| F10 seats left changes from 41 to 40 | **User-confirmed manual check + disposable DB verified:** Earlier manual observation saw Trip `42` drop `41 → 40` and persist at `40` after refresh (booking `#111`); subsequent manual Book-button testing on disposable `f9_f10_test.db` created booking `#112` (`INR 620`), resulting in `39` available seats (`GET /trips/42` returns `seats_left: 39`). Post-`#112` browser refresh DOM state was not independently observed; automated Chrome testing remains unavailable |

Additional December 4–5, 2026 manual browser checks and notes:
- **Failed-login Test B (stale token removal):** User-confirmed manual observation — failed login cleared an existing `seatdesk_token`.
- **Failed-login Test C (network failure):** User-confirmed manual observation — network failure during login removed the existing `seatdesk_token`.
- **Earlier Console-based `sessionStorage` testing:** Passed a browser refresh test after setting the booking message via `setMessage()` in the browser Console.
- **Manual Book-button testing on disposable `f9_f10_test.db`:** Seeded at `41` seats on Trip `42`, then manual browser testing created booking `#111` and booking `#112` (`trip 42`, `1` seat each, `INR 620`, status `held`), leaving `39` available seats (`bookings=112`, `GET /trips/42` `seats_left=39`).
- **Automated Chrome testing:** Unavailable (`DevToolsActivePort` `ENOENT`; `playwright` and `selenium` not installed).
- **Backend restart:** Backend restarted cleanly after testing.

### Clean-clone verification

- **Temporary-copy verification (December 4, 2026):** Clean copy excluding `.env`, `*.db`, `notifications.log`, `__pycache__/`, `.pyc`, `.venv/`, backups, and temporary files (`Python 3.12.10` fresh `.venv`, `pip install -r requirements.txt` with transitive compatibility pin `opentelemetry-api==1.45.2` because unpinned `1.46.0` breaks `fastapi==0.165.0` `_logs.get_logger()`, `.env.example` → `.env`, `load_seed.py` twice → `loaded: users=20 routes=10 trips=50 bookings=110 ledger=102`; Uvicorn on `127.0.0.1:18002` and `web/` server on `127.0.0.1:15502` because ports `8000`/`5500` were in use): `GET /health` `200`, `GET /trips` `200`, `POST /ai/search` `200`, `GET /advisories/search?q=luggage%20kg%20allowance` `200`, `GET /` `200`.
- **Actual local Git clean-clone verification (December 5, 2026):** Passed via `git clone --branch main --single-branch` at `009fff0` into a clean temporary directory (`23` tracked files, no `.env`/DB/logs/backups/`.venv`; fresh `py -3.12 -m venv .venv`, `pip install -r requirements.txt`, `.env.example` → `.env`, SQLite DB isolated inside clone, `load_seed.py` twice → `loaded: users=20 routes=10 trips=50 bookings=110 ledger=102`, `PRAGMA` defaults `'passenger'`/`'held'`; Uvicorn on `127.0.0.1:18004` & `web/` server on `127.0.0.1:15504` while `8000`/`5500` remained occupied): `GET /health` `200`, `GET /trips` `200`, `POST /ai/search` `200`, `GET /advisories/search?q=luggage%20kg%20allowance` `200`, `GET /` `200`. Public GitHub remote clone after push remains pending.

### Repository hygiene

- At least 10 meaningful commits on `main`, each commit message at least three words: Verified (`14` commits on `main`: `13` commits `d49f4ef`..`009fff0` plus this follow-up README commit, all messages ≥ 3 words)
- `.env` and secrets absent from all commits: Verified across all commits via `git log --all --name-only` (`.env`, `*.db`, `notifications.log`, `.venv/`, `__pycache__/` absent)
- `.gitignore` and `.env.example` present: Verified committed at repository root
- All required files committed on `main`: All required project files are committed on `main`; no Git remote is configured and no push has been performed.

### Submission

Submit one public GitHub repository link pointing to the `main` branch. The repository itself must contain the complete deliverable. Do not add external resource links to this README.
