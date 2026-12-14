/* Step 32 – Test Quote Helper Functions */

const test = require("node:test");
const assert = require("node:assert/strict");

const {
    todayISO,
    slotLabel,
    formatRupees,
    buildQuoteUrl,
    quoteSummary
} = require("../static/quote.js");

test("T1: quote URL uses the correct start_hour parameter", () => {
    const url = buildQuoteUrl(1, "2026-12-12", 18, 2);

    assert.match(url, /start_hour=18/);
    assert.doesNotMatch(url, /[?&]start=/);
});

test("T2: quote summary displays the correct total amount", () => {
    const quote = {
        lines: [{ hour: 19, rate: 375 }],
        subtotal: 375,
        gst: 68,
        total: 443
    };

    assert.equal(
        quoteSummary(quote),
        "1 hour: ₹375 + GST ₹68 = ₹443"
    );
});

test("T3: slot labels display correct AM and PM values", () => {
    assert.equal(slotLabel(6), "6 AM");
    assert.equal(slotLabel(12), "12 PM");
    assert.equal(slotLabel(18), "6 PM");
});

test("T4: rupee formatting uses Indian number grouping", () => {
    assert.equal(formatRupees(125000), "₹1,25,000");
});

test("T5: todayISO uses the India date", () => {
    const date = new Date("2026-12-12T20:00:00Z");

    assert.equal(todayISO(date), "2026-12-13");
});
