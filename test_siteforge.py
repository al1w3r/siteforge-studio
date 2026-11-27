"""Unit and integration tests for SiteForge Studio."""

import json
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import create_server, sanitize_slug
from generator import render_landing_html
from presets import PRESETS, THEMES


class TestSiteForge(unittest.TestCase):
    def test_all_presets_render_valid_html(self):
        for key, preset in PRESETS.items():
            html = render_landing_html(preset)
            self.assertIn("<!DOCTYPE html>", html, f"Missing doctype for {key}")
            self.assertIn(preset["brand_name"], html)
            self.assertIn(preset["hero_title"], html)
            self.assertIn('id="leadForm"', html)

    def test_xss_escaping_in_generator(self):
        malicious = dict(PRESETS["service_business"])
        malicious["brand_name"] = '<script>alert("xss")</script>'
        malicious["hero_subtitle"] = '"><img src=x onerror=alert(1)>'
        html = render_landing_html(malicious)
        self.assertNotIn('<script>alert("xss")</script>', html)
        self.assertIn("&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;", html)
        self.assertNotIn("<img src=x onerror=alert(1)>", html)

    def test_unknown_theme_falls_back(self):
        data = dict(PRESETS["gaming_shop"])
        data["theme"] = "nonexistent_theme"
        html = render_landing_html(data)
        self.assertIn(THEMES["indigo_dark"]["accent"], html)

    def test_sanitize_slug(self):
        self.assertEqual(sanitize_slug("../../etc/passwd"), "etc-passwd")
        self.assertEqual(sanitize_slug("  Client Site #1! "), "Client-Site-1")
        self.assertEqual(sanitize_slug("   "), "project")

    def test_http_server_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            server = create_server("127.0.0.1", 0, projects_dir=Path(tmpdir))
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            base = f"http://127.0.0.1:{port}"
            try:
                # 1. Studio page
                with urllib.request.urlopen(f"{base}/") as r:
                    self.assertEqual(r.status, 200)
                    self.assertIn("SiteForge Studio", r.read().decode("utf-8"))

                # 2. Bootstrap
                with urllib.request.urlopen(f"{base}/api/bootstrap") as r:
                    boot = json.loads(r.read().decode("utf-8"))
                    self.assertIn("service_business", boot["presets"])
                    self.assertIn("cyber_neon", boot["themes"])

                # 3. Save project
                save_payload = json.dumps({
                    "slug": "test-client",
                    "data": {**PRESETS["digital_product"], "brand_name": "TestBrand"}
                }).encode("utf-8")
                req = urllib.request.Request(
                    f"{base}/api/projects/save",
                    data=save_payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req) as r:
                    res = json.loads(r.read().decode("utf-8"))
                    self.assertTrue(res["ok"])
                    self.assertEqual(res["slug"], "test-client")

                # 4. List & load project
                with urllib.request.urlopen(f"{base}/api/projects/list") as r:
                    listed = json.loads(r.read().decode("utf-8"))
                    self.assertIn("test-client", listed["projects"])

                with urllib.request.urlopen(f"{base}/api/projects/load?slug=test-client") as r:
                    loaded = json.loads(r.read().decode("utf-8"))
                    self.assertEqual(loaded["data"]["brand_name"], "TestBrand")

                # 5. Render endpoint
                render_req = urllib.request.Request(
                    f"{base}/api/render",
                    data=json.dumps(loaded["data"]).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(render_req) as r:
                    rendered = r.read().decode("utf-8")
                    self.assertIn("TestBrand", rendered)
            finally:
                server.shutdown()
                server.server_close()


if __name__ == "__main__":
    unittest.main()
