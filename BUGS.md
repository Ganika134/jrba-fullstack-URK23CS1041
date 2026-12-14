# Bug Fix Report – Aadukulam Sports Arena

| # | Ticket | Side | Cause | Fix | Test |
|---|---|---|---|---|---|
| 1 | T1 – Quote validation failure | Client / Contract | Quote URL used the incorrect `start` parameter. | Changed parameter to `start_hour`. | `T1: quote URL uses the correct start_hour parameter` |
| 2 | T2 – Total displays NaN | Client / Contract | Quote summary read the wrong total field. | Updated summary to use the API response field `total`. | `T2: quote summary displays the correct total amount` |
| 3 | T3 – Peak pricing not applied at 6 PM | Server | Peak pricing boundary did not include 18:00. | Applied peak pricing when hour is greater than or equal to 18. | `test_peak_pricing_starts_at_6pm` |
| 4 | T4 – 9 PM booking incorrectly rejected | Server | Closing-time validation rejected bookings ending exactly at 22:00. | Changed validation to reject only bookings ending after 22:00. | `test_9pm_one_hour_booking_is_allowed` |
| 5 | T5 – Incorrect GST rounding | Server | GST calculation did not use round-half-up logic. | Added 0.5 before integer conversion for positive GST amounts. | `test_gst_rounds_half_up` |
| 6 | T6 – Incorrect date after midnight | Client | UTC date conversion could show the previous date in India. | Used Asia/Kolkata timezone for date formatting. | `T5: todayISO uses the India date` |

## Verification

- Python tests: 21 passed.
- JavaScript tests: 5 passed.
- Total: 26 passed.
- Failed tests: 0.
