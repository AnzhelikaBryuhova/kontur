import json, tempfile, unittest
from pathlib import Path
import app

class KonturAppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()
        self.temp = tempfile.TemporaryDirectory()
        self.old_dir, self.old_file = app.DATA_DIR, app.BRIEFS_FILE
        app.DATA_DIR = Path(self.temp.name)
        app.BRIEFS_FILE = app.DATA_DIR / "briefs.jsonl"
    def tearDown(self):
        app.DATA_DIR, app.BRIEFS_FILE = self.old_dir, self.old_file
        self.temp.cleanup()
    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Контур".encode(), response.data)
    def test_css(self):
        self.assertEqual(self.client.get("/static/styles.css").status_code, 200)
    def test_status(self):
        self.assertEqual(self.client.get("/api/status").json["status"], "ok")
    def test_valid_brief_saved(self):
        response = self.client.post("/api/brief", json={"name":"Анна","email":"anna@example.com","message":"Нужен сайт"})
        self.assertEqual(response.status_code, 200)
        saved = json.loads(app.BRIEFS_FILE.read_text(encoding="utf-8").splitlines()[0])
        self.assertEqual(saved["name"], "Анна")
    def test_invalid_email(self):
        response = self.client.post("/api/brief", json={"name":"Анна","email":"bad","message":"Нужен сайт"})
        self.assertEqual(response.status_code, 400)
    def test_empty_payload(self):
        self.assertEqual(self.client.post("/api/brief", json={}).status_code, 400)

if __name__ == "__main__":
    unittest.main()
