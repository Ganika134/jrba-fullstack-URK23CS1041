# Step 1 – Test Pricing Rules and Regression Fixes

from pricing import is_peak, hourly_rate, check_slot, quote


def test_peak_pricing_starts_at_6pm():
    assert is_peak(17) is False
    assert is_peak(18) is True


def test_peak_hour_rate():
    assert hourly_rate(300, "2026-12-14", 18) == 375


def test_9pm_one_hour_booking_is_allowed():
    assert check_slot(21, 1) is None


def test_booking_beyond_closing_time_is_rejected():
    assert check_slot(21, 2) == "Arena closes at 22:00"


def test_gst_rounds_half_up():
    result = quote(300, "2026-12-14", 19, 1)

    assert result["subtotal"] == 375
    assert result["gst"] == 68
    assert result["total"] == 443


def test_gst_67_point_5_rounds_to_68():
    result = quote(300, "2026-12-14", 19, 1)
    assert result["gst"] == 68
