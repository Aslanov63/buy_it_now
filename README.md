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

### Terminal 1 — FastAPI

#### Windows (PowerShell)

```powershell
cd backend
py -3.12 -m venv .venv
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

Open [BuyItNow](http://localhost:5173) or [the API docs](http://localhost:8015/docs). The first local run creates an empty SQLite database. Choose **Sign in → Sign up** to create an account, then **Sell a car** to publish your first listing.

Leave `backend/.env` absent for local use. Supabase and the external pricing service are optional.

## Database diagram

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
