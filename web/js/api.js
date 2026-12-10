const API_BASE = "https://seatdesk-a9du.onrender.com";
function buildTripsUrl(filters) {
  const params = [];
  if (filters.origin) {
    params.push("origin=" + encodeURIComponent(filters.origin));
  }
  if (filters.destination) {
    params.push("destination=" + encodeURIComponent(filters.destination));
  }
  if (filters.max_fare) {
    params.push("max_fare=" + encodeURIComponent(filters.max_fare));
  }
  if (params.length === 0) {
    return API_BASE + "/trips";
  }
  return API_BASE + "/trips?" + params.join("&");
}

function parseJsonResponse(res) {
  return res.json().then(function (data) {
    return { ok: res.ok, status: res.status, data: data };
  });
}

function fetchTrips(filters) {
  return fetch(buildTripsUrl(filters)).then(parseJsonResponse);
}

function loginUser(email, password) {
  return fetch(API_BASE + "/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: email, password: password }),
  }).then(parseJsonResponse);
}

function createBooking(tripId, token) {
  return fetch(API_BASE + "/bookings", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: "Bearer " + token,
    },
    body: JSON.stringify({ trip_id: tripId, seats: 1 }),
  }).then(parseJsonResponse);
}
