from flask import Flask, render_template, request, jsonify, Response
import sqlite3
import uuid
import os
import csv
import io
import re
from datetime import datetime

app = Flask(__name__)

# Database path
DB_PATH = 'eggs.db'

VALID_PACKS = frozenset({
    '12ct_carton', '18ct_carton', '24ct_tray', '30ct_tray', '30dozen_case'
})
PHONE_PATTERN = re.compile(r'^\d{3}-\d{3}-\d{4}$')


def init_db():
  # Initialize database with schema
  conn = sqlite3.connect(DB_PATH)
  c = conn.cursor()
  c.execute('''
    CREATE TABLE IF NOT EXISTS entries (
      id TEXT PRIMARY KEY,
      farm_name TEXT NOT NULL,
      contact TEXT NOT NULL,
      phone TEXT,
      email TEXT,
      location TEXT NOT NULL,
      egg_type TEXT NOT NULL,
      size TEXT NOT NULL,
      grade TEXT NOT NULL,
      pack TEXT NOT NULL,
      quantity_value REAL NOT NULL,
      quantity_unit TEXT NOT NULL,
      price_per_dozen REAL,
      available_start TEXT,
      available_end TEXT,
      notes TEXT,
      created_at TEXT
  )
''')
  conn.commit()
  conn.close()


# Initialize DB on startup
init_db()


@app.after_request
def log_request(response):
  print(f"{request.method} {request.path} {response.status_code}")
  return response


@app.route('/')
def index():
  return render_template('form.html')


@app.route('/submit', methods=['POST'])
def submit():
  data = request.json
  if not isinstance(data, dict):
    return jsonify({'error': 'Expected JSON object body'}), 400

  required = {
    'farm_name': 'Farm Name',
    'contact': 'Contact Person',
    'location': 'Location',
    'egg_type': 'Egg Type',
    'size': 'Size',
    'grade': 'Grade',
    'pack': 'Pack',
    'quantity_unit': 'Quantity Unit'
  }
  for field, label in required.items():
    val = data.get(field)
    if val is None or (isinstance(val, str) and not val.strip()):
      return jsonify({'error': f'{label} is required'}), 400

  pack = str(data.get('pack', '')).strip()
  if pack not in VALID_PACKS:
    return jsonify({'error': 'Invalid pack selection'}), 400

  q_raw = data.get('quantity_value')
  if q_raw is None or (isinstance(q_raw, str) and not str(q_raw).strip()):
    return jsonify({'error': 'Quantity Value is required'}), 400
  try:
    quantity_value = float(q_raw)
  except (TypeError, ValueError):
    return jsonify({'error': 'Quantity Value must be a number'}), 400
  if quantity_value < 0:
    return jsonify({'error': 'Quantity Value cannot be negative'}), 400

  price_raw = data.get('price_per_dozen')
  price_per_dozen = None
  if price_raw is not None and price_raw != '':
    try:
      price_per_dozen = float(price_raw)
    except (TypeError, ValueError):
      return jsonify({'error': 'Price per dozen must be a number'}), 400
    if price_per_dozen < 0:
      return jsonify({'error': 'Price per dozen cannot be negative'}), 400

  phone = data.get('phone')
  if phone is not None and str(phone).strip():
    if not PHONE_PATTERN.match(str(phone).strip()):
      return jsonify({'error': 'phone number must be in format XXX-XXX-XXXX'}), 400

  entry_id = str(uuid.uuid4())

  conn = sqlite3.connect(DB_PATH)
  c = conn.cursor()
  c.execute('''
      INSERT INTO entries VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  ''', (
    entry_id,
    data.get('farm_name'),
    data.get('contact'),
    data.get('phone'),
    data.get('email'),
    data.get('location'),
    data.get('egg_type'),
    data.get('size'),
    data.get('grade'),
    pack,
    quantity_value,
    str(data.get('quantity_unit', '')).strip(),
    price_per_dozen,
    data.get('available_start'),
    data.get('available_end'),
    data.get('notes'),
    datetime.now().isoformat()
  ))
  conn.commit()
  conn.close()

  return jsonify({'id': entry_id})


@app.route('/entries')
def entries():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  c = conn.cursor()
  c.execute('SELECT * FROM entries')
  rows = c.fetchall()
  conn.close()

  return jsonify([dict(row) for row in rows])


def _csv_export_response():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  c = conn.cursor()
  c.execute('SELECT * FROM entries')
  rows = c.fetchall()
  conn.close()

  output = io.StringIO()
  writer = csv.writer(output)
  writer.writerow(['id', 'farm_name', 'contact', 'phone', 'email', 'location',
                   'egg_type', 'size', 'grade', 'pack', 'quantity_value',
                   'quantity_unit', 'price_per_dozen', 'available_start',
                   'available_end', 'notes', 'created_at'])
  for row in rows:
    writer.writerow(list(row))

  return Response(
    output.getvalue(),
    mimetype='text/csv',
    headers={'Content-Disposition': 'attachment; filename=export.csv'}
  )


@app.route('/exportcsv')
@app.route('/export.csv')
def export_csv():
  return _csv_export_response()


@app.route('/healthz')
def health():
  return "OK", 200


if __name__ == '__main__':
  port = int(os.environ.get('PORT', 8080))
  app.run(host='0.0.0.0', port=port, debug=True)
