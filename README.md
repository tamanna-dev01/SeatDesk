# SeatDesk — Secured Seat-Booking Desk

> Capstone project. All seed data, routes, operators, prices and policies are synthetic and fictional. All amounts are INR.

## Run

> **Verification status:** These instructions are the intended clean-clone workflow. Confirm each command in the actual repository and replace this note with observed results before submission. Do not claim the project is verified until it has been run from a clean clone.

### Windows PowerShell

```powershell
py -3.11 -m venv .venv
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
| `merge_sorted` | Two-pointer stable merge; ties take from first list | O(n + m) | Pending |
| `second_highest_fare` | One pass, track two largest distinct values | O(n) | Pending |
| `duplicate_bookings` | One-pass dictionary counts | O(n) | Pending |
| `pairs_for_budget_nested` | Compare every i < j pair | O(n²) | 1,225 comparisons for 50 fares |
| `pairs_for_budget_hashed` | One pass with dictionary of earlier indices; sort result pairs | O(n) pass plus result sort | 50 dictionary lookups for 50 fares |

A dictionary lookup count is one per fare in the hashed implementation, rather than one comparison for every possible pair. Paste the actual function outputs and complexity evidence after running them.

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

- Five algorithm function checkpoints: **Pending**
- Timetable route 1, swapped operators, unknown operator and unknown route: **Pending**
- `/ai/search` five successful mock queries and two 502 queries: **Pending**
- Five cosine-similarity unit values: **Pending**
- Four advisory ranking queries and q=ab validation: **Pending**

### Part D — browser walkthrough F1–F10

| Check | Actual result |
|---|---|
| F1 initial page: 10 cards, 40 trips found | Pending |
| F2 Pune to Goa: four cards and correct request | Pending |
| F3 invalid max fare abc and 0: no request | Pending |
| F4 max fare 600: 12 found, 10 cards | Pending |
| F5 Delhi: empty state | Pending |
| F6 signed-out booking blocked | Pending |
| F7 wrong password: no token stored | Pending |
| F8 correct login: token stored | Pending |
| F9 trip 42 booking message persists after refresh | Pending |
| F10 seats left changes from 41 to 40 | Pending |

### Repository hygiene

- At least 10 meaningful commits on `main`, each commit message at least three words: **Pending**
- `.env` and secrets absent from all commits: **Pending**
- `.gitignore` and `.env.example` present: **Pending**
- All required files committed on `main`: **Pending**

## Submission

Submit one public GitHub repository link pointing to the `main` branch. The repository itself must contain the complete deliverable. Do not add external resource links to this README.
