# Step 3 – Test Complete Booking and Cancellation Flow

def test_complete_booking_flow(client):
    play_date = "2030-01-15"

    # 1. Register a customer
    register = client.post(
        "/api/auth/register",
        json={
            "name": "Flow Customer",
            "email": "flow@example.com",
            "password": "FlowTest123"
        }
    )
    assert register.status_code == 201

    # 2. Verify logged-in user
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json["user"]["email"] == "flow@example.com"

    # 3. Check available slots
    slots = client.get(
        f"/api/courts/1/slots?date={play_date}"
    )
    assert slots.status_code == 200

    available = [
        slot for slot in slots.json["slots"]
        if slot["hour"] == 10
    ]
    assert available
    assert available[0]["available"] is True

    # 4. Book the available slot
    booking = client.post(
        "/api/bookings",
        json={
            "court_id": 1,
            "play_date": play_date,
            "start_hour": 10,
            "hours": 1
        }
    )
    assert booking.status_code == 201
    booking_id = booking.json["id"]
    assert booking.json["status"] == "booked"

    # 5. Verify the slot is unavailable
    slots_after_booking = client.get(
        f"/api/courts/1/slots?date={play_date}"
    )
    booked_slot = [
        slot for slot in slots_after_booking.json["slots"]
        if slot["hour"] == 10
    ]
    assert booked_slot[0]["available"] is False

    # 6. View customer bookings
    my_bookings = client.get("/api/bookings/mine")
    assert my_bookings.status_code == 200
    assert my_bookings.json["count"] == 1
    assert my_bookings.json["bookings"][0]["id"] == booking_id

    # 7. Cancel the booking
    cancel = client.post(
        f"/api/bookings/{booking_id}/cancel"
    )
    assert cancel.status_code == 200
    assert cancel.json["status"] == "cancelled"

    # 8. Verify the slot is available again
    slots_after_cancel = client.get(
        f"/api/courts/1/slots?date={play_date}"
    )
    free_slot = [
        slot for slot in slots_after_cancel.json["slots"]
        if slot["hour"] == 10
    ]
    assert free_slot[0]["available"] is True

    # 9. Logout
    logout = client.post("/api/auth/logout")
    assert logout.status_code == 200

    # 10. Verify bookings require authentication
    after_logout = client.get("/api/bookings/mine")
    assert after_logout.status_code == 401


def test_customer_cannot_cancel_another_customers_booking(client):
    play_date = "2030-01-16"

    # First customer registers and creates a booking
    first = client.post(
        "/api/auth/register",
        json={
            "name": "First Customer",
            "email": "first@example.com",
            "password": "FirstTest123"
        }
    )
    assert first.status_code == 201

    booking = client.post(
        "/api/bookings",
        json={
            "court_id": 1,
            "play_date": play_date,
            "start_hour": 11,
            "hours": 1
        }
    )
    assert booking.status_code == 201
    booking_id = booking.json["id"]

    # Second customer logs in
    client.post("/api/auth/logout")

    second = client.post(
        "/api/auth/register",
        json={
            "name": "Second Customer",
            "email": "second@example.com",
            "password": "SecondTest123"
        }
    )
    assert second.status_code == 201

    # Second customer cannot cancel first customer's booking
    response = client.post(
        f"/api/bookings/{booking_id}/cancel"
    )

    assert response.status_code == 403
    assert response.json["error"] == "Not your booking"
