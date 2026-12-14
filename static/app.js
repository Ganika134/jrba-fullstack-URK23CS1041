
/* Step 2 – Main Frontend Application
   Aadukalam Sports Arena
*/

const API = "";

let currentUser = null;
let courts = [];
let selectedHour = null;
let availableSlots = [];

const courtSelect = document.getElementById("court-select");
const dateInput = document.getElementById("date-input");
const hoursSelect = document.getElementById("hours-select");
const slotsElement = document.getElementById("slots");
const messageElement = document.getElementById("message");
const quoteElement = document.getElementById("quote");
const bookingsElement = document.getElementById("my-bookings");

function localDate() {
    return todayISO();
}

dateInput.min = localDate();
dateInput.value = localDate();

function showMessage(message, isError = false) {
    messageElement.textContent = message;
    messageElement.style.color = isError ? "#b91c1c" : "#166534";
}

async function api(url, options = {}) {
    const response = await fetch(API + url, {
        ...options,
        credentials: "same-origin",
        headers: {
            ...(options.body ? {
                "Content-Type": "application/json"
            } : {}),
            ...(options.headers || {})
        }
    });

    let data = {};

    try {
        data = await response.json();
    } catch {
        throw new Error("Invalid server response.");
    }

    if (!response.ok) {
        throw new Error(
            data.error || data.message || "Request failed."
        );
    }

    return data;
}

// LOAD COURTS

async function loadCourts() {
    try {
        const data = await api("/api/courts");
        courts = data.courts || [];

        courtSelect.replaceChildren();

        const placeholder = document.createElement("option");
        placeholder.value = "";
        placeholder.textContent = "Select a court";
        courtSelect.appendChild(placeholder);

        courts.forEach(court => {
            const option = document.createElement("option");
            option.value = court.id;
            option.textContent =
                `${court.name} - ₹${court.price_per_hour}/hour`;
            courtSelect.appendChild(option);
        });
    } catch (error) {
        showMessage(error.message, true);
    }
}

// CHECK CURRENT USER

async function checkUser() {
    try {
        const data = await api("/api/auth/me");
        currentUser = data.user || data;

        document.getElementById("user-info").textContent =
            `Logged in: ${currentUser.name || currentUser.email}`;

        document.getElementById("logout-btn").hidden = false;

        await loadMyBookings();
    } catch {
        currentUser = null;
        document.getElementById("user-info").textContent =
            "Not logged in";
        document.getElementById("logout-btn").hidden = true;
    }
}

// REGISTER

document.getElementById("register-form")
    .addEventListener("submit", async event => {
        event.preventDefault();

        const payload = {
            name: document.getElementById("reg-name").value.trim(),
            email: document.getElementById("reg-email").value.trim(),
            password: document.getElementById("reg-password").value
        };

        try {
            const data = await api("/api/auth/register", {
                method: "POST",
                body: JSON.stringify(payload)
            });

            showMessage(data.message || "Registration successful.");
            event.target.reset();
        } catch (error) {
            showMessage(error.message, true);
        }
    });

// LOGIN

document.getElementById("login-form")
    .addEventListener("submit", async event => {
        event.preventDefault();

        const payload = {
            email: document.getElementById("login-email").value.trim(),
            password: document.getElementById("login-password").value
        };

        try {
            const data = await api("/api/auth/login", {
                method: "POST",
                body: JSON.stringify(payload)
            });

            currentUser = data.user || data;

            document.getElementById("user-info").textContent =
                `Logged in: ${currentUser.name || currentUser.email}`;

            document.getElementById("logout-btn").hidden = false;

            showMessage(data.message || "Login successful.");

            event.target.reset();
            await loadMyBookings();
        } catch (error) {
            showMessage(error.message, true);
        }
    });

// LOGOUT

document.getElementById("logout-btn")
    .addEventListener("click", async () => {
        try {
            await api("/api/auth/logout", {
                method: "POST",
                body: JSON.stringify({})
            });

            currentUser = null;

            document.getElementById("user-info").textContent =
                "Not logged in";

            document.getElementById("logout-btn").hidden = true;

            bookingsElement.replaceChildren();
            bookingsElement.textContent = "Log in to view bookings.";

            showMessage("Logged out successfully.");
        } catch (error) {
            showMessage(error.message, true);
        }
    });

// LOAD AVAILABLE SLOTS

async function loadSlots() {
    const courtId = courtSelect.value;
    const date = dateInput.value;
    const hours = Number(hoursSelect.value);

    selectedHour = null;
    availableSlots = [];

    slotsElement.replaceChildren();
    quoteElement.textContent = "Select a time slot to view the quote.";

    if (!courtId || !date) {
        showMessage("Select a court and date.", true);
        return;
    }

    try {
        const data = await api(
            `/api/courts/${courtId}/slots?date=${encodeURIComponent(date)}`
        );

        availableSlots = data.slots || [];

        availableSlots.forEach(slot => {
            const button = document.createElement("button");

            button.type = "button";
            button.textContent = `${slot.hour}:00`;

            if (slot.available) {
                button.className = "available";

                button.addEventListener("click", async () => {
                    selectedHour = slot.hour;

                    document.querySelectorAll("#slots button")
                        .forEach(item => item.classList.remove("selected"));

                    button.classList.add("selected");

                    await getQuote();
                });
            } else {
                button.className = "booked";
                button.disabled = true;
                button.textContent += " Booked";
            }

            slotsElement.appendChild(button);
        });

        if (!availableSlots.length) {
            slotsElement.textContent = "No slots available.";
        }

        showMessage("Availability loaded.");
    } catch (error) {
        showMessage(error.message, true);
    }
}

// PRICE QUOTE

async function getQuote() {
    if (selectedHour === null) {
        showMessage("Select an available slot first.", true);
        return;
    }

    try {
        const data = await getPriceQuote(
            Number(courtSelect.value),
            dateInput.value,
            selectedHour,
            Number(hoursSelect.value)
        );

        displayPriceQuote(data);
        showMessage("Price calculated successfully.");
    } catch (error) {
        quoteElement.textContent = "";
        showMessage(error.message, true);
    }
}

// CREATE BOOKING

async function createBooking() {
    if (!currentUser) {
        showMessage("Please log in before booking.", true);
        return;
    }

    if (selectedHour === null) {
        showMessage("Select an available slot first.", true);
        return;
    }

    const payload = {
        court_id: Number(courtSelect.value),
        play_date: dateInput.value,
        start_hour: selectedHour,
        hours: Number(hoursSelect.value)
    };

    try {
        const data = await api("/api/bookings", {
            method: "POST",
            body: JSON.stringify(payload)
        });

        showMessage(data.message || "Booking successful.");

        selectedHour = null;

        await loadSlots();
        await loadMyBookings();
    } catch (error) {
        showMessage(error.message, true);
    }
}

// LOAD CUSTOMER BOOKINGS

async function loadMyBookings() {
    if (!currentUser) return;

    try {
        const data = await api("/api/bookings/mine");
        const bookings = data.bookings || [];

        bookingsElement.replaceChildren();

        if (!bookings.length) {
            bookingsElement.textContent = "No bookings found.";
            return;
        }

        bookings.forEach(booking => {
            const item = document.createElement("li");

            const details = document.createElement("span");

            details.textContent =
                `${booking.court_name || "Court"} | ` +
                `${booking.play_date} | ` +
                `${booking.start_hour}:00 | ` +
                `${booking.hours} hour(s) | ` +
                `₹${booking.total || booking.amount || ""} | ` +
                `${booking.status}`;

            item.appendChild(details);

            if (booking.status === "booked") {
                const cancel = document.createElement("button");

                cancel.type = "button";
                cancel.className = "cancel-btn";
                cancel.textContent = "Cancel";

                cancel.addEventListener("click", () => {
                    cancelBooking(booking.id);
                });

                item.appendChild(cancel);
            }

            bookingsElement.appendChild(item);
        });
    } catch (error) {
        showMessage(error.message, true);
    }
}

// CANCEL BOOKING

async function cancelBooking(bookingId) {
    if (!confirm("Are you sure you want to cancel this booking?")) {
        return;
    }

    try {
        const data = await api(
            `/api/bookings/${bookingId}/cancel`,
            {
                method: "POST",
                body: JSON.stringify({})
            }
        );

        showMessage(data.message || "Booking cancelled.");

        await loadMyBookings();
        await loadSlots();
    } catch (error) {
        showMessage(error.message, true);
    }
}

// BUTTON EVENTS

document.getElementById("book-btn")
    .addEventListener("click", createBooking);

courtSelect.addEventListener("change", loadSlots);
dateInput.addEventListener("change", loadSlots);

hoursSelect.addEventListener("change", () => {
    if (selectedHour !== null) {
        getQuote();
    }
});

// INITIALIZE

async function initializeApp() {
    await loadCourts();
    await checkUser();
}

initializeApp();
