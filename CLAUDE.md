Hello, Claude!

These are the requirements I must fulfill for my project:

Objective
Build a tiny web app with one form that captures “Available Eggs” from a farm and saves the data.

You may seek assistance as needed (AI in any form including coding agents is good too), but ensure you can explain how everything works and justify your decisions.

My current tech stack consists of:
Persistence: SQLite
Deployment: Render
Front end: HTML, CSS, JS
Backend: Python and Flask

Form fields:
Farm name, contact, phone/email (optional), location (ZIP/city);
Type (Conventional/CageFree/FreeRange/Organic), Size (Medium/Large/XLarge/Jumbo), Grade (AA/A/B), Pack (12ct_carton/18ct_carton/24ct_tray/30dozen_case);
Quantity (value + unit), price per dozen, available start/end (optional), notes.

Endpoints (minimum):
GET / → renders the form
POST /submit → saves one record; respond { id: "<uuid>" } on success
GET /entries → returns all records as JSON
GET /exportcsv → returns CSV of all records *
GET /healthz → returns 200 OK

Validation:
Required: farm name, contact, location, type, size, grade, pack, quantity value & unit.
Numeric fields must be numbers (quantity, price per dozen). Show friendly errors.

Deliverables:
Repo preferably (or zipped folder) with source and one‑command run (e.g., npm start, python app.py, make run).
README.md with setup, run steps, endpoints, and a small diagram of request → handler → storage.
Export proof (the actual export.csv or a screenshot of /export.csv).
At least one test (simple request or unit test).

Definition of done:
Starts locally with one command or deployed to the cloud and available online; form submits and persists data; /entries returns JSON; /export.csv downloads CSV; /healthz returns 200; README + one test present and passing; console logs include method/path/status.

Use the README to document decisions and trade‑offs.

Grading system:

10 points maximum.
The code walkthrough has been conducted. 1 point.
The app runs or can be started in the suggested environment without any code modifications. 1 point. 
The UI is accessible and renders without visible errors. 1 point (bonus point for no errors in the browser console). 
The UI accepts data and validates required fields (bonus point for human-readable errors). 1 point. 
The data provided in the UI is successfully sent to the backend and can be listed from the backend side. 1 point. 
More than one data entry can be created. 1 point. 
The data is listed in the UI as a simple grid. 1 point. 
The data persists even after restarting the application. 1 point.