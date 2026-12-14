# BuyItNow

BuyItNow is a university project for buying and selling cars in Latvia. When the external pricing model is connected, buyers can compare the asking price with an estimated market value.

## Features

- Create an account and manage your listings.
- Filter cars by make, model, year, price and city.
- Publish listings with photos, edit them, mark them as sold or delete them.
- Save favorites, view seller contact details and track listing views.
- Switch currencies when exchange rates are available.

## Run locally

Use Python 3.12 and Node.js 24 with npm. Open two terminals in the repository root and keep both running.

Copy `backend/.env.example` to `backend/.env`. Set `SUPABASE_URL` and `SUPABASE_SECRET_KEY` for the same project. Keep the secret on the server. Enable the Supabase Data API for the eight tables below and use a public `car-images` bucket with writes restricted to the backend. Protect all tables from direct anonymous access, especially users and sessions. The app uses its own accounts in Supabase Postgres.

### Terminal 1 — FastAPI

#### Windows (PowerShell)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8015
```

#### macOS or Linux

```bash
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m uvicorn app.main:app --reload --port 8015
```

### Terminal 2 — React

```bash
cd frontend
npm ci
npm run dev -- --port 5173
```

Open [BuyItNow](http://localhost:5173) or [the API docs](http://localhost:8015/docs). Choose **Sign in → Sign up** to create an account, then **Sell a car** to publish your first listing.

Run `python check_catalog.py` from `backend` with the virtual environment active to check the connection and count active listings. Only the external pricing service is optional.

## Database diagram

The backend calls `https://latviacarpricepredictor.onrender.com/predict`. Set `ML_ACCESS_CODE` in `backend/.env` or the backend host's environment to match the predictor's `API_SECRET`, then restart the backend. Remove any old localhost override in `PREDICT_URL` or `ML_URL`. Never put the code in the React app. Without it, listings still work but new estimates are unavailable. The first estimate can take up to 90 seconds while Render wakes up.

```mermaid
erDiagram
    users ||--o{ user_sessions : opens
    users ||--o{ listings : publishes
    cars ||--o| car_specs : has
    cars ||--o{ listings : appears_in
    listings ||--o{ listing_images : includes
    users ||--o{ favorites : saves
    listings ||--o{ favorites : appears_in
    currency_rate {
        bigint currency_rate_id PK
        numeric cof_usd
        numeric cof_azn
        numeric cof_pln
        numeric cof_gbp
        timestamp updated_at
    }
```

## Price estimation model

```mermaid
flowchart LR
    A["Make, model, year, mileage and equipment"] --> B["External ML model"]
    B --> C["Estimated value in EUR"]
    C --> D["Price comparison"]
    E["Seller's asking price"] --> D
    D --> F["Below market, fair price or above market"]
```

## Browser sessions

Serve React and /api on the same origin through HTTPS. The local Vite proxy supports HTTP on localhost and 127.0.0.1. Deploy both parts together. Users must sign in again after the update. The API sets a seven-day HttpOnly, SameSite=Strict cookie scoped to /api. The browser sends it automatically. All writes require the X-Buy-It-Now header set to 1. Keep cross-origin access disabled at the proxy.

Sign-in and registration share a limit of 10 requests per client IP per minute per process. Configure trusted proxy addresses for client IP forwarding. Use a shared limiter for multiple workers. The in-memory limit resets on restart.
