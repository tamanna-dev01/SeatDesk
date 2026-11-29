"""Standard-library algorithms toolkit for SeatDesk (Part C1 & C4)."""
import math


def merge_sorted(a, b, key=lambda x: x):
    """Merge two sorted lists in O(n + m) time; ties take from a first."""
    merged = []
    i = 0
    j = 0
    while i < len(a) and j < len(b):
        if key(a[i]) <= key(b[j]):
            merged.append(a[i])
            i += 1
        else:
            merged.append(b[j])
            j += 1
    while i < len(a):
        merged.append(a[i])
        i += 1
    while j < len(b):
        merged.append(b[j])
        j += 1
    return merged


def second_highest_fare(fares):
    """Return the second-largest distinct fare in one O(n) pass, or None."""
    largest = None
    second = None
    for fare in fares:
        if largest is None or fare > largest:
            if largest is not None and fare != largest:
                second = largest
            largest = fare
        elif fare != largest and (second is None or fare > second):
            second = fare
    return second


def duplicate_bookings(bookings):
    """Return sorted (passenger_id, trip_id) pairs occurring more than once."""
    counts = {}
    for booking in bookings:
        pair = (booking["passenger_id"], booking["trip_id"])
        counts[pair] = counts.get(pair, 0) + 1
    return sorted(pair for pair, count in counts.items() if count > 1)


def pairs_for_budget_nested(fares, budget):
    """Find all (i, j) pairs with i < j and fares[i] + fares[j] == budget in O(n^2)."""
    pairs = []
    comparisons = 0
    n = len(fares)
    for i in range(n):
        for j in range(i + 1, n):
            comparisons += 1
            if fares[i] + fares[j] == budget:
                pairs.append((i, j))
    return pairs, comparisons


def pairs_for_budget_hashed(fares, budget):
    """Find budget pairs in one pass with one dictionary lookup per fare, sorted by (i, j)."""
    pairs = []
    seen = {}
    lookups = 0
    for j, fare in enumerate(fares):
        complement = budget - fare
        lookups += 1
        earlier_indices = seen.get(complement)
        if earlier_indices is not None:
            for i in earlier_indices:
                pairs.append((i, j))
        if fare in seen:
            seen[fare].append(j)
        else:
            seen[fare] = [j]
    pairs.sort()
    return pairs, lookups


def cosine_similarity(a, b):
    """Compute cosine similarity manually without numerical/ML libraries."""
    dot = 0.0
    mag_a_sq = 0.0
    mag_b_sq = 0.0
    for x, y in zip(a, b):
        dot += x * y
        mag_a_sq += x * x
        mag_b_sq += y * y
    if mag_a_sq == 0.0 or mag_b_sq == 0.0:
        return 0.0
    return dot / (math.sqrt(mag_a_sq) * math.sqrt(mag_b_sq))
