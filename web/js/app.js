const TOKEN_KEY = "seatdesk_token";
const BOOKING_MESSAGE_KEY = "seatdesk_booking_message";
const loginForm = document.getElementById("login-form");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");
const searchForm = document.getElementById("search-form");
const originInput = document.getElementById("origin");
const destinationInput = document.getElementById("destination");
const maxFareInput = document.getElementById("max-fare");
const messageEl = document.getElementById("message");
const tripListEl = document.getElementById("trip-list");

let currentFilters = { origin: "", destination: "", max_fare: "" };

function setMessage(text) {
  messageEl.textContent = text;

  if (text.startsWith("Seat held: booking #")) {
    sessionStorage.setItem(BOOKING_MESSAGE_KEY, text);
  } else {
    sessionStorage.removeItem(BOOKING_MESSAGE_KEY);
  }
}

function clearElement(el) {
  while (el.firstChild) {
    el.removeChild(el.firstChild);
  }
}

function createParagraph(text) {
  const p = document.createElement("p");
  p.textContent = text;
  return p;
}

function renderTrips(data) {
  clearElement(tripListEl);

  if (!data.items || data.items.length === 0) {
    const emptyEl = document.createElement("p");
    emptyEl.className = "empty";
    emptyEl.textContent = "No trips found";
    tripListEl.appendChild(emptyEl);
    return;
  }

  for (let i = 0; i < data.items.length; i += 1) {
    const trip = data.items[i];
    const card = document.createElement("article");
    card.className = "trip-card";

    const title = document.createElement("h3");
    title.textContent = trip.origin + " to " + trip.destination;
    card.appendChild(title);

    card.appendChild(createParagraph(trip.operator + " - " + trip.bus_type));
    card.appendChild(createParagraph(trip.departure_at));
    card.appendChild(createParagraph("INR " + trip.fare_inr));
    card.appendChild(createParagraph(trip.seats_left + " seats left"));

    const bookBtn = document.createElement("button");
    bookBtn.type = "button";
    bookBtn.className = "book-btn";
    bookBtn.setAttribute("data-trip-id", String(trip.id));
    bookBtn.textContent = "Book";
    card.appendChild(bookBtn);

    tripListEl.appendChild(card);
  }
}

function loadTrips(filters, preserveMessage) {
  fetchTrips(filters)
    .then(function (result) {
      if (!result.ok) {
        if (!preserveMessage) {
          const detail =
            result.data && typeof result.data.detail === "string"
              ? result.data.detail
              : "Could not load trips.";
          setMessage(detail);
        }
        return;
      }

      renderTrips(result.data);
      if (!preserveMessage) {
        setMessage(result.data.total + " trips found");
      }
    })
    .catch(function () {
      setMessage("Could not reach SeatDesk.");
    });
}

searchForm.addEventListener("submit", function (event) {
  event.preventDefault();

  const origin = originInput.value.trim();
  const destination = destinationInput.value.trim();
  const maxFare = maxFareInput.value.trim();

  if (maxFare !== "" && !/^[1-9]\d*$/.test(maxFare)) {
    setMessage("Max fare must be a positive whole number");
    return;
  }

  currentFilters = {
    origin: origin,
    destination: destination,
    max_fare: maxFare,
  };
  loadTrips(currentFilters, false);
});

loginForm.addEventListener("submit", function (event) {
  event.preventDefault();

  const email = emailInput.value.trim();
  const password = passwordInput.value;

  loginUser(email, password)
    .then(function (result) {
      if (result.ok && result.data && result.data.access_token) {
        localStorage.setItem(TOKEN_KEY, result.data.access_token);
        passwordInput.value = "";
        setMessage("Logged in as " + email);
        return;
      }

      localStorage.removeItem(TOKEN_KEY);
      if (result.data && typeof result.data.detail === "string") {
        setMessage(result.data.detail);
      } else {
        setMessage("Login failed");
      }
    })
    .catch(function () {
      localStorage.removeItem(TOKEN_KEY);
      setMessage("Could not reach SeatDesk.");
    });
});

tripListEl.addEventListener("click", function (event) {
  if (!event.target.classList.contains("book-btn")) {
    return;
  }

  const token = localStorage.getItem(TOKEN_KEY);
  if (!token) {
    setMessage("Please log in first");
    return;
  }

  const tripId = Number(event.target.getAttribute("data-trip-id"));
  createBooking(tripId, token)
    .then(function (result) {
      if (result.status === 201 && result.data) {
        setMessage(
          "Seat held: booking #" +
          result.data.id +
          ", INR " +
          result.data.amount_inr
        );
        loadTrips(currentFilters, true);
        return;
      }

      if (result.data && typeof result.data.detail === "string") {
        setMessage(result.data.detail);
      }
    })
    .catch(function () {
      setMessage("Could not reach SeatDesk.");
    });
});

document.addEventListener("DOMContentLoaded", function () {
  const savedMessage = sessionStorage.getItem(BOOKING_MESSAGE_KEY);

  if (savedMessage) {
    setMessage(savedMessage);
    loadTrips(currentFilters, true);
  } else {
    loadTrips(currentFilters, false);
  }
});