import os
import tempfile
import unittest
import unittest.mock

import app as app_module


class TestAvailableEggs(unittest.TestCase):
    def setUp(self):
        self.client = app_module.app.test_client()

    def test_healthz(self):
        response = self.client.get('/healthz')
        self.assertEqual(response.status_code, 200)

    def test_exportcsv_status_and_content_type(self):
        response = self.client.get('/exportcsv')
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response.content_type)

    def test_export_dot_csv_alias(self):
        response = self.client.get('/export.csv')
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response.content_type)

    def test_exportcsv_has_header_row(self):
        response = self.client.get('/exportcsv')
        text = response.data.decode('utf-8')
        self.assertIn('farm_name', text)
        self.assertIn('egg_type', text)

    def test_entries_returns_json_list(self):
        response = self.client.get('/entries')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content_type, 'application/json')
        data = response.get_json()
        self.assertIsInstance(data, list)


class TestSubmitValidation(unittest.TestCase):
    """Uses an isolated SQLite file so POST /submit tests do not depend on workspace eggs.db."""

    def setUp(self):
        self._fd, self._path = tempfile.mkstemp(suffix='.db')
        os.close(self._fd)
        self._patch = unittest.mock.patch.object(app_module, 'DB_PATH', self._path)
        self._patch.start()
        app_module.init_db()
        self.client = app_module.app.test_client()

    def tearDown(self):
        self._patch.stop()
        try:
            os.unlink(self._path)
        except OSError:
            pass

    def _valid_payload(self, **overrides):
        base = {
            'farm_name': 'Test Farm',
            'contact': 'Jane Doe',
            'location': 'Springfield, IL 62704',
            'egg_type': 'Organic',
            'size': 'Large',
            'grade': 'AA',
            'pack': '12ct_carton',
            'quantity_value': '10',
            'quantity_unit': 'pack_count',
        }
        base.update(overrides)
        return base

    def test_submit_rejects_bad_phone(self):
        payload = self._valid_payload(phone='5551234567')
        r = self.client.post('/submit', json=payload)
        self.assertEqual(r.status_code, 400)
        self.assertIn('phone number must be in format', r.get_json().get('error', ''))

    def test_submit_accepts_formatted_phone(self):
        payload = self._valid_payload(phone='555-123-4567')
        r = self.client.post('/submit', json=payload)
        self.assertEqual(r.status_code, 200)
        self.assertIn('id', r.get_json())

    def test_submit_rejects_non_numeric_quantity(self):
        payload = self._valid_payload(quantity_value='many')
        r = self.client.post('/submit', json=payload)
        self.assertEqual(r.status_code, 400)
        self.assertIn('Quantity Value must be a number', r.get_json().get('error', ''))

    def test_submit_rejects_bad_price(self):
        payload = self._valid_payload(price_per_dozen='cheap')
        r = self.client.post('/submit', json=payload)
        self.assertEqual(r.status_code, 400)
        self.assertIn('Price per dozen must be a number', r.get_json().get('error', ''))

    def test_submit_accepts_30ct_tray_pack(self):
        payload = self._valid_payload(pack='30ct_tray', quantity_value='2')
        r = self.client.post('/submit', json=payload)
        self.assertEqual(r.status_code, 200)


if __name__ == '__main__':
    unittest.main()
