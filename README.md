# Aadukalam Sports Arena – Full Stack Booking Application

**Register Number:** URK23CS1041

A full-stack sports arena booking application built using Flask, SQLite, HTML, CSS, and JavaScript. Users can register, log in, view available courts and time slots, calculate booking prices, book courts, view their bookings, and cancel reservations.

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Testing:** pytest, Node.js Test Runner
- **Deployment:** Render
- **Version Control:** Git and GitHub

## Project Features

- User registration and login
- Secure password hashing
- Session-based authentication
- Sports court listing and availability
- Hourly slot availability checking
- Dynamic booking price calculation
- Peak-hour and weekend pricing
- GST calculation
- Booking creation and cancellation
- User-specific booking history
- Admin booking endpoint

## Project Structure

```text
jrba-fullstack-URK23CS1041/
│
├── app.py
├── pricing.py
├── schema.sql
├── seed.sql
├── queries.sql
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── BUGS.md
│
├── static/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── quote.js
│
├── tests/
│   ├── test_app.py
│   ├── test_flow.py
│   └── quote.test.js
│
└── .github/
    └── workflows/
        └── tests.yml
```

## Installation and Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ganika134/jrba-fullstack-URK23CS1041.git
cd jrba-fullstack-URK23CS1041
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and configure the values in your environment. Flask does not automatically load `.env` without an additional loader, so set the variables in your terminal or deployment environment.

| Variable | Description | Default |
|---|---|---|
| APP_ENV | Application environment | development |
| SECRET_KEY | Flask session secret | dev-only-secret |
| DATABASE_PATH | SQLite database path | arena.db |

For production, set a strong secret key and `APP_ENV=production`.

### 5. Start the application

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/` | Main application |
| GET | `/api/courts` | List courts |
| GET | `/api/courts/<court_id>` | Get court details |
| GET | `/api/courts/<court_id>/slots` | Get available slots |
| POST | `/api/auth/register` | Register a user |
| POST | `/api/auth/login` | Log in |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Get logged-in user |
| GET / POST | `/api/quote` | Calculate booking price |
| POST | `/api/bookings` | Create a booking |
| GET | `/api/bookings/mine` | View user bookings |
| POST | `/api/bookings/<booking_id>/cancel` | Cancel a booking |
| GET | `/api/admin/bookings` | View admin bookings |

## Testing

Run Python tests:

```bash
python -m pytest
```

Run JavaScript tests:

```bash
node --test tests/quote.test.js
```

## Database

The project uses SQLite. Database schema, seed data, and required SQL queries are provided in:

- `schema.sql`
- `seed.sql`
- `queries.sql`

## Deployment

**Live Application:** Add your deployed Render URL here after deployment.

## GitHub Repository

https://github.com/Ganika134/jrba-fullstack-URK23CS1041
