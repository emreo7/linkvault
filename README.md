# LinkVault

A full-stack URL shortener with click analytics, malware detection, and background job processing.

## Features

- **URL Shortening** — Create short links with auto-generated or custom slugs
- **Malware Detection** — Links are scanned via VirusTotal API before going live; malicious links are blocked
- **Click Analytics** — Track total clicks, unique visitors, geolocation, device type, device brand/model, browser, referrer, timezone, and timestamps
- **Clickers Table** — Per-link table of every click with full visitor details, sortable by any column
- **Link Expiration** — Set optional expiry dates on links
- **Redis Caching** — Frequently accessed links are cached for fast redirects
- **Async Background Tasks** — Scanning and click logging happen asynchronously via Celery so redirects are instant
- **Public sharing via ngrok** — Expose links to the internet for real-world testing without a server

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, React Router, Recharts, Axios |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL 15 |
| Cache / Broker | Redis 7 |
| Task Queue | Celery (worker + beat scheduler) |
| Auth | JWT (python-jose, bcrypt) |
| Containerization | Docker, Docker Compose |
| Public Tunneling | ngrok (for sharing links publicly) |

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- A [VirusTotal API key](https://www.virustotal.com/gui/my-apikey) (free tier works)
- [ngrok](https://ngrok.com) account and CLI (free tier works) — required to share links publicly

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/emreo7/linkvault.git
cd linkvault
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in the required values:

```env
# Required
DATABASE_URL=postgresql://linkvault:secret@postgres:5432/linkvault_db
REDIS_URL=redis://redis:6379/0
SECRET_KEY=your-super-secret-key-change-this   # generate with: openssl rand -hex 32

# Required for public sharing — set this to your ngrok URL (see Step 4)
BASE_URL=https://your-ngrok-url.ngrok-free.app

# Optional but recommended
VIRUSTOTAL_API_KEY=your_virustotal_api_key      # enables malware scanning

# Optional: email digests
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your@gmail.com
SMTP_PASSWORD=your_app_password
```

### 3. Expose the API publicly with ngrok

First, authenticate the ngrok CLI with your authtoken (one-time setup). Find your token at https://dashboard.ngrok.com/get-started/your-authtoken:

```bash
ngrok config add-authtoken <your-authtoken>
```

Then start ngrok to create a public URL for the API:

```bash
ngrok http 8000
```

You'll see output like:

```
Forwarding  https://a1b2c3d4.ngrok-free.app -> http://localhost:8000
```

Copy that URL and update `BASE_URL` in your `.env` before starting the containers.

### 4. Start the application

```bash
docker compose up --build
```

Wait for all services to become healthy (takes ~30 seconds on first run while PostgreSQL initializes).

### 5. Run database migrations

In a separate terminal, after the services are running:

```bash
docker compose exec api alembic upgrade head
```

### 6. Open the app

- **Frontend (dashboard)**: http://localhost:3000
- **API docs (Swagger)**: http://localhost:8000/docs
- **API health check**: http://localhost:8000/health

## Usage

### Creating an account

1. Go to http://localhost:3000 — you'll be redirected to the login page
2. Click the **Register** tab, enter your email and password, and submit

### Shortening a link

1. On the Dashboard, click **New Link**
2. Enter the destination URL
3. Optionally provide a custom slug (e.g. `my-link`) and/or an expiry date
4. Submit — the link will be created with status **PENDING** while it's being scanned

### Link statuses

| Status | Meaning |
|---|---|
| `PENDING` | Link was just created; background scan is running |
| `ACTIVE` | Scan complete, link is safe and live |
| `BLOCKED` | VirusTotal flagged the URL as malicious |
| `EXPIRED` | The link's expiry date has passed |

### Using a shortened link

Once a link is `ACTIVE`, share it using your ngrok URL:

```
https://your-ngrok-url.ngrok-free.app/{slug}
```

Anyone in the world can click this URL and be redirected to the destination. Every click is logged asynchronously.

> **Note:** ngrok free tier shows a browser warning page on first visit. Visitors click "Visit Site" to proceed. This is a free plan limitation and disappears when deploying to a real server.

### Viewing analytics

1. Click any link slug on the Dashboard to open the detail view
2. Use the date range selector (1d / 7d / 30d / 90d) to filter data
3. Available charts and stats:
   - Total clicks and unique visitors
   - Top country and top device
   - Clicks over time (line chart)
   - Device breakdown — desktop, mobile, tablet (pie chart)
   - Top countries (bar chart)
   - Top referrers list
4. **Clickers table** — every individual click with:
   - IP Address, Country, City, Timezone
   - Device type, Device brand, Device model
   - Referrer (`direct` if opened without a source)
   - Timestamp (displayed in your browser's local timezone)
   - Click any column header to sort

## Per-click data collected

| Field | Source |
|---|---|
| IP Address | TCP connection / `X-Forwarded-For` header (via ngrok) |
| Country, City, Timezone | ip-api.com geolocation lookup |
| Device type | User-Agent header parsing |
| Device brand & model | User-Agent header parsing (mobile only) |
| Browser | User-Agent header parsing |
| Referrer | HTTP `Referer` header |
| Timestamp | Server time (UTC), displayed in viewer's local timezone |

## Project Structure

```
linkvault/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Settings (loaded from .env)
│   │   ├── api/routes/          # auth, links, analytics, redirect
│   │   ├── models/              # SQLAlchemy models (User, Link, ClickEvent)
│   │   ├── schemas/             # Pydantic request/response schemas
│   │   ├── crud/                # Database query functions
│   │   ├── services/            # VirusTotal, geolocation, email, auth
│   │   └── workers/             # Celery tasks (scan, log_click, cleanup)
│   ├── migrations/              # Alembic migration scripts
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.jsx             # React Router setup
│   │   ├── pages/               # Login, Dashboard, LinkDetail
│   │   ├── components/          # Charts, CreateLinkForm
│   │   └── api/client.js        # Axios instance with JWT injection
│   ├── vite.config.js
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/register` | Register a new user |
| `POST` | `/api/auth/login` | Login, returns JWT token |
| `GET` | `/api/auth/me` | Get current user |
| `POST` | `/api/links` | Create a shortened link |
| `GET` | `/api/links` | List all your links |
| `GET` | `/api/links/{slug}` | Get link details |
| `PATCH` | `/api/links/{slug}` | Update link URL or expiry |
| `DELETE` | `/api/links/{slug}` | Delete a link |
| `GET` | `/api/links/{slug}/analytics` | Get click analytics + clickers table |
| `GET` | `/{slug}` | Redirect to target URL |
| `GET` | `/health` | Health check |

Full interactive API docs are available at http://localhost:8000/docs when the backend is running.

## Development

### Running without Docker (backend only)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start the API server (requires PostgreSQL and Redis running separately)
uvicorn app.main:app --reload --port 8000
```

### Running without Docker (frontend only)

```bash
cd frontend
npm install
npm run dev
```

### Running the Celery worker

```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

### Running the Celery beat scheduler

```bash
cd backend
celery -A app.workers.celery_app beat --loglevel=info
```

### Running tests

```bash
cd backend
pytest
```

## Stopping the application

```bash
docker compose down
```

To also remove volumes (database data):

```bash
docker compose down -v
```
