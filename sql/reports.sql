-- R1: Non-cancelled booking counts, seats, and revenue per route
SELECT
    r.origin,
    r.destination,
    COUNT(b.id) AS bookings,
    SUM(b.seats) AS seats,
    SUM(b.amount_inr) AS amount_inr
FROM bookings AS b
JOIN trips AS t ON b.trip_id = t.id
JOIN routes AS r ON t.route_id = r.id
WHERE b.status != 'cancelled'
GROUP BY r.id, r.origin, r.destination
ORDER BY r.origin, r.destination;

-- R2: Bus types with non-cancelled booking revenue greater than 60000 INR
SELECT
    t.bus_type,
    SUM(b.amount_inr) AS amount_inr
FROM bookings AS b
JOIN trips AS t ON b.trip_id = t.id
WHERE b.status != 'cancelled'
GROUP BY t.bus_type
HAVING SUM(b.amount_inr) > 60000
ORDER BY t.bus_type;

-- R3: Trips with no booking of any status
SELECT
    t.id,
    r.origin,
    r.destination,
    COUNT(b.id) AS bookings
FROM trips AS t
JOIN routes AS r ON t.route_id = r.id
LEFT JOIN bookings AS b ON b.trip_id = t.id
GROUP BY t.id, r.origin, r.destination
HAVING COUNT(b.id) = 0
ORDER BY t.id;

-- R4: Held bookings created before 2026-12-01 08:45:00
SELECT
    id,
    created_at
FROM bookings
WHERE status = 'held'
  AND created_at < '2026-12-01 08:45:00'
ORDER BY id;

-- R5: Ledger entry count and sum per entry_type
SELECT
    entry_type,
    COUNT(id) AS entries,
    SUM(amount_inr) AS amount_inr
FROM ledger
GROUP BY entry_type
ORDER BY entry_type;
