# SeatDesk — Project Requirements and Acceptance Specification

**Purpose of this file:** preserve the assignment requirements in one readable repository-root document. Do not silently change a requirement.

## 1. Project objective and deliverable

Build SeatDesk, a secured seat-booking desk for fictional intercity bus travel, in one repository over approximately 10 days. The four connected parts are:

- **Part A (20 marks):** seat-inventory database, deterministic seed loader and SQL reports.
- **Part B (35 marks):** secured REST API: authentication, trip search, booking, payment, boarding/completion, cancellation/refunds and operator desk.
- **Part C (20 marks):** algorithms toolkit, combined timetable, free-text trip search and advisory/policy search.
- **Part D (25 marks):** plain browser client, README evidence and repository hygiene.

All data, operators, prices and policies are synthetic. All monetary amounts are INR. This is one 100-mark deliverable: one public GitHub repository containing the complete project and README. The only submitted repository branch must be `main`; the repository must be readable without login. The repository link must point clearly to `main`. Do not add other external links to the repository or README. Grader evidence is pasted as text into README; screenshots, PDFs, slide decks, videos and audio are not accepted or required.

## 2. Hard constraints

### Runtime and libraries

- Python 3.11 or newer.
- FastAPI, Uvicorn, SQLAlchemy 2.x, Pydantic v2, python-dotenv, bcrypt, and one JWT library (reference implementation: PyJWT).
- Python standard library is allowed.
- `httpx` is allowed only for FastAPI TestClient.
- `psycopg[binary]` or `psycopg2-binary` is allowed only if the optional PostgreSQL database is selected.
- `google-genai` is optional only for the ungraded hosted Gemini mode.
- Frontend: plain HTML, CSS and JavaScript. No framework, build step or package manager.
- Pin the versions actually used in `requirements.txt`. Reference versions in the brief: fastapi 0.165.0, starlette 1.10.0, SQLAlchemy 2.1.9, pydantic 2.14.4, bcrypt 5.0.0, PyJWT 2.15.1, python-dotenv 1.2.4, uvicorn 0.54.0; httpx 0.28.1 if TestClient is used.
- If using HTTPBearer, use FastAPI 0.122.0 or newer to get the required missing-token 401 behavior, or explicitly raise 401 for a missing header. OAuth2PasswordBearer returns 401 on every version.
- No paid or account-gated service is required. SQLite and the supplied offline mock are sufficient. PostgreSQL and hosted model are optional and ungraded.

### Supplied protected files

Copy these three supplied files exactly to the repository root and commit them unmodified:

- `seed_data.py`
- `mock_llm.py`
- `advisories.py`

Do not edit, reformat, rename, partially replace or regenerate them. Everything else must be your own work. AI coding assistants may be used, but the developer is responsible for reading, running and understanding every line. Do not copy another student's repository.

### Deterministic clock and data

Use `DESK_NOW` from `seed_data.py`, which is `2026-12-01 09:00:00`, for every booking, departure and refund time rule. Never use the computer's current clock for those rules. JWT expiry is the exception: it uses real UTC wall-clock time.

Timestamp text format is exactly `YYYY-MM-DD HH:MM:SS` (19 characters). It sorts lexicographically in time order.

The supplied seed script reports these list sizes:
`{'users': 20, 'routes': 10, 'trips': 50, 'bookings': 110, 'ledger': 102}`

Seed facts: 20 users (2 operators, 2 conductors, 16 passengers); 10 routes; 50 trips (5 per route); 110 bookings; 102 ledger rows. There are 62 confirmed, 18 cancelled, 16 completed and 14 held bookings at initial seed state. The last trip (id 50) has no bookings. All seeded users use `DEMO_PASSWORD` (`SeatDesk@2026`). The seed file itself must remain unchanged. The desk clock is fixed, so expected results do not drift with the calendar date.

## 3. Part A — Seat-inventory database (20 marks)

### Required schema

Use one SQLAlchemy model per table and `mapped_column` for every column.

| Table | Columns | Constraints |
|---|---|---|
| `users` | `id: Integer`, `email: String(255)`, `password_hash: String(255)`, `full_name: String(100)`, `role: String(20)` | `id` primary key; email unique and not null; password_hash and full_name not null; role not null, default `passenger`; roles: `passenger`, `operator`, `conductor` |
| `routes` | `id: Integer`, `origin: String(50)`, `destination: String(50)`, `distance_km: Integer` | id primary key; all other columns not null |
| `trips` | `id: Integer`, `route_id: Integer`, `operator: String(50)`, `departure_at: String(19)`, `bus_type: String(20)`, `fare_inr: Integer`, `total_seats: Integer` | id primary key; route_id FK to routes.id; all columns not null |
| `bookings` | `id: Integer`, `trip_id: Integer`, `passenger_id: Integer`, `seats: Integer`, `amount_inr: Integer`, `status: String(20)`, `created_at: String(19)` | id primary key; trip_id FK to trips.id; passenger_id FK to users.id; all not null; status default `held`; values `held`, `confirmed`, `boarded`, `completed`, `cancelled` |
| `ledger` | `id: Integer`, `booking_id: Integer`, `entry_type: String(10)`, `amount_inr: Integer` | id primary key; booking_id FK to bookings.id; all not null; entry_type is `charge` or `refund` |

A trip's seats left = `total_seats` minus the sum of seats on bookings with status `held`, `confirmed`, `boarded` or `completed`. Cancelled bookings release their seats.

### Required files and behavior

- `db.py`: read `DATABASE_URL` from `.env` using python-dotenv; default to `sqlite:///./seatdesk.db` if absent. Provide engine, `SessionLocal`, declarative `Base`, and `get_db()` generator. `get_db()` yields a session and always closes it in `finally`.
- `models.py`: five models above; add relationship `Trip` → `Route` and `Booking` → `Trip`.
- `load_seed.py`: `load()` drops and recreates all tables, calls `seed_data.build()`, inserts the supplied ids, parents before children in this order: users, routes, trips, bookings, ledger. Hash seeded passwords with bcrypt from `DEMO_PASSWORD`; never store the plain password. Running twice must be repeatable.
- Exact output from `python load_seed.py`:
  `loaded: users=20 routes=10 trips=50 bookings=110 ledger=102`
- `sql/reports.sql`: five SQL queries labelled R1–R5, running unchanged against the loaded database. Paste the actual outputs into README. Row order is not graded; result sets are.

### SQL report definitions

- **R1:** For every route, return origin, destination, count of bookings (`bookings`), sum of seats (`seats`) and sum of `amount_inr`, counting only bookings whose status is not cancelled. Join bookings, trips and routes; use GROUP BY and aggregates.
- **R2:** Return bus_type values whose summed amount_inr over non-cancelled bookings is greater than 60000, with the sum. Use GROUP BY and HAVING.
- **R3:** Return every trip with no booking of any status: id, origin, destination and bookings (0). Start from trips, LEFT JOIN bookings, count `b.id` (the booking-side primary key), not `COUNT(*)`.
- **R4:** Return id and created_at for held bookings created before `2026-12-01 08:45:00`.
- **R5:** For each ledger entry_type, return number of entries (`entries`) and sum of amount_inr.

### Reference results (use as verification targets)

- **R1 (10 rows):**  
  Bengaluru–Chennai: 6 bookings, 24 seats, 16440 INR  
  Bengaluru–Hyderabad: 11, 27, 33070  
  Chennai–Bengaluru: 9, 21, 12230  
  Goa–Mumbai: 16, 38, 37440  
  Hyderabad–Bengaluru: 7, 21, 27900  
  Hyderabad–Pune: 10, 18, 14220  
  Mumbai–Goa: 7, 17, 15450  
  Mumbai–Pune: 10, 29, 9730  
  Pune–Goa: 8, 24, 22100  
  Pune–Mumbai: 8, 21, 6620
- **R2:** AC Seater = 67750; AC Sleeper = 70000. Non-AC Seater = 57450 and is excluded.
- **R3:** four rows: trip 13 (Bengaluru–Hyderabad), 17 (Hyderabad–Bengaluru), 20 (Hyderabad–Bengaluru), 50 (Hyderabad–Pune), each with bookings 0.
- **R4:** 12 ids: 8, 11, 14, 25, 28, 58, 63, 78, 104, 105, 106, 107. Example timestamps: booking 8 = `2026-12-01 08:40:00`; booking 11 = `2026-12-01 08:02:00`.
- **R5:** charge: 90 entries, 195670 INR; refund: 12 entries, 12965 INR; net 182705 INR.
- R3 interpretation in README (2–3 sentences): INNER JOIN returns the 46 trips with at least one booking. For each of the four empty trips, `COUNT(*)` would be 1 because LEFT JOIN still produces one NULL-extended row; `COUNT(b.id)` correctly returns 0.
- Optional PostgreSQL note: explicit inserted ids do not advance PostgreSQL sequences. After loading, run `SELECT setval(pg_get_serial_sequence('<table>', 'id'), (SELECT MAX(id) FROM <table>));` for each of the five tables. SQLite is the required default and avoids this issue.

Acceptance criteria for Part A

python load_seed.py prints exactly the loaded: line above, twice in a row, from an empty or an existing database.
Every column, type, key and constraint in the schema table exists as stated; no plain-text password exists in the database or the repository.
sql/reports.sql holds R1–R5 and their outputs in the README match the reference tables as sets of rows.
The R3 interpretation states 46 and 1 (with a correct reason).

## 4. Part B — Secured booking API (35 marks)

### Setup and project layout

Create pinned `requirements.txt`; local `.env` contains `DATABASE_URL`, `JWT_SECRET`, `JWT_EXPIRE_MINUTES`. Commit `.env.example` with those keys plus `LLM_MODE=mock` and `GEMINI_API_KEY=` (blank). `.env.example` values must work when copied to `.env`; use a development-only JWT secret at least 32 characters long and `JWT_EXPIRE_MINUTES=60`. Never commit real secrets.

`.gitignore` must include `.env`, `*.db`, `notifications.log`, `__pycache__/` and the virtual-environment folder.

Required responsibility split: `db.py`, `models.py`, `schemas.py`, `security.py`, `main.py`. Start with `uvicorn main:app --port 8000`. Do not use `fastapi run main.py` unless adding the extra `fastapi[standard]` package (not needed here).

### Rules applying to every endpoint

- Errors use FastAPI standard JSON shape `{"detail": ...}` with specified statuses.
- Every endpoint returning a database row must use a response model so `password_hash` can never be exposed.
- Use `DESK_NOW` for time business rules.
- The server calculates prices; client never sends an amount.

### Endpoint contract

| Method and path | Access | Success | Required failure behavior |
|---|---|---|---|
| GET `/health` | anyone | 200 `{"status":"ok"}` | — |
| POST `/auth/register` | anyone | 201 `{"access_token":"...","token_type":"bearer"}` | 400 duplicate email; 422 missing field, password <8 characters or >72 bytes |
| POST `/auth/login` | anyone | 200 same token body | 401 detail exactly `Wrong email or password` for unknown email or wrong password |
| GET `/auth/me` | signed-in user | 200 `{id,email,full_name,role}` | 401 missing, invalid or expired token |
| GET `/trips` | anyone | 200 paginated trips | 422 invalid query values |
| GET `/trips/{trip_id}` | anyone | 200 one trip | 404 unknown trip |
| POST `/bookings` | passenger | 201 new booking | 401, 403, 422, 404, 400 as detailed below |
| GET `/bookings` | passenger (own only) or operator (all) | 200 paginated bookings | 401; 403 conductor |
| POST `/bookings/{booking_id}/pay` | owning passenger | 200 booking now confirmed | 403 not owner; 400 not held; 404 |
| PATCH `/bookings/{booking_id}/status` | operator or conductor | 200 booking | 403 other roles; 400 invalid move; 422 status other than boarded/completed; 404 |
| POST `/bookings/{booking_id}/cancel` | owning passenger | 200 `{id,status:"cancelled",refund_inr}` | 403 not owner; 400 not cancellable; 404 |
| GET `/operator/summary` | operator | 200 summary | 401; 403 other roles |
| POST `/operator/release-stale-holds` | operator | 200 `{released:n,booking_ids:[...]}` | 401; 403 other roles |
| GET `/routes/{route_id}/timetable` (Part C) | anyone | 200 merged trips | 404 unknown route; 422 missing operator_a or operator_b |
| POST `/ai/search` (Part C) | anyone | 200 `{parsed,total,trips}` | 422 invalid body; 502 empty/invalid model reply |
| GET `/advisories/search` (Part C) | anyone | 200 ranked list | 422 q missing/<3 chars or top_k outside 1–8 |

### Authentication and security behavior

- Registration body is JSON `{email,password,full_name}`. New user role is always `passenger`; body must not accept role.
- Login body is JSON `{email,password}`, not form fields.
- Hash and verify passwords with bcrypt.
- bcrypt 5.0.0 errors for passwords over 72 bytes: registration must return 422; login must treat such a password as wrong and return 401, never 500.
- Login failure for unknown email and wrong password must be indistinguishable: 401 with exact detail `Wrong email or password`.
- JWT signed with HS256. Payload contains user id, role and expiry of `JWT_EXPIRE_MINUTES`. Secret from `JWT_SECRET`.
- If user id is in JWT `sub`, it must be a string for PyJWT 2.15.1; convert to integer when reading it.
- JWT expiry uses real UTC time, not DESK_NOW.
- Reject altered payload/signature, different signing secret, missing token and expired token with 401.
- Resolve current user through one reusable dependency (`Depends`); build role checks on it.
- Use plain `str` for email fields: `EmailStr` rejects reserved `.test` addresses and requires extra package.
- Never return `password_hash`.

### Trips

`GET /trips` returns only trips with departure_at >= DESK_NOW, sorted id ascending, page object:
`{"items":[...],"total":n,"page":p,"limit":l}`.
Each item: `id, origin, destination, operator, departure_at, bus_type, fare_inr, seats_left`.
Optional filters: `origin`, `destination`, `bus_type` (case-insensitive exact match), `max_fare` (integer >0, fare <= max_fare), `page` (default 1, >=1), `limit` (default 10, 1–50). Use FastAPI Query constraints so invalid numeric values return 422.
`GET /trips/{trip_id}` returns same item shape for any trip, including departed trips; unknown id is 404.

### Booking, payment, lifecycle, cancellation

- `POST /bookings` JSON `{trip_id:int,seats:int}`; seats 1–6 (otherwise 422).
- Unknown trip 404. Departed trip (`departure_at < DESK_NOW`) 400. Requested seats greater than seats_left 400, message states how many seats remain.
- Valid booking: status `held`, created_at exactly DESK_NOW, amount = seats × server-side trip fare. Return 201 `{id,trip_id,passenger_id,seats,amount_inr,status,created_at}`.
- After response is sent, background task appends one line beginning `booking <id>:` to `notifications.log`. Use FastAPI BackgroundTasks.
- `GET /bookings` is paginated like trips, sorted id, optional status filter. Passenger sees own bookings; operator sees all; conductor gets 403.
- `POST /bookings/{id}/pay`: held → confirmed and append ledger charge for booking amount. Not-held returns 400.
- Only permitted lifecycle moves: confirmed → boarded and boarded → completed. Any other move is 400. No other status changes except payment, cancellation and stale-hold release. PATCH body only accepts target status `boarded` or `completed`; other values 422.
- Passenger can cancel own booking only if held or confirmed. Held booking was never charged: refund 0, no ledger row. Confirmed booking: `h = hours_until(trip.departure_at, DESK_NOW)`; refund = `amount_inr * pct // 100`, where pct=90 if h>=24, 50 if 12<=h<24, else 0. Add refund ledger row only when refund >0.
- Operator summary: `revenue_inr` = sum(charge ledger) − sum(refund ledger); `bookings_by_status` counts only statuses present (omit zero statuses); busiest route is `<origin> to <destination>` with most seats in non-cancelled bookings, ties lower route id; `busiest_route_seats` is that seat total.
- Release stale holds: operator sets every held booking older than 15 minutes at DESK_NOW to cancelled, no ledger row; return count and ids. Second call releases zero.

### Cross-cutting behavior

- Middleware measures request duration, adds `X-Process-Time` response header and logs one line per request.
- CORS allows exactly `http://localhost:5500`, all methods and headers. `http://127.0.0.1:5500` is not the allowed browser origin.
- `/docs` must list every endpoint above.

### Part B reference walkthrough W01–W28

Run in order against a freshly loaded DB. Paste request, status and key values into README. Tokens differ per run and are not compared. Seeded password: `SeatDesk@2026`.

| Check | Request / identity | Expected |
|---|---|---|
| W01 | GET `/health` | 200 `{"status":"ok"}` |
| W02 | POST `/auth/login`, aarav, wrong password | 401 |
| W03 | GET `/auth/me`, aarav | 200 `{id:5,email:"aarav@mail.test",full_name:"Aarav Rao",role:"passenger"}`; no password_hash |
| W04 | GET `/auth/me`, no token | 401 |
| W05 | Register `{email:"new.user@mail.test",password:"Passw0rd!",full_name:"New User"}` | 201, access_token and token_type |
| W06 | Repeat W05 | 400 |
| W07 | Register password `short` | 422 |
| W08 | GET `/trips` | 200 total 40, page 1, limit 10, ids `[2,3,4,5,7,8,9,10,12,13]`; X-Process-Time present; first item id 2 Bengaluru→Chennai, Highway Kings, `2026-12-01 18:00:00`, AC Sleeper, fare 920, seats_left 26 |
| W09 | GET `/trips?origin=Pune&destination=Goa` | 200 total 4, ids `[42,43,44,45]` |
| W10 | GET `/trips?max_fare=600` | 200 total 12, first-page ids `[5,8,9,10,22,23,24,25,27,28]` |
| W11 | GET `/trips?origin=pune&destination=goa&max_fare=800` | 200 total 2, ids `[42,43]` |
| W12 | GET `/trips?page=2&limit=15` | 200 total 40, page 2, limit 15, ids `[20,22,23,24,25,27,28,29,30,32,33,34,35,37,38]` |
| W13 | GET `/trips?max_fare=0`, then `?limit=51` | 422 for both |
| W14 | GET `/trips/22`, then `/trips/999` | first 200: Pune→Mumbai, `2026-12-01 18:00:00`, AC Seater, fare 280, seats_left 35; second 404 |
| W15 | GET `/operator/summary`, aarav | 403 |
| W16 | GET `/operator/summary`, ops.manager | 200 revenue 182705; confirmed 62, cancelled 18, held 14, completed 16; busiest `Goa to Mumbai`, seats 38 |
| W17 | Release stale holds twice, ops.manager | first: 200, 12 ids `[8,11,14,25,28,58,63,78,104,105,106,107]`; second: 200 released 0 |
| W18 | GET summary, ops.manager | 200 revenue 182705; confirmed 62, cancelled 30, held 2, completed 16; busiest `Goa to Mumbai`, seats 34 |
| W19 | POST `/bookings` `{trip_id:22,seats:3}`, aarav | 201 id 111, trip 22, passenger 5, seats 3, amount 840, held, created_at DESK_NOW; notifications.log line starts `booking 111:`; GET `/trips/22` seats_left 32 |
| W20 | Booking invalid cases: seats 0; seats 7; trip 999; trip 1 departed; valid body as operator; valid body no token | 422; 422; 404; 400; 403; 401 |
| W21 | POST booking trip 15 seats 6 four times as aarav; inspect trip 15; try one more seat | 4 × 201 ids 112–115, amount 8940 each; seats_left 0; last 400 says 0 seats left |
| W22 | Pay booking 111 as diya, then aarav, then aarav again | 403; 200 confirmed; 400 |
| W23 | GET summary, ops.manager | 200 revenue 183545; confirmed 63, cancelled 30, held 6, completed 16; busiest Bengaluru→Hyderabad, seats 47 |
| W24 | Status transitions for booking 111: passenger tries boarded; conductor tries completed while not boarded; conductor tries held; conductor boarded; board again; completed; then passenger cancel | 403; 400; 422; 200 boarded; 400; 200 completed; 400 cancel |
| W25 | Cancel booking 3 (dev), 18 (ishaan), 1 (rohan) then repeat, 6 (kabir), 2 (rohan) | refund 740 (50% of 1480, 21.25h); refund 2034 (90% of 2260, 36.75h); refund 0 (9h); repeat 400; held booking refund 0/no ledger; non-owner 403 |
| W26 | GET `/bookings?status=held`, ops.manager | 200 total 5, ids `[38,112,113,114,115]` |
| W27 | GET `/bookings` as aarav; conductor.one; ops.manager | passenger 200 total 15 (first-page ids `[22,27,28,35,41,62,72,82,91,106]`); conductor 403; operator 200 total 115 |
| W28 | GET summary, ops.manager | 200 revenue 180771; confirmed 59, cancelled 34, completed 17, held 5; busiest Bengaluru→Hyderabad, seats 45 |

CORS evidence required in README: preflight OPTIONS `/bookings` with Origin `http://localhost:5500` and Access-Control-Request-Method POST returns allow-origin `http://localhost:5500`; same preflight with Origin `http://evil.test` has no allow-origin header (reference server answers 400).

After W28 ledger has 105 rows, 14 refunds.

Acceptance:Every step W01–W28 gives the stated status and key values when run in order on a freshly loaded database; the README log shows them.
password_hash appears in no response body; a token with an altered payload or signature is rejected with 401 (show one such attempt in the README).
Role checks are enforced on the server (not hidden in the browser client).
notifications.log is written after the response is returned, not before.

## 5. Part C — Algorithms and assistant layer (20 marks)

All runs offline using unchanged `mock_llm.py` and `advisories.py`.

### C1. `algo.py` (8 marks)

Implement plain standard-library functions with exactly these names and behavior:

1. `merge_sorted(a, b, key=lambda x: x)`: merge already sorted lists into a new sorted list using two pointers and one pass; when keys tie, element from `a` first. No `sort` or `sorted`. O(n+m).
2. `second_highest_fare(fares)`: second-largest distinct value, or None if fewer than two distinct values. One pass; no sorting. O(n).
3. `duplicate_bookings(bookings)`: input list of dicts with passenger_id and trip_id; return sorted `(passenger_id,trip_id)` pairs occurring more than once. One-pass count dictionary.
4. `pairs_for_budget_nested(fares,budget)`: return `(pairs,comparisons)`; all index pairs i<j whose fares sum to budget, increasing pair order; two nested loops. O(n²).
5. `pairs_for_budget_hashed(fares,budget)`: return same pairs and number of dictionary lookups (one per fare); one pass with mapping fare to earlier indices; order by later index j during pass, then sort result by (i,j). O(n) pass plus result sort.

Required examples:
- merge `[360,540,1320]` and `[375,540,900]` → `[360,375,540,540,900,1320]`; empty + `[5]` → `[5]`; equal keyed tuples must take `a` first.
- second_highest `[920,700,920,690,700]` → 700; `[500,500]` and `[]` → None.
- duplicate sample with pair (1,2) repeated 3 times → `[(1,2)]`.
- From `seed_data.build()`, fares are 50 trip fares in id order; second-highest = 1500 (largest 1530); duplicate pairs `[(6,15),(15,48),(18,47),(20,43)]`.
- Budget 1000 pairs: `[(0,25),(2,24),(23,42),(27,42)]`.
- Budget 1500 pairs: `[(0,34),(2,33),(17,29),(20,30),(20,43),(25,40),(35,45),(35,47),(42,44),(45,46),(46,47)]`.
- For both budgets nested comparisons = 1225 (50×49÷2), hashed lookups = 50.
- README includes five-function complexity table, counts 1225 and 50, and explains dictionary lookup count is one per fare rather than all pairs.

### C2. Combined timetable (2 marks)

GET `/routes/{route_id}/timetable`; required query params `operator_a` and `operator_b`. Take that route's trips departing >= DESK_NOW; make one departure_at-sorted list per operator; merge with `merge_sorted(key=departure_at)`. Return list `{trip_id,operator,departure_at}` in merged order. Unknown route 404. Operator matching no trips contributes empty list.

Checkpoints: route 1 with Coastline Express and Highway Kings → trip ids `[2,3,4,5]`, operators Highway Kings, Coastline Express, Highway Kings, Coastline Express and departures `2026-12-01 18:00:00`, `2026-12-02 06:15:00`, `2026-12-02 21:45:00`, `2026-12-03 10:00:00`. Swapping operator params returns identical list. Highway Kings + Nobody → `[2,4]`. Route 999 → 404.

### C3. Free-text trip search (6 marks)

- Pydantic `TripQuery` has explicitly nullable fields: `origin: str | None = None`, `destination: str | None = None`, `max_fare_inr: int | None = None`, `bus_type: str | None = None`. Explicit `| None` is required because mock JSON uses null.
- `llm_client.py`: `extract_trip_query(text)` reads `LLM_MODE` (default `mock`). In mock mode call `mock_parse_trip_request(text)` and validate its JSON string with `TripQuery.model_validate_json`. Empty or invalid reply raises an error; endpoint returns 502.
- POST `/ai/search` takes `{"query":str}`. Success 200 `{parsed:{origin,destination,max_fare_inr,bus_type},total:n,trips:[...]}`. Trips are first 5 matches sorted by id and same item shape as GET `/trips`. Filters match GET `/trips`: case-insensitive exact origin/destination/bus_type, fare <= max_fare_inr, departure >= DESK_NOW.
- Optional ungraded Gemini mode: `LLM_MODE=gemini`, package `google-genai`, key from `GEMINI_API_KEY`; never commit key. No grading depends on it; mock mode alone satisfies all criteria.

Mock checkpoints:
| Query | Parsed result | Total | First trip ids |
|---|---|---:|---|
| Pune to Goa under 800 | origin Pune, destination Goa, max_fare_inr 800, bus_type null | 2 | 42,43 |
| I need an AC sleeper from Mumbai to Goa below INR 1,200 | Mumbai, Goa, 1200, AC Sleeper | 0 | [] |
| non ac bus Hyderabad to Pune | Hyderabad, Pune, null, Non-AC Seater | 2 | 47,48 |
| anything leaving Chennai | Chennai, other fields null | 4 | 7,8,9,10 |
| cheap bus to Bengaluru within 600 rupees | destination Bengaluru, max_fare_inr 600, other fields null | 3 | 8,9,10 |
| hello there | no parse | 502 | — |
| Delhi to Jaipur under 500 | no parse | 502 | — |

### C4. Advisory/policy search (4 marks)

- `advisories.py` provides 8 advisory documents; do not modify it.
- Embed each advisory using `mock_embed(title + " " + text)`; embed query with same function.
- Implement `cosine_similarity(a,b)` manually: dot product / product of magnitudes; if either magnitude is zero return 0.0. Do not import a library for it.
- GET `/advisories/search?q=...&top_k=...`; q required, at least 3 chars (422 otherwise); top_k default 3, range 1–8.
- Return top_k `{id,title,score}` sorted score descending then id ascending; score rounded to 4 decimals.
- Unit checks (use floating tolerance, not exact equality): `[1,0]·[1,0]`→1.0; `[1,0]` vs `[0,1]`→0.0; zero vector→0.0; `[1,2,3]` vs `[2,4,6]`→1.0; `[1,1,0]` vs `[1,0,1]`→0.5.
- For top_k=3 (scores ±0.0005):
  - `refund for cancelling a ticket`: (1, Cancellation and refund policy, .4042), (3, Boarding time, .3397), (8, Delayed departure, .2981)
  - `luggage kg allowance`: (2, Luggage allowance, .6236), (6, Rest stops, .2722), (3, Boarding time, .2265)
  - `pay seat hold within minutes`: (5, Seat hold timer, .6025), (7, Child fares, .2683), (3, Boarding time, .2631)
  - `child ticket`: (7, Child fares, .4243), (3, Boarding time, .2774), (8, Delayed departure, .1826)
  - q=ab → 422.

Acceptance:The five algorithm functions return the checkpoint values above; the README table states the complexities and the counts 1225 and 50.
The timetable endpoint uses merge_sorted and returns the checkpoint lists.
POST /ai/search returns the table's results and the two 502 cases; no API key is needed to run any of it.
cosine_similarity is hand-written and matches the five unit values (within floating-point tolerance); the advisory search returns the ranked lists above.

## 6. Part D — Browser client, README and hygiene (25 marks)

### D1. Required files, elements and layout (4 marks)

Files:
- `web/index.html`
- `web/css/style.css`
- `web/js/api.js` (API base and fetch functions)
- `web/js/app.js` (page logic)

Stylesheet linked with `<link>` and scripts loaded with `<script src>` at end of body. No inline style attributes and no inline event-handler attributes.

Exact required ids:
- Sign-in form and fields: `login-form`, `email`, `password`
- Search form and fields: `search-form`, `origin`, `destination`, `max-fare`
- Feedback paragraph: `message`
- Results container: `trip-list`

Navbar: display flex, `justify-content: space-between`. `#trip-list`: display grid, `grid-template-columns: repeat(auto-fit, minmax(220px, 1fr))` and a gap; cards reflow on narrow screens.

### D2. Search (6 marks)

- On page load and every search-form submit, GET `http://127.0.0.1:8000/trips`.
- Append only non-empty query inputs in exact order origin, destination, max_fare; values use `encodeURIComponent`. Example: `...?origin=Pune&destination=Goa`.
- Submit handler calls `event.preventDefault()`.
- If max-fare is non-empty and not a positive whole number, show exact `Max fare must be a positive whole number` in `#message` and send no request.
- Use Promise chain `fetch(...).then(res => res.json()).then(...).catch(...)`. Network failure message: `Could not reach SeatDesk.`
- Render each trip as `<article class="trip-card">` using `document.createElement`, `appendChild`, `textContent`; h3 `<origin> to <destination>`; p for `<operator> - <bus_type>`, departure time, `INR <fare_inr>`, `<seats_left> seats left`; button class `book-btn` with `data-trip-id`.
- Never assign API data through `innerHTML`.
- After successful user-initiated search (initial load or form submit), message `<total> trips found`. Empty result: one `<p class="empty">No trips found</p>` instead of cards.
- Booking-triggered refresh is exception: refresh cards but do not replace booking success message with trip count.

### D3. Sign-in and booking (6 marks)

- Submit `#login-form` with preventDefault; POST JSON `{email,password}` to `/auth/login`.
- On 200 store `access_token` in localStorage key `seatdesk_token`, show `Logged in as <email>`.
- On failure show response `detail` text and store nothing.
- Exactly one click listener on `#trip-list` (event delegation). Inspect `event.target`, ignore anything not `.book-btn`, read `data-trip-id`.
- If no token, show `Please log in first`, send no request.
- Otherwise POST `{trip_id:<id>,seats:1}` to `/bookings`, headers `Content-Type: application/json` and `Authorization: Bearer <token>`.
- On 201 show `Seat held: booking #<id>, INR <amount_inr>` and reload search results so seats-left drops. Once settled, keep booking message in `#message`; refresh must not overwrite it with trip count. On other statuses show response detail when it is a string.

### Frontend checkpoints F1–F10

Run in order against freshly loaded DB/server; paste observations into README.

| Step | Action | Expected |
|---|---|---|
| F1 | Open page | 10 cards; message `40 trips found` |
| F2 | origin Pune, destination Goa, submit | 4 cards; `4 trips found`; request `/trips?origin=Pune&destination=Goa`; first title Pune to Goa |
| F3 | max fare `abc`, then `0`, submit | exact positive-whole-number validation message both times; no request |
| F4 | clear origin/destination; max fare 600 | `12 trips found`; 10 cards |
| F5 | origin Delhi | no cards; one `.empty` element reading `No trips found` |
| F6 | search Pune to Goa; click book signed out | `Please log in first`; no request |
| F7 | diya@mail.test wrong password | `Wrong email or password`; nothing stored as seatdesk_token |
| F8 | diya@mail.test / SeatDesk@2026 | `Logged in as diya@mail.test`; three-part JWT (two dots) stored |
| F9 | click first Pune→Goa card (trip 42) | after reload, message still `Seat held: booking #111, INR 620`, not trip count |
| F10 | inspect same card | seats left changes 41 → 40; booking message remains |

### D4. README (5 marks)

At repository root, five sections in this exact order:
1. **Run:** exact clean-clone commands to create/activate venv, install requirements, copy `.env.example` to `.env`, run `python load_seed.py`, start API, serve `web/`. Commands must work as written; `.env.example` values must be runnable.
2. **Configuration:** `.env` keys, SQLite default, `LLM_MODE=mock` default, switching to optional hosted DB/model, PostgreSQL sequence note if applicable.
3. **Endpoint table:** every endpoint with role/access, success and failure statuses.
4. **Algorithms:** Part C complexity table.
5. **Verification log:** W01–W28 results, CORS evidence, R1–R5 outputs, C checkpoints, F1–F10, pasted as text.

No links in README except the submission link. Local addresses in commands/logs are allowed and are not treated as external links.

**Important:** Never claim a checkpoint passed until it has actually been run and observed. Mark unrun evidence `Pending` and replace with real output.

### D5. Repository hygiene (4 marks)

- All work on `main`.
- At least 10 small meaningful commits; each commit message at least three words and describes what changed.
- No secrets and no `.env` in any commit.
- `.gitignore` includes required entries.
- `.env.example` present.

Acceptance :
Every element id and class named above exists; steps F1–F10 give the stated results.
Searching sends no request when the fare is invalid; the click listener on #trip-list is registered once; no API data is written with innerHTML.
The README has the five sections in order and the verification log is complete.

### Final acceptance and submission checklist

Repository must contain: unchanged `seed_data.py`, `mock_llm.py`, `advisories.py`; Part A/B/C code; `sql/reports.sql`; `web/`; `requirements.txt`; `.env.example`; `.gitignore`; `README.md`. All work on `main`; submit one public GitHub repository URL pointing to that branch. No second repository, hosted notebook, shared doc/sheet, dashboard or deployed-app link. Do not add unrequested screenshots or PDFs.
