SeatDesk — 5-Day Project Plan

Project: SeatDesk: A Secured Seat-Booking Desk for Intercity Bus Travel
Assignment: Parts A, B, C and D
Total Marks: 100
Personal Completion Target: 5 Days
Original Suggested Duration: Approximately 10 Days


«Important: The five-day schedule is a personal time-management target. It does not reduce, replace or relax any assignment requirement, checkpoint, security rule or grading criterion. If this plan or PROJECT_REQUIREMENTS.md differs from the original assignment PDF, the PDF takes priority.»

---

1. How to Use This Plan

1. Keep this file in the SeatDesk project root.
2. Use it together with AGENTS.md and PROJECT_REQUIREMENTS.md.
3. Ask Antigravity to work on the current day's tasks only.
4. Complete one feature at a time.
5. Review proposed changes before implementation.
6. Run relevant tests after implementation.
7. Record actual verification results in README.md.
8. Never mark a requirement complete without checking its actual behavior.

2. Five-Day Implementation Schedule

Day| Focus| Main Deliverables
Day 1| Part A — Database| SQLAlchemy models, database, seed loader, R1–R5
Day 2| Part B — API Foundation| Configuration, authentication, JWT, authorization, trip endpoints
Day 3| Part B — Booking Workflows| Booking, payments, cancellation, refunds, operator endpoints, middleware, CORS
Day 4| Part C — Algorithms and AI| Five algorithms, timetable, mock AI search, advisory search
Day 5| Part D — Frontend and Submission| HTML, CSS, JavaScript, F1–F10, README, GitHub submission

Daily workflow

- Read the relevant requirements.
- Inspect existing files.
- Explain the implementation approach.
- Implement one feature.
- Test the feature.
- Compare actual results with expected results.
- Record evidence.

---

DAY 1 — PART A: DATABASE

Objective

Implement the database layer, required SQLAlchemy models, deterministic seed loader and five SQL reports.

Implementation Tasks

1. Inspect the supplied files.

2. Place the original versions of:
   
   - seed_data.py
   - mock_llm.py
   - advisories.py
   
   in the project root.

3. Implement db.py.

4. Implement models.py with all five required database tables.

5. Preserve the exact schema, relationships, constraints, foreign keys and column types from the assignment.

6. Implement load_seed.py.

7. Load data in the correct parent-before-child order.

8. Hash demonstration passwords using bcrypt.

9. Preserve explicit IDs wherever required.

10. Run the seed loader twice.

11. Implement sql/reports.sql.

12. Execute R1–R5 and compare the results with the assignment.

Expected Seed Output

loaded: users=20 routes=10 trips=50 bookings=110 ledger=102

This output must be confirmed on both runs.

Acceptance Criteria — Part A

- [ ] All five required database tables exist.
- [ ] All required columns, types and constraints are correct.
- [ ] Foreign keys and relationships work correctly.
- [ ] Supplied files remain unchanged.
- [ ] Seed loading is repeatable.
- [ ] Exact expected record counts are produced.
- [ ] Passwords are stored as bcrypt hashes.
- [ ] R1–R5 produce the expected results.
- [ ] Actual SQL outputs are recorded.

Verification Evidence

Record:

- First seed-loader output.
- Second seed-loader output.
- R1–R5 query results.
- Database setup issues and their resolutions.

---

DAY 2 — PART B: API FOUNDATION AND AUTHENTICATION

Objective

Implement API configuration, authentication, JWT security, role-based authorization and trip endpoints.

Implementation Tasks

1. Implement schemas.py.
2. Implement security.py.
3. Implement main.py.
4. Configure .env.example.
5. Configure requirements.txt with permitted dependencies.
6. Implement password hashing and verification.
7. Implement registration and login.
8. Implement JWT creation and verification using HS256.
9. Validate JWT signatures, algorithms, expiration and claims.
10. Use real UTC time for JWT expiry.
11. Implement current-user dependencies.
12. Implement server-side role checks.
13. Implement the following endpoints:

Method| Endpoint
GET| /health
GET| /auth/me
GET| /trips
GET| /trips/{trip_id}

14. Implement required filtering, pagination, sorting and seats-left calculations.
15. Run relevant W01–W16 checks.

Acceptance Criteria — Part B Foundation

- [ ] Configuration works.
- [ ] .env.example provides runnable development defaults.
- [ ] Registration follows the required validation rules.
- [ ] Login follows the required success and failure behavior.
- [ ] JWT uses HS256.
- [ ] Missing tokens are rejected.
- [ ] Invalid tokens are rejected.
- [ ] Altered tokens are rejected.
- [ ] Expired tokens are rejected.
- [ ] Required failures return HTTP 401.
- [ ] Role authorization is enforced on the backend.
- [ ] password_hash is never exposed in API responses.
- [ ] Trip filtering and pagination match the assignment.
- [ ] Relevant API checkpoints pass.

Verification Evidence

Record:

- Registration success and failure.
- Login success and failure.
- JWT tampering results.
- JWT expiry results.
- Trip filtering results.
- Pagination results.
- Actual HTTP status codes.

---

DAY 3 — PART B: BOOKING AND OPERATOR WORKFLOWS

Objective

Complete the booking lifecycle, payment processing, cancellation, refunds and operator functionality.

Implementation Tasks

1. Implement POST /bookings.
2. Calculate booking prices on the server.
3. Check seat availability.
4. Use DESK_NOW for business-time calculations.
5. Implement background notification logging.
6. Implement GET /bookings.
7. Implement pagination and status filtering.
8. Enforce passenger, operator and conductor permissions.
9. Implement payment functionality.
10. Implement permitted booking-status transitions.
11. Implement cancellation.
12. Implement refund calculations.
13. Implement operator summary.
14. Implement stale-hold release functionality.
15. Test repeated stale-hold release requests.
16. Implement request-duration middleware.
17. Add X-Process-Time.
18. Generate one request log line per request.
19. Configure CORS for exactly:

http://localhost:5500

20. Test permitted and disallowed origins.
21. Execute W01–W28 in order.

Acceptance Criteria — Part B Complete

- [ ] All required API endpoints work.
- [ ] Request and response structures match the assignment.
- [ ] Required HTTP status codes are correct.
- [ ] Error messages match the expected behavior.
- [ ] Role permissions are enforced.
- [ ] Booking lifecycle works.
- [ ] Payment behavior works.
- [ ] Cancellation works.
- [ ] Refund calculations are correct.
- [ ] Stale holds are released correctly.
- [ ] Repeated release requests behave correctly.
- [ ] Prices are calculated by the backend.
- [ ] Client-supplied prices and ownership are never trusted.
- [ ] Background notifications are logged after the response.
- [ ] X-Process-Time is present.
- [ ] Request logging works.
- [ ] CORS allows the specified origin.
- [ ] CORS rejects disallowed origins.
- [ ] W01–W28 have been executed.

Verification Evidence

Record:

- W01–W28 results.
- Actual HTTP status codes.
- Booking and payment results.
- Cancellation and refund results.
- Notification log.
- CORS preflight results.
- Operator summary.
- Ledger values.

---

DAY 4 — PART C: ALGORITHMS AND ASSISTANT

Objective

Implement the required algorithms, timetable functionality, mock AI trip search and advisory search.

Implementation Tasks

1. Implement all five required functions in algo.py.
2. Preserve the exact function names and required behavior.
3. Implement the required tie-breaking behavior.
4. Implement comparison and lookup counting.
5. Verify fare examples.
6. Verify duplicate-booking examples.
7. Verify budget-pair examples.
8. Implement GET /routes/{route_id}/timetable.
9. Use merge_sorted for timetable merging.
10. Apply DESK_NOW filtering.
11. Implement the nullable Pydantic TripQuery model.
12. Implement mock-mode extraction in llm_client.py.
13. Validate mock JSON responses.
14. Implement POST /ai/search.
15. Implement exact filtering and sorting.
16. Implement first-five result behavior.
17. Return HTTP 502 for the specified invalid or empty mock responses.
18. Implement manual cosine similarity.
19. Implement GET /advisories/search.
20. Use the original advisory data and mock embeddings.

Acceptance Criteria — Part C

- [ ] All five algorithms produce the required outputs.
- [ ] Complexity requirements are satisfied.
- [ ] Counting behavior matches the assignment.
- [ ] Timetable uses merge_sorted.
- [ ] Timetable ordering is correct.
- [ ] Timetable error behavior is correct.
- [ ] Mock AI parsing matches supplied examples.
- [ ] AI filtering and sorting are correct.
- [ ] First-five behavior is correct.
- [ ] Specified invalid/empty mock examples return HTTP 502.
- [ ] Cosine similarity passes the required checks.
- [ ] Advisory rankings match the specified tolerance.
- [ ] All Part C checkpoints are verified.

Verification Evidence

Record:

- Five algorithm outputs.
- Complexity table.
- Comparison and lookup counts.
- Timetable outputs.
- AI search outputs.
- Invalid mock response results.
- Cosine similarity results.
- Advisory top-k results.

---

DAY 5 — PART D: FRONTEND AND FINAL SUBMISSION

Objective

Complete the browser interface, execute F1–F10, finish README documentation and prepare the GitHub submission.

Required Frontend Structure

web/
├── index.html
├── css/
│   └── style.css
└── js/
    ├── api.js
    └── app.js

Implementation Tasks

1. Create index.html.
2. Create style.css.
3. Create api.js.
4. Create app.js.
5. Implement all required HTML IDs and classes.
6. Implement responsive styling.
7. Implement the search form.
8. Implement input validation.
9. Implement trip-card rendering.
10. Use DOM creation, appendChild and textContent for API data.
11. Do not use innerHTML for API data.
12. Implement login and token storage.
13. Register exactly one delegated click listener on #trip-list.
14. Implement booking actions.
15. Execute F1–F10 in order.
16. Complete README.md.
17. Check requirements.txt.
18. Check .env.example.
19. Check .gitignore.
20. Verify Git branch and commit history.
21. Verify that no secrets or .env are committed.
22. Confirm the public GitHub repository is ready.

Frontend Acceptance Criteria

F1

Opening the page:

- 10 cards displayed.
- Message: "40 trips found".

F2

Search Pune to Goa:

- 4 cards displayed.
- Message: "4 trips found".
- Correct request:

/trips?origin=Pune&destination=Goa

- First card title: Pune to Goa.

F3

Enter maximum fare:

- First: abc
- Second: 0

Expected message:

Max fare must be a positive whole number

No API request should be sent.

F4

Clear origin and destination.

Set maximum fare to 600.

Expected:

- 12 trips found.
- 10 cards displayed.

F5

Search with origin Delhi and other filters empty.

Expected:

- No cards.
- One element with class empty.
- Text: No trips found.

F6

Click Book while signed out.

Expected:

Please log in first

No booking request should be sent.

F7

Login using:

Email: diya@mail.test
Password: Wrong password

Expected:

Wrong email or password

Nothing should be stored under:

seatdesk_token

F8

Login using:

Email: diya@mail.test
Password: SeatDesk@2026

Expected:

Logged in as diya@mail.test

A three-part JWT containing two dots should be stored under:

seatdesk_token

F9

Book the first Pune → Goa card, trip 42.

After the reload finishes, expected message:

Seat held: booking #111, INR 620

The search-results message should not replace this booking confirmation.

F10

Check the same card.

Expected:

- Seats left decreases from 41 to 40.

«These are assignment target results, not assumed successful results. Run each checkpoint and record what actually happens. Investigate any difference instead of changing the evidence.»

README Requirements

README.md must contain exactly five required sections in this order:

1. Run
2. Configuration
3. Endpoint table
4. Algorithms
5. Verification log

The verification log must contain actual observed results for:

- W01–W28.
- CORS checks.
- R1–R5.
- Part C checkpoints.
- F1–F10.

Do not invent successful results.

GitHub Acceptance Criteria

- [ ] Work is committed on main.
- [ ] At least 10 meaningful commits exist.
- [ ] Every commit message contains at least three words.
- [ ] No secrets are committed.
- [ ] No .env file is committed.
- [ ] .env.example exists.
- [ ] .gitignore contains required exclusions.
- [ ] One public GitHub repository contains the complete project.
- [ ] Repository is readable without login.
- [ ] Submission link points to main.

Do not create or push commits without explicit approval.

---

7. Non-Negotiable Rules

These rules apply throughout the project.

Protected Files

Never modify, rename, reformat, regenerate or overwrite:

- seed_data.py
- mock_llm.py
- advisories.py

Use the exact files supplied with the assignment.

Time Handling

- Use DESK_NOW from seed_data.py for business-time rules.
- Do not use the computer's current clock for booking, departure, stale-hold or refund business-time calculations.
- Use real UTC time for JWT expiry.

Database and AI

- SQLite is the default database.
- The supplied offline mock is the default AI implementation.
- Keep LLM_MODE=mock by default.
- Hosted PostgreSQL and Gemini are optional, not required for grading.

Security

- Never commit .env.
- Never expose API keys or secrets.
- Never trust client-supplied booking prices.
- Never trust client-supplied roles or ownership.
- Never expose password_hash.
- Enforce authorization on the backend.

Dependencies

- Use only dependencies permitted by the assignment.
- Pin versions actually used.
- Do not introduce unnecessary packages or frameworks.

Verification

- Never claim a test passed without running it.
- Keep README entries Pending until verified.
- Do not skip failed test cases.
- Investigate unexpected results.

Git

- Work on main.
- Do not force-push.
- Do not rewrite history.
- Do not create extra branches without approval.
- Do not commit or push without explicit approval.

---

8. If the Five-Day Target Slips

The five-day target must never become a reason to compromise the assignment.

If work takes longer:

1. Do not skip requirements.
2. Do not weaken security.
3. Do not mark untested features complete.
4. Identify completed requirements.
5. Identify remaining requirements.
6. Identify checkpoints not yet executed.
7. Continue implementation until all acceptance criteria are satisfied.

Correctness, security and reproducibility are more important than finishing within five calendar days.

---

9. Final Project Completion Checklist

Part A

- [ ] Database models complete.
- [ ] Constraints and relationships verified.
- [ ] Protected files unchanged.
- [ ] Seed loader repeatability verified.
- [ ] Exact seed counts verified.
- [ ] Password hashing verified.
- [ ] R1–R5 verified.

Part B

- [ ] Authentication verified.
- [ ] JWT verified.
- [ ] Role authorization verified.
- [ ] Trip endpoints verified.
- [ ] Booking verified.
- [ ] Payment verified.
- [ ] Cancellation verified.
- [ ] Refunds verified.
- [ ] Stale-hold behavior verified.
- [ ] Middleware verified.
- [ ] Notifications verified.
- [ ] CORS verified.
- [ ] W01–W28 recorded.

Part C

- [ ] Five algorithms verified.
- [ ] Complexity requirements verified.
- [ ] Timetable verified.
- [ ] Mock AI search verified.
- [ ] Invalid AI response behavior verified.
- [ ] Cosine similarity verified.
- [ ] Advisory search verified.

Part D

- [ ] Frontend files complete.
- [ ] Required IDs and classes verified.
- [ ] Search functionality verified.
- [ ] Login functionality verified.
- [ ] Booking functionality verified.
- [ ] F1–F10 recorded.
- [ ] README complete.
- [ ] Dependencies checked.
- [ ] Environment files checked.
- [ ] Git requirements checked.
- [ ] Public GitHub repository checked.

Final Security and Submission

- [ ] Supplied protected files unchanged.
- [ ] No secrets committed.
- [ ] No .env committed.
- [ ] All required tests executed.
- [ ] No false verification claims.
- [ ] All acceptance criteria satisfied.
- [ ] Public GitHub main-branch submission ready.

---

10. Relationship Between Project Documents

Document| Purpose

PROJECT_REQUIREMENTS.md| Detailed technical requirements and acceptance criteria
AGENTS.md| Instructions and restrictions for Antigravity
PROJECT_PLAN.md| Five-day implementation schedule and verification checklist
README.md| Installation, configuration, endpoints, algorithms and actual verification evidence
requirements.txt| Required Python dependencies and versions

Final instruction: This plan is a schedule and tracking document. It does not replace the PROJECT_REQUIREMENTS.md or AGENTS.md.