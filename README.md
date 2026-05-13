# Available-Eggs

## Setup Instructions

### Option A — Use the live deployment
#### (no setup required, startup buffer takes 30-60 seconds)
The app is deployed on Render and available at:
https://available-eggs.onrender.com/

Accessing the web app via Render avoids local installation and code execution. The URL opens the app in your browser.
Note: This may take 30–60 seconds to wake up on first visit if the web app is idle.

### Option B — Run locally
1. Install dependencies with command:
```
pip install -r requirements.txt
```
2. Start the app (one command):
```
python app.py
```
3. Open your browser at `http://localhost:8080`

### Running the tests
With the app dependencies installed, run:
```
python3 test_app.py
```
This runs unit tests for `/healthz`, `/entries`, CSV export routes (including the `/export.csv` alias), and `POST /submit` validation (phone format, numeric quantity and price, pack `30ct_tray`).

### Exporting the CSV
Visit either URL while the app is running (both return the same CSV file):

**Local:**
```
http://localhost:8080/exportcsv
http://localhost:8080/export.csv
```

**On Render:**
```
https://available-eggs.onrender.com/exportcsv
https://available-eggs.onrender.com/export.csv
```

The browser downloads `export.csv`. For course deliverables, attach a screenshot or a saved copy of that download as export proof.

## Endpoint Documentation

| Method | Path | Description |
|--------|------|-------------|
| GET | / | Renders the form |
| POST | /submit | Saves a record, returns `{ "id": "<uuid>" }` |
| GET | /entries | Returns all records as JSON |
| GET | /exportcsv | Downloads all records as CSV |
| GET | /export.csv | Same CSV as `/exportcsv` (alias) |
| GET | /healthz | Returns 200 OK |

## Request flow (diagram)

```mermaid
flowchart LR
  Browser[Browser]
  Flask[Flask routes in app.py]
  SQLite[(eggs.db SQLite)]
  Browser -->|"GET /"| Flask
  Browser -->|"POST /submit JSON"| Flask
  Browser -->|"GET /entries"| Flask
  Browser -->|"GET /exportcsv or /export.csv"| Flask
  Flask -->|"read/write rows"| SQLite
```

Plain-text summary:

```
Browser -> GET /           -> index()        -> renders form.html
Browser -> POST /submit  -> submit()       -> INSERT INTO eggs.db
Browser -> GET /entries  -> entries()      -> SELECT from eggs.db -> JSON
Browser -> GET /exportcsv or /export.csv -> export_csv() -> SELECT -> CSV
```

## Validation and data notes

- **Required fields** (client and server): farm name, contact, location, egg type, size, grade, pack, quantity (number of packs). **Price per dozen** is optional; empty values are stored as null.
- **Phone** is optional. If provided, it must be **`XXX-XXX-XXXX`** (digits and hyphens only).
- **Quantity**: `quantity_value` is the count of packs; `quantity_unit` is stored as `pack_count` for new entries. The form shows a **total eggs** estimate (pack size × quantity). Pack sizes: 12 / 18 / 24 / 30 eggs per pack for `12ct_carton`, `18ct_carton`, `24ct_tray`, `30ct_tray`. Older rows may still have `pack` = `30dozen_case` (treated as 30 eggs per pack in the UI).
- **Numeric fields**: quantity and price must be valid numbers; the API returns readable error messages on failure.

## Trade-offs

**Hosting:** Render instead of Google Cloud because the Google Cloud verification flow was incompatible with the developer’s bank.

- Pros: easier setup.
- Cons: less scalable; the service can sleep after idle time, so the next request may take 30–60 seconds.

## Purpose of each file

| File | Role |
|------|------|
| **app.py** | Flask app, SQLite access, validation, CSV export |
| **templates/form.html** | Form UI, client-side checks, entries table |
| **test_app.py** | Automated tests |
| **requirements.txt** | Python dependencies |
| **Procfile** | Render process: `gunicorn app:app` |
