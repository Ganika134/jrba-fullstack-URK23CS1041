/* Step 30 – Fix Quote Helpers and API Integration
   Aadukalam Sports Arena
*/

// Today's date in India as YYYY-MM-DD
function todayISO(now) {
    now = now || new Date();

    const parts = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Kolkata",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    }).formatToParts(now);

    const values = {};
    parts.forEach(part => {
        values[part.type] = part.value;
    });

    return `${values.year}-${values.month}-${values.day}`;
}

// 6 -> "6 AM", 12 -> "12 PM", 18 -> "6 PM"
function slotLabel(hour) {
    const suffix = hour < 12 ? "AM" : "PM";
    const h = hour % 12 === 0 ? 12 : hour % 12;
    return h + " " + suffix;
}

// Format amounts using Indian number grouping
function formatRupees(amount) {
    return "₹" + Number(amount).toLocaleString("en-IN");
}

// Build the quote API URL using the contract parameter names
function buildQuoteUrl(courtId, playDate, startHour, hours) {
    const params = new URLSearchParams({
        court_id: courtId,
        date: playDate,
        start_hour: startHour,
        hours: hours
    });

    return "/api/quote?" + params.toString();
}

// Build the quote summary using the API response fields
function quoteSummary(quote) {
    const label = quote.lines.length === 1
        ? "1 hour"
        : quote.lines.length + " hours";

    return label + ": " + formatRupees(quote.subtotal) +
        " + GST " + formatRupees(quote.gst) +
        " = " + formatRupees(quote.total);
}

// Fetch a price quote from Flask
async function getPriceQuote(courtId, date, startHour, hours) {
    const url = buildQuoteUrl(courtId, date, startHour, hours);

    const response = await fetch(url, {
        method: "GET",
        credentials: "same-origin"
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            data.error || "Unable to calculate booking price."
        );
    }

    return data;
}

// Display the quote on the page
function displayPriceQuote(data) {
    const quoteElement = document.getElementById("quote");
    quoteElement.textContent = quoteSummary(data);
}

// Works in the browser and in Node.js tests
if (typeof module !== "undefined") {
    module.exports = {
        todayISO,
        slotLabel,
        formatRupees,
        buildQuoteUrl,
        quoteSummary
    };
}
